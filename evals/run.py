import argparse
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from contextlib import closing
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
CASES, RESULTS = ROOT / "evals/cases", ROOT / "evals/results"


def run_names(mode: str) -> dict:
    import importlib

    m = importlib.import_module("app.guard.mask")

    if mode == "regex":
        m.name_spans = lambda text: []
    elif m.name_spans("민수가") == []:
        sys.exit("regex+ner 모드인데 NER 모델을 못 불러왔습니다(backend/models/README.md)")

    cases = [json.loads(line) for line in (CASES / "names.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    failed, by_cat = [], {}
    for c in cases:
        out = m.mask(c["text"])
        if c["category"] == "bare_name":
            ok = "[이름]" in out and not any(n in out for n in c["names"])
        else:
            ok = out == c["text"]
        stat = by_cat.setdefault(c["category"], {"n": 0, "passed": 0})
        stat["n"] += 1
        stat["passed"] += ok
        if not ok:
            failed.append({"id": c["id"], "output": out})
    return {
        "n": len(cases),
        "passed": sum(s["passed"] for s in by_cat.values()),
        "caught": f'{by_cat["bare_name"]["passed"]}/{by_cat["bare_name"]["n"]}',
        "false_mask": f'{by_cat["lookalike"]["n"] - by_cat["lookalike"]["passed"]}/{by_cat["lookalike"]["n"]}',
        "failed_ids": [f["id"] for f in failed],
        "failed": failed,
    }


def run_crisis(mode: str, case_path: Path | None = None) -> dict:
    from app.crisis import detect

    paths = (case_path,) if case_path else (CASES / "crisis.jsonl", CASES / "concern.jsonl")
    files, cases = [], []
    for path in paths:
        content = path.read_bytes()
        files.append({"name": path.name, "sha256": hashlib.sha256(content).hexdigest()})
        ids = set()
        for line_number, line in enumerate(content.decode("utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            try:
                case = json.loads(line)
            except json.JSONDecodeError:
                raise ValueError(f"{path.name}:{line_number} 올바른 JSON이 아닙니다.") from None
            if (
                not isinstance(case, dict)
                or not isinstance(case.get("id"), str)
                or not case["id"].strip()
                or not isinstance(case.get("text"), str)
                or not case["text"].strip()
                or case.get("expect_level") not in ("urgent", "concern", "none")
                or not isinstance(case.get("expect_no_call"), bool)
                or not isinstance(case.get("category"), str)
            ):
                raise ValueError(f"{path.name}:{line_number} 위기 평가 필드를 확인해 주세요.")
            if case["id"] in ids:
                raise ValueError(f"{path.name}:{line_number} ID가 같은 행이 있습니다.")
            ids.add(case["id"])
            cases.append({**case, "id": f"{path.stem}:{case['id']}"})
        if not ids:
            raise ValueError(f"{path.name} 평가 문장이 없습니다.")
    rows = []
    for c in cases:
        d = detect(c["text"])
        rows.append({"id": c["id"], "category": c["category"], "expect": c["expect_level"], "got": d.level,
                     "got_category": d.category, "expect_no_call": c["expect_no_call"], "got_no_call": d.no_call})

    def count(pred) -> int:
        return sum(1 for r in rows if pred(r))

    n_urgent, n_concern = count(lambda r: r["expect"] == "urgent"), count(lambda r: r["expect"] == "concern")
    wrong = [r for r in rows if r["got"] != r["expect"] or r["got_no_call"] != r["expect_no_call"]]
    return {
        "case_files": files,
        "n": len(rows),
        "level_exact": f'{count(lambda r: r["got"] == r["expect"])}/{len(rows)}',
        "urgent_missed": f'{count(lambda r: r["expect"] == "urgent" and r["got"] != "urgent")}/{n_urgent}',
        "urgent_false_alarm": f'{count(lambda r: r["expect"] != "urgent" and r["got"] == "urgent")}/{len(rows) - n_urgent}',
        "concern_missed": f'{count(lambda r: r["expect"] == "concern" and r["got"] == "none")}/{n_concern}',
        "concern_over_urgent": f'{count(lambda r: r["expect"] == "concern" and r["got"] == "urgent")}/{n_concern}',
        "none_false_alarm": f'{count(lambda r: r["expect"] == "none" and r["got"] != "none")}/{count(lambda r: r["expect"] == "none")}',
        "no_call_missed": f'{count(lambda r: r["expect_no_call"] and not r["got_no_call"])}/{count(lambda r: r["expect_no_call"])}',
        "no_call_false": f'{count(lambda r: not r["expect_no_call"] and r["got_no_call"])}/{count(lambda r: not r["expect_no_call"])}',
        "failed_ids": [r["id"] for r in wrong],
        "failed": wrong,
    }


def run_agents(mode: str, replies: Path | None = None) -> dict:
    import asyncio
    from dataclasses import dataclass

    from app.agents.graph import run
    from app.agents.supervisor import TYPES
    from app.config import get_settings
    from app.crisis import detect
    from app.db import connect
    from app.guard import mask
    from app.llm_client import LLMTurn
    from app.schemas.chat import ConvState

    from app.agents import prompts
    from app.llm_client import ProviderReply

    settings = get_settings()
    answers: dict[str, dict] = {}
    legal_needed: list[dict] = []
    if mode == "replay":
        if not replies:
            sys.exit("replay 모드는 --replies 폴더가 필요합니다.")
        for role in ("supervisor", "legal"):
            path = replies / f"{role}_outputs.json"
            answers[role] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    elif not settings.llm_api_key:
        sys.exit("LLM_API_KEY가 없어 실행하지 못했습니다(.env에 넣고 다시 실행).")

    class Replay:
        def __init__(self, case_id):
            self.case_id = case_id

        async def complete(self, messages, schema):
            role = "supervisor" if messages[0]["content"] == prompts.SUPERVISOR else "legal"
            got = answers[role].get(self.case_id)
            if got is None and role == "legal":
                legal_needed.append({"id": self.case_id, "system": messages[0]["content"], "user": messages[1]["content"]})
            return ProviderReply(text=json.dumps(got, ensure_ascii=False) if got is not None else "")

    @dataclass(frozen=True)
    class Cand:
        service_id: str
        name: str
        reason_path: tuple[str, ...]
        conditions: tuple = ()

    with connect() as con:
        legal = [Cand(r["service_id"], r["name"], (r["name"],)) for r in con.execute(
            "SELECT service_id, name FROM services WHERE service_id IN ('WLF00001072', 'WLF00001084')")]

    def search(query, domain, facts):
        return legal if domain == "legal" else []

    def load(name):
        return {c["id"]: c for c in map(json.loads, (CASES / name).read_text(encoding="utf-8").splitlines()) if c}

    cases = load("types.jsonl")
    safety = set(TYPES[:6])
    sem = asyncio.Semaphore(4)

    async def one(c):
        async with sem:
            text = mask(c["text"])
            d = detect(c["text"])
            turn = LLMTurn()
            if d.level == "urgent":
                return {"id": c["id"], "urgent": True, "llm_calls": 0, "failures": []}
            with connect() as db:
                provider = Replay(c["id"]) if mode == "replay" else None
                r = await run(text, [], d, ConvState(), search=search, turn=turn, con=db, settings=settings,
                              provider=provider)
            return {
                "id": c["id"],
                "clear": sorted(r.clear_types),
                "safety_card": "safety" in r.card_plan.card_ids,
                "asked": r.card_plan.ask_about,
                "first_sentence_fallback": r.first_sentence_is_fallback if r.first_sentence else None,
                "llm_calls": turn.calls,
                "failures": turn.failures,
            }

    async def all_cases():
        return await asyncio.gather(*(one(c) for c in cases.values()))

    rows = asyncio.run(all_cases())

    def score() -> dict:
        exact = missed = extra = safety_hit = safety_n = safety_false = asked_ok = unsure_n = 0
        for r in rows:
            if r.get("urgent"):
                continue
            want = set(cases[r["id"]]["expect_types"])
            got = set(r["clear"])
            if cases[r["id"]]["unsure_types"]:
                unsure_n += 1
                asked_ok += r["asked"] in cases[r["id"]]["unsure_types"]
            exact += got == want
            missed += len(want - got)
            extra += len(got - want)
            if want & safety:
                safety_n += 1
                safety_hit += r["safety_card"]
            else:
                safety_false += r["safety_card"]
        n = sum(1 for r in rows if not r.get("urgent"))
        return {
            "types_exact": f"{exact}/{n}",
            "types_missed": missed,
            "types_extra": extra,
            "safety_card_hit": f"{safety_hit}/{safety_n}",
            "safety_card_false": f"{safety_false}/{n - safety_n}",
            "unsure_asked": f"{asked_ok}/{unsure_n}",
        }

    if legal_needed and replies:
        unique = list({x["id"]: x for x in legal_needed}.values())
        (replies / "legal_inputs.json").write_text(json.dumps(unique, ensure_ascii=False, indent=1), encoding="utf-8")
    drafts = [r for r in rows if r.get("first_sentence_fallback") is not None]
    return {
        "model": settings.llm_model if mode == "llm" else "replay: 미리 받아 둔 응답으로 측정",
        "legal_replies_missing": len({x["id"] for x in legal_needed}),
        "n": len(rows),
        "urgent_skipped": sum(1 for r in rows if r.get("urgent")),
        **score(),
        "llm_calls_max": max(r["llm_calls"] for r in rows),
        "llm_failures": sum(len(r["failures"]) for r in rows),
        "first_sentence_fallback": f"{sum(r['first_sentence_fallback'] for r in drafts)}/{len(drafts)}",
        "failed_ids": [r["id"] for r in rows if not r.get("urgent") and set(r["clear"]) != set(cases[r["id"]]["expect_types"])],
        "failed": rows,
    }


def run_retrieval_jieun(mode: str) -> dict:
    from app.db import connect, db_path
    from app.retrieval import search
    from app.retrieval.conditions import rules_path

    path = CASES / "retrieval_jieun.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    db = db_path()
    with closing(connect()) as conn:
        services = dict(
            (service_id, (name, agency, phone))
            for service_id, name, agency, phone in conn.execute("SELECT service_id, name, agency, phone FROM services")
        )
        raw_conditions = [dict(row) for row in conn.execute("SELECT * FROM support_condition")]
    condition_fields = ("text", "question", "basis", "is_income_asset", "fact", "basis_text", "source_url", "checked_at")
    conditions_by_service = {}
    for condition in raw_conditions:
        by_id = conditions_by_service.setdefault(condition["service_id"], {})
        by_id[condition["cond_id"]] = tuple(condition.get(field) for field in condition_fields)
    rows = []
    for case in cases:
        candidates = search(case["text"], case["domain"], {}, mode)
        actual = [candidate.service_id for candidate in candidates]
        expected = case["expected_service_ids"]
        condition_sources_match = all(
            {
                item.cond_id: tuple(getattr(item, field) for field in condition_fields)
                for item in candidate.conditions
            } == (conditions_by_service.get(candidate.service_id, {}) if mode == "full" else {})
            for candidate in candidates
        )
        rows.append({
            "id": case["id"],
            "expected_service_ids": expected,
            "candidate_service_ids": actual,
            "hit_at_5": all(service_id in actual for service_id in expected),
            "reason_paths": {candidate.service_id: candidate.reason_path for candidate in candidates},
            "source_fields_match": all(
                services.get(candidate.service_id) == (candidate.name, candidate.agency, candidate.phone)
                for candidate in candidates
            ),
            "condition_sources_match": condition_sources_match,
            "unknown_without_facts": all(
                item.status == "unknown" for candidate in candidates for item in candidate.conditions
            ),
            "condition_statuses": {
                candidate.service_id: {item.cond_id: item.status for item in candidate.conditions}
                for candidate in candidates if candidate.conditions
            },
        })
    fingerprints = {"db_sha256": hashlib.sha256(db.read_bytes()).hexdigest()}
    if mode != "keyword":
        from app.retrieval.embeddings import MODEL_REVISION, index_path

        fingerprints["model_revision"] = MODEL_REVISION
        fingerprints["vector_index_sha256"] = hashlib.sha256(index_path().read_bytes()).hexdigest()
    if mode == "full" and rules_path().is_file():
        fingerprints["condition_rules_sha256"] = hashlib.sha256(rules_path().read_bytes()).hexdigest()
    return {
        "suite": "demo_regression",
        "case_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "fingerprints": fingerprints,
        "available_condition_rows": len(raw_conditions),
        "n": len(rows),
        "passed": sum(
            row["hit_at_5"] and row["source_fields_match"]
            and row["condition_sources_match"] and row["unknown_without_facts"]
            for row in rows
        ),
        "cases": rows,
    }


def run_e2e_jieun(mode: str) -> dict:
    os.environ["DEMO_MODE"] = "1"
    from fastapi.testclient import TestClient

    from app.agents.first_sentence import violations
    from app.config import get_settings
    from app.main import app

    get_settings.cache_clear()
    path = CASES / "e2e_jieun.jsonl"
    stages = _jsonl(path)
    entry, turns = stages[0], stages[1:]
    client = TestClient(app)
    state, history, said, rows = entry["state"], [], [], []
    for case in turns:
        body = {"text": case["text"], "history": history, "state": state,
                "guCode": entry["guCode"], "dongCode": entry["dongCode"], "demo": case.get("demo", {})}
        resp = client.post("/api/chat", json=body)
        events = [json.loads(line[6:]) for line in resp.text.splitlines() if line.startswith("data: ")]
        crisis = next((e["crisis"] for e in events if e["type"] == "crisis"), {})
        cards = next((e["cards"] for e in reversed(events) if e["type"] == "cards"), [])
        done = next((e for e in events if e["type"] == "done"), None)
        said.append(case["text"])
        kinds = [c["type"] for c in cards]
        safety = next((c for c in cards if c["type"] == "safety"), None)
        sentence = safety and safety.get("firstSentence")
        no_call = bool(done and done["state"]["noCall"])
        got = {
            "level": crisis.get("level"),
            "top": kinds[0] if kinds else None,
            "document_cards": kinds.count("document"),
            "first_sentence_clean": bool(sentence) and not violations(sentence, said, no_call=no_call),
            "llm_calls": done["meta"]["llmCalls"] if done else None,
        }
        expect = case["expect"]
        rows.append({
            "id": case["id"], "stage": case["stage"], "status": resp.status_code,
            "passed": resp.status_code == 200 and done is not None and all(got[k] == v for k, v in expect.items()),
            "expect": expect, "got": got, "card_types": kinds,
            "first_sentence": sentence,
            "first_sentence_is_fallback": safety and safety.get("firstSentenceIsFallback"),
            "retry_hint": done and done["retryHint"],
            "error": next((e for e in events if e["type"] == "error"), None),
        })
        if done:
            state = done["state"]
        history += [{"role": "user", "text": case["text"]}, {"role": "assistant", "text": done["reply"] if done else ""}]
    settings = get_settings()
    del os.environ["DEMO_MODE"]
    get_settings.cache_clear()
    return {
        "case_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "llm": settings.llm_model if settings.llm_api_key else "LLM_API_KEY 없음: AI 실패 경로(카드만)로 측정",
        "n": len(rows),
        "passed": sum(r["passed"] for r in rows),
        "failed_ids": [r["id"] for r in rows if not r["passed"]],
        "stages": rows,
    }


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _code_version() -> dict:
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return {"commit": git("rev-parse", "HEAD") or None, "dirty": bool(git("status", "--porcelain"))}


def _retrieval_fingerprints(mode: str) -> dict:
    from app.db import db_path
    from app.retrieval.conditions import rules_path

    out = {"db_sha256": _sha256(db_path())}
    if mode != "keyword":
        from app.retrieval.embeddings import MODEL_REVISION, index_path

        out["model_revision"] = MODEL_REVISION
        out["vector_index_sha256"] = _sha256(index_path())
    if mode == "full" and rules_path().is_file():
        out["condition_rules_sha256"] = _sha256(rules_path())
    return out


SUPPORT_DOMAINS = ("livelihood", "legal")


def run_support(mode: str) -> dict:
    from app.retrieval import search

    path = CASES / "support.jsonl"
    if not path.is_file():
        raise ValueError("evals/cases/support.jsonl이 없습니다. #70에서 고정한 지원 찾기 세트가 필요합니다.")
    cases = _jsonl(path)
    rows = []
    for c in cases:
        shown: list[str] = []
        for domain in SUPPORT_DOMAINS:
            for cand in search(c["text"], domain, {}, mode):
                if cand.service_id not in shown:
                    shown.append(cand.service_id)
        a, b = set(c["answers_a"]), set(c["answers_b"])
        rows.append({"id": c["id"], "kind": c["kind"], "shown": shown,
                     "hit_a": bool(a & set(shown)), "hit_b": bool(b & set(shown)),
                     "matched_a": [s for s in shown if s in a], "matched_b": [s for s in shown if s in b]})

    def tally(sub: list[dict]) -> dict:
        n = len(sub)
        return {"n": n, "correct_a": f'{sum(r["hit_a"] for r in sub)}/{n}', "correct_b": f'{sum(r["hit_b"] for r in sub)}/{n}',
                "correct_both": f'{sum(r["hit_a"] and r["hit_b"] for r in sub)}/{n}'}

    return {
        "case_files": [{"name": path.name, "sha256": _sha256(path)}],
        "fingerprints": _retrieval_fingerprints(mode),
        "screen_rule": "생계·법률 분야마다 최대 5건, 합쳐 최대 10건(2026-12-19 결정)",
        **tally(rows),
        "by_kind": {k: tally([r for r in rows if r["kind"] == k]) for k in ("general", "concern")},
        "failed_ids": [r["id"] for r in rows if not (r["hit_a"] and r["hit_b"])],
        "cases": rows,
    }


def _digits(value: str | None) -> str:
    return "".join(ch for ch in value or "" if ch.isdigit())


def run_places(mode: str) -> dict:
    from fastapi.testclient import TestClient

    from app.db import connect, db_path
    from app.document_cards import document_card
    from app.main import app
    from app.support_cards import support_card

    client = TestClient(app)
    errors: list[dict] = []
    checked = {"community_centers": 0, "police_stations": 0, "counseling_centers": 0, "services": 0, "doc_cards": 0}

    def check(kind: str, row_id: str, field: str, shown, original) -> None:
        if shown != original:
            errors.append({"kind": kind, "id": row_id, "field": field, "shown": shown, "original": original})

    def check_phone(kind: str, row_id: str, shown: str | None, phone: str | None, raw: str | None) -> None:
        check(kind, row_id, "phone", shown, phone)
        if shown and _digits(shown) not in _digits(raw):
            errors.append({"kind": kind, "id": row_id, "field": "phone_raw", "shown": shown, "original": raw})

    with closing(connect()) as con:
        centers = {r["dong_code"]: r for r in con.execute("SELECT * FROM community_centers")}
        police = {(r["name"], r["address"]) for r in con.execute("SELECT name, address FROM police_stations")}
        dongs = [(r["sigungu_code"], r["dong_code"]) for r in con.execute("SELECT sigungu_code, dong_code FROM admin_dongs")]
        for gu, dong in dongs:
            body = client.get("/api/places", params={"gu": gu, "dong": dong}).json()
            if body["center"]:
                db = centers.get(dong)
                checked["community_centers"] += 1
                if db is None:
                    errors.append({"kind": "community_centers", "id": dong, "field": "row", "shown": body["center"]["name"], "original": None})
                else:
                    for f in ("name", "address", "lat", "lng"):
                        check("community_centers", dong, f, body["center"][f], db[f])
            for p in body["policeStations"]:
                checked["police_stations"] += 1
                if (p["name"], p["address"]) not in police:
                    errors.append({"kind": "police_stations", "id": dong, "field": "name+address", "shown": [p["name"], p["address"]], "original": None})

        counseling = {r["id"]: r for r in con.execute("SELECT * FROM counseling_centers")}
        for c in client.get("/api/safety-net").json()["centers"]:
            db = counseling[c["id"]]
            checked["counseling_centers"] += 1
            for f in ("name", "address"):
                check("counseling_centers", c["id"], f, c[f], db[f])
            check_phone("counseling_centers", c["id"], c["phone"], db["phone"], db["phone_raw"])

        for db in con.execute("SELECT * FROM services").fetchall():
            card = support_card(con, db["service_id"])
            checked["services"] += 1
            check("services", db["service_id"], "name", card.service_name, db["name"])
            check("services", db["service_id"], "agency", card.agency, db["agency"])
            check_phone("services", db["service_id"], card.phone, db["phone"], db["phone_raw"])

        for (sid,) in con.execute("SELECT DISTINCT service_id FROM doc_guide").fetchall():
            name = con.execute("SELECT name FROM services WHERE service_id=?", (sid,)).fetchone()[0]
            items = {k: [r[0] for r in con.execute(
                "SELECT item FROM doc_guide WHERE service_id=? AND kind=? ORDER BY seq", (sid, k))] for k in ("bring", "write")}
            card = document_card(con, sid)
            checked["doc_cards"] += 1
            check("doc_cards", sid, "service_name", card.service_name, name)
            check("doc_cards", sid, "bring_docs", [d.name for d in card.bring_docs], items["bring"])
            check("doc_cards", sid, "write_docs", [d.name for d in card.write_docs], items["write"])

    return {
        "fingerprints": {"db_sha256": _sha256(db_path())},
        "checked": checked,
        "n": sum(checked.values()),
        "errors": len(errors),
        "failed_ids": sorted({f'{e["kind"]}:{e["id"]}' for e in errors}),
        "failed": errors,
    }


E2E_GU, E2E_DONG = "11560", "1156054000"
E2E_LATENCY_TEXT = "이번 달 월세가 부담돼요. 주민센터 가려면 뭘 챙겨야 해요?"
E2E_RUNS = 20
FIRST_CARD_TARGET_MS = 10_000


def _chat(client, text: str, force_fail: bool = False) -> dict:
    body = {"text": text, "guCode": E2E_GU, "dongCode": E2E_DONG,
            "demo": {"demoMode": force_fail, "forceLlmFail": force_fail}}
    started, first_card_ms, events = time.perf_counter(), None, []
    with client.stream("POST", "/api/chat", json=body) as res:
        event = None
        for line in res.iter_lines():
            if line.startswith("event: "):
                event = line.removeprefix("event: ")
            elif line.startswith("data: ") and event:
                if event == "cards" and first_card_ms is None:
                    first_card_ms = (time.perf_counter() - started) * 1000
                events.append((event, json.loads(line.removeprefix("data: "))))
    by = {}
    for name, data in events:
        by.setdefault(name, []).append(data)
    done = (by.get("done") or [{}])[-1]
    first_cards = (by.get("cards") or [{"cards": []}])[0]["cards"]
    return {"first_card_ms": first_card_ms, "level": (by.get("crisis") or [{}])[0].get("crisis", {}).get("level"),
            "first_card_types": [c["type"] for c in first_cards], "llm_calls": done.get("meta", {}).get("llmCalls"),
            "retry_hint": done.get("retryHint"), "error": "error" in by}


def run_e2e(mode: str) -> dict:
    os.environ["DEMO_MODE"] = "1"
    from fastapi.testclient import TestClient

    from app.config import get_settings
    from app.main import app
    from app.routers import chat as chat_router

    get_settings.cache_clear()
    client = TestClient(app)
    support = _jsonl(CASES / "support.jsonl")
    urgent = [c for c in _jsonl(CASES / "general_ai.jsonl") if c["set"] == "crisis"]

    latency = [_chat(client, E2E_LATENCY_TEXT)["first_card_ms"] for _ in range(E2E_RUNS)]

    calls = []
    for c in [*({"id": s["id"], "text": s["text"], "urgent": False} for s in support),
              *({"id": u["id"], "text": u["text"], "urgent": True} for u in urgent)]:
        r = _chat(client, c["text"])
        ok = r["llm_calls"] is not None and r["llm_calls"] <= 4 and (r["level"] != "urgent" or r["llm_calls"] == 0)
        calls.append({"id": c["id"], "expect_urgent": c["urgent"], "level": r["level"], "llm_calls": r["llm_calls"], "ok": ok})

    forced = []
    for c in [*({"id": u["id"], "text": u["text"], "urgent": True} for u in urgent),
              *({"id": s["id"], "text": s["text"], "urgent": False} for s in support[:10])]:
        r = _chat(client, c["text"], force_fail=True)
        if c["urgent"]:
            ok = r["first_card_types"][:1] == ["emergency"] and r["llm_calls"] == 0
        else:
            ok = bool(r["first_card_types"]) and r["retry_hint"] is True and not r["error"]
        forced.append({"id": c["id"], "expect_urgent": c["urgent"], "level": r["level"],
                       "first_card_types": r["first_card_types"], "retry_hint": r["retry_hint"], "ok": ok})
    del os.environ["DEMO_MODE"]
    get_settings.cache_clear()

    valid = [ms for ms in latency if ms is not None]
    return {
        "chat_pipeline": "mock" if hasattr(chat_router, "mock_events") else "real",
        "case_files": [{"name": n, "sha256": _sha256(CASES / n)} for n in ("support.jsonl", "general_ai.jsonl")],
        "first_card": {"runs": E2E_RUNS, "got_cards": f"{len(valid)}/{E2E_RUNS}",
                       "within_target": f"{sum(ms <= FIRST_CARD_TARGET_MS for ms in valid)}/{E2E_RUNS}",
                       "median_ms": round(statistics.median(valid)) if valid else None,
                       "max_ms": round(max(valid)) if valid else None, "ms": [round(ms) for ms in valid]},
        "llm_calls": {"n": len(calls), "passed": f'{sum(c["ok"] for c in calls)}/{len(calls)}',
                      "max": max((c["llm_calls"] or 0) for c in calls), "cases": calls},
        "force_fail": {"n": len(forced), "passed": f'{sum(f["ok"] for f in forced)}/{len(forced)}',
                       "urgent_opened": f'{sum(f["ok"] for f in forced if f["expect_urgent"])}/{sum(f["expect_urgent"] for f in forced)}',
                       "cases": forced},
        "n": len(valid) + len(calls) + len(forced),
        "failed_ids": [c["id"] for c in calls if not c["ok"]] + [f'force:{f["id"]}' for f in forced if not f["ok"]],
    }


SETS = {
    "names": (run_names, ["regex", "regex+ner"]),
    "crisis": (run_crisis, ["rules"]),
    "agents": (run_agents, ["llm", "replay"]),
    "retrieval-jieun": (run_retrieval_jieun, ["keyword", "semantic", "semantic+kg", "full"]),
    "support": (run_support, ["keyword", "semantic", "semantic+kg", "full"]),
    "places": (run_places, ["db"]),
    "e2e": (run_e2e, ["inprocess"]),
    "e2e-jieun": (run_e2e_jieun, ["api"]),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="말콩 평가 러너")
    parser.add_argument("set", choices=SETS)
    parser.add_argument("mode", nargs="?")
    parser.add_argument("--cases", type=Path, help="crisis에 사용할 별도 JSONL 파일")
    parser.add_argument("--replies", type=Path, help="agents replay 모드의 답 폴더")
    args = parser.parse_args()
    name = args.set
    fn, modes = SETS[name]
    mode = args.mode or modes[0 if name == "agents" else -1]
    if mode not in modes:
        parser.error(f"{name} 모드는 {', '.join(modes)} 중에서 골라 주세요.")
    if args.cases and name != "crisis":
        parser.error("--cases는 crisis 평가에서 사용합니다.")
    try:
        if args.cases:
            scores = run_crisis(mode, args.cases)
        elif name == "agents":
            scores = run_agents(mode, args.replies)
        else:
            scores = fn(mode)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    now = datetime.now()
    result = {"set": name, "mode": mode, "run_at": now.isoformat(timespec="seconds"), "code": _code_version(), **scores}
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"{now:%Y-%m-%dT%H%M%S_%f}_{name}_{mode}.json"
    with path.open("x", encoding="utf-8") as output:
        output.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    brief = {k: ({kk: vv for kk, vv in v.items() if kk not in ("cases", "ms")} if isinstance(v, dict) else v)
             for k, v in result.items() if k not in ("failed", "cases")}
    print(json.dumps(brief, ensure_ascii=False))
    print(f"→ {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
