import sqlite3

from app.db import source
from app.schemas.cards import SupportCard

DEFAULT_VERIFY_AT = "주소지 동 주민센터"


def support_card(con: sqlite3.Connection, service_id: str, verify_at: str = DEFAULT_VERIFY_AT) -> SupportCard | None:
    r = con.execute(
        "SELECT service_id, name, summary, agency, phone, source, checked_at FROM services WHERE service_id = ?",
        (service_id,),
    ).fetchone()
    if r is None:
        return None
    return SupportCard(
        id=f"support:{r['service_id']}",
        source=source(r["source"], r["checked_at"]),
        service_id=r["service_id"],
        service_name=r["name"],
        summary=r["summary"],
        agency=r["agency"],
        phone=r["phone"],
        verify_at=verify_at,
    )


def support_cards(con: sqlite3.Connection, service_ids: list[str]) -> list[SupportCard]:
    out, seen = [], set()
    for sid in service_ids:
        if sid in seen:
            continue
        seen.add(sid)
        card = support_card(con, sid)
        if card is not None:
            out.append(card)
    return out
