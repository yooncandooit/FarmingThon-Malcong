import json
import sqlite3
from dataclasses import dataclass

from app.agents import prompts
from app.llm_client import ProviderReply


@dataclass(frozen=True)
class Cond:
    cond_id: str
    text: str
    status: str = "unknown"
    question: str | None = None
    is_income_asset: bool = False


@dataclass(frozen=True)
class Cand:
    service_id: str
    name: str
    reason_path: tuple[str, ...]
    conditions: tuple[Cond, ...] = ()


SERVICES = {
    "WLF00003201": ("주거급여", "1600-0777"),
    "WLF00000917": ("긴급복지 주거지원", "129"),
    "WLF00003180": ("긴급복지 생계지원", "129"),
    "WLF00001072": ("폭력 피해자 무료법률지원", "132"),
    "WLF00001084": ("여성긴급전화 1366", "1366"),
}

CANDIDATES = {
    "livelihood": [
        Cand(
            "WLF00003201",
            "주거급여",
            ("월세가 부담된다", "주거비 부담", "주거급여"),
            (
                Cond("C01", "중위소득 48% 이하", "met", "가구 소득이 얼마인가요?", is_income_asset=True),
                Cond("C02", "임차 가구", "unknown", "월세로 살고 계신가요?"),
            ),
        ),
        Cand("WLF00003180", "긴급복지 생계지원", ("생활비", "긴급복지 생계지원"), (Cond("C01", "위기 사유", "met"),)),
    ],
    "legal": [
        Cand("WLF00001072", "폭력 피해자 무료법률지원", ("카드를 가지고 있다", "돈 관리 통제", "폭력 피해자 무료법률지원")),
        Cand("WLF00001084", "여성긴급전화 1366", ("돈 관리 통제", "여성긴급전화 1366")),
    ],
}


def fake_search(query: str, domain: str, facts: dict) -> list[Cand]:
    return list(CANDIDATES[domain])


def empty_search(query: str, domain: str, facts: dict) -> list[Cand]:
    return []


def fake_db() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.execute(
        "CREATE TABLE services (service_id TEXT, name TEXT, summary TEXT, agency TEXT, phone TEXT,"
        " source TEXT, checked_at TEXT)"
    )
    con.executemany(
        "INSERT INTO services VALUES (?, ?, '요약', '기관', ?, '한국사회보장정보원 중앙부처 복지서비스', '2026-12-01')",
        [(sid, name, phone) for sid, (name, phone) in SERVICES.items()],
    )
    return con


ROLES = {prompts.SUPERVISOR: "supervisor", prompts.LIVELIHOOD: "livelihood", prompts.LEGAL: "legal"}


class RoleProvider:
    def __init__(self, **replies):
        self.replies = {role: list(r) for role, r in replies.items()}
        self.seen: list[tuple[str, list[dict]]] = []

    async def complete(self, messages, schema):
        system = messages[0]["content"]
        role = next(r for p, r in ROLES.items() if system.startswith(p))
        self.seen.append((role, messages))
        queue = self.replies.get(role, [])
        reply = queue.pop(0) if queue else "깨진 답"
        return ProviderReply(text=reply if isinstance(reply, str) else json.dumps(reply, ensure_ascii=False))
