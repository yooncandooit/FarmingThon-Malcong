import sqlite3

from app.db import source
from app.places import find_center
from app.schemas.base import Source
from app.schemas.cards import Channel, DocItem, DocumentCard
from app.schemas.places import SEOUL_ALL_GU

SRC_DOC = "서류 안내 수작업 표(공식 안내를 항목으로 정리)"
SRC_CHANNEL = "통화 없는 상담 채널 수작업 표(공식 안내 기준)"
CHANNEL_ORDER = {"chat": 0, "sms": 1, "web": 2}


class DocumentNotAvailable(LookupError):
    def __init__(self, service_id: str, reason: str):
        super().__init__(f"{service_id}: {reason}")
        self.service_id = service_id
        self.reason = reason


def _items(rows: list[sqlite3.Row], kind: str) -> list[DocItem]:
    return [DocItem(name=r["item"], issue_url=r["issue_url"], note=r["note"]) for r in rows if r["kind"] == kind]


def _rows_source(name: str, rows: list[sqlite3.Row]) -> Source:
    return source(name, min(r["checked_at"] for r in rows))


def document_card(con: sqlite3.Connection, service_id: str, dong_code: str | None = None) -> DocumentCard:
    svc = con.execute("SELECT name FROM services WHERE service_id = ?", (service_id,)).fetchone()
    if svc is None:
        raise DocumentNotAvailable(service_id, "unknown_service")
    rows = con.execute(
        "SELECT kind, seq, item, issue_url, note, checked_at FROM doc_guide"
        " WHERE service_id = ? ORDER BY kind, seq",
        (service_id,),
    ).fetchall()
    routes = [r for r in rows if r["kind"] == "route"]
    if not rows or not routes:
        raise DocumentNotAvailable(service_id, "no_doc_rows")

    center = None
    if dong_code and not dong_code.startswith(SEOUL_ALL_GU):
        found = find_center(con, dong_code)
        center = found[0] if found else None

    return DocumentCard(
        id=f"document:{service_id}",
        source=_rows_source(SRC_DOC, rows),
        service_id=service_id,
        service_name=svc["name"],
        bring_docs=_items(rows, "bring"),
        write_docs=_items(rows, "write"),
        apply_route=" / ".join(r["item"] for r in routes),
        apply_url=next((r["issue_url"] for r in routes if r["issue_url"]), None),
        center=center,
    )


def nonphone_channels(con: sqlite3.Connection) -> tuple[list[Channel], Source]:
    rows = con.execute("SELECT id, name, kind, url, hours, checked_at FROM nonphone_channels").fetchall()
    if not rows:
        raise LookupError("nonphone_channels가 비어 있다. data/pipeline/build.py를 다시 실행하세요")
    channels = []
    for r in sorted(rows, key=lambda r: (CHANNEL_ORDER.get(r["kind"], 9), r["id"])):
        if r["kind"] == "sms":
            channels.append(Channel(kind="sms", name=r["name"], phone=r["url"].removeprefix("sms:"), hours=r["hours"]))
        else:
            channels.append(Channel(kind=r["kind"], name=r["name"], url=r["url"], hours=r["hours"]))
    return channels, _rows_source(SRC_CHANNEL, rows)
