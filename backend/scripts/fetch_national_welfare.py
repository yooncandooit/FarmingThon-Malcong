from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "raw" / "national_welfare_services.json"
BASE = "https://apis.data.go.kr/B554287/NationalWelfareInformationsV001"
LIST_URL = f"{BASE}/NationalWelfarelistV001"
DETAIL_URL = f"{BASE}/NationalWelfaredetailedV001"
PAGE_SIZE = 100


class QuotaExceeded(Exception):
    pass


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        name, _, value = line.partition("=")
        if name.strip() == "DATA_GO_KR_SERVICE_KEY" and value.strip():
            return value.strip()
    sys.exit(".env 에 DATA_GO_KR_SERVICE_KEY 가 없습니다.")


def call(url: str, params: dict[str, str], retries: int = 4) -> ET.Element:
    query = urllib.parse.urlencode(params)
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(f"{url}?{query}", timeout=20) as resp:
                body = resp.read()
        except urllib.error.HTTPError as e:
            body = e.read()
            if b"LIMITED_NUMBER_OF_SERVICE_REQUESTS" in body:
                raise QuotaExceeded() from e
            if attempt == retries - 1:
                raise
            time.sleep(5 * (attempt + 1))
            continue
        except urllib.error.URLError:
            if attempt == retries - 1:
                raise
            time.sleep(5 * (attempt + 1))
            continue
        root = ET.fromstring(body)
        code = root.findtext("resultCode")
        if code not in (None, "0"):
            raise RuntimeError(f"API 오류 {code}: {root.findtext('resultMessage')}")
        return root
    raise AssertionError("unreachable")


def to_dict(elem: ET.Element) -> dict | str:
    children = list(elem)
    if not children:
        return (elem.text or "").strip()
    result: dict = {}
    for child in children:
        value = to_dict(child)
        if child.tag in result:
            if not isinstance(result[child.tag], list):
                result[child.tag] = [result[child.tag]]
            result[child.tag].append(value)
        else:
            result[child.tag] = value
    return result


def fetch_list(key: str) -> list[dict]:
    items: list[dict] = []
    page = 1
    while True:
        root = call(LIST_URL, {"serviceKey": key, "callTp": "L", "pageNo": str(page),
                               "numOfRows": str(PAGE_SIZE), "srchKeyCode": "001"})
        total = int(root.findtext("totalCount") or 0)
        batch = [to_dict(e) for e in root.findall("servList")]
        items.extend(batch)
        print(f"목록 {len(items)}/{total}")
        if not batch or len(items) >= total:
            return items
        page += 1


def save(items: list[dict]) -> None:
    OUT.write_text(json.dumps({"source": "공공데이터포털 한국사회보장정보원_중앙부처복지서비스",
                               "fetched": date.today().isoformat(),
                               "count": len(items),
                               "detail_count": sum("detail" in i for i in items),
                               "items": items}, ensure_ascii=False, indent=1),
                   encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", help="상세를 받을 servId 목록(쉼표 구분). 없으면 전부")
    args = parser.parse_args()
    key = load_key()

    old = {}
    if OUT.exists():
        old = {i["servId"]: i.get("detail") for i in json.loads(OUT.read_text(encoding="utf-8"))["items"]}

    items = fetch_list(key)
    for item in items:
        if old.get(item["servId"]):
            item["detail"] = old[item["servId"]]
    save(items)

    wanted = set(args.ids.split(",")) if args.ids else None
    todo = [i for i in items if "detail" not in i and (wanted is None or i["servId"] in wanted)]
    print(f"상세 받을 대상 {len(todo)}건")
    done = 0
    try:
        for item in todo:
            item["detail"] = to_dict(call(DETAIL_URL, {"serviceKey": key, "callTp": "D",
                                                       "servId": item["servId"]}))
            done += 1
            if done % 20 == 0:
                save(items)
                print(f"상세 {done}/{len(todo)}")
            time.sleep(0.4)
    except QuotaExceeded:
        print("일일 호출 한도 초과: 받은 데까지 저장하고 종료합니다. 내일 다시 실행하세요.")
    save(items)
    print(f"저장: {OUT} (목록 {len(items)}건, 상세 {sum('detail' in i for i in items)}건)")


if __name__ == "__main__":
    main()
