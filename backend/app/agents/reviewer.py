import re
import sqlite3

from app.agents.state import CandidateLike, Reviewed, ReviewedPick
from app.schemas.agents import DomainOutput
from app.schemas.cards import ConditionView

FALLBACK_PICKS = 3
DOMAINS = ("livelihood", "legal")
_DIGIT = re.compile(r"\d")
_SPELLED = re.compile(r"[공영일이삼사오육칠팔구]{3,}")
_INSTITUTION = re.compile(r"센터|상담소|쉼터|보호시설|경찰서|공단|재단|협회|지원단|사무소")
_CODE_STATUS = {"met": "match", "not_met": "mismatch"}


def _clean(text: str | None, names: tuple[str, ...]) -> str | None:
    text = (text or "").strip()
    if (
        not text
        or len(_DIGIT.findall(text)) >= 3
        or _SPELLED.search(text)
        or _INSTITUTION.search(text)
        or any(n and n in text for n in names)
    ):
        return None
    return text


def conditions_of(candidate: CandidateLike) -> tuple[ConditionView, ...]:
    return tuple(
        ConditionView(
            cond_id=c.cond_id,
            text=c.text,
            status="unknown" if c.is_income_asset else _CODE_STATUS.get(c.status, "unknown"),
            question=c.question,
        )
        for c in candidate.conditions
    )


def _known(con: sqlite3.Connection, ids: list[str]) -> set[str]:
    if not ids:
        return set()
    rows = con.execute(f"SELECT service_id FROM services WHERE service_id IN ({','.join('?' * len(ids))})", ids)
    return {r[0] for r in rows}


def review(
    domain_out: dict[str, DomainOutput | None],
    candidates: dict[str, list[CandidateLike]],
    con: sqlite3.Connection,
    *,
    doc_service_id: str | None = None,
) -> Reviewed:
    by_domain = {d: {c.service_id: c for c in candidates.get(d, [])} for d in DOMAINS}
    known = _known(con, [sid for d in DOMAINS for sid in by_domain[d]])
    names = tuple(c.name for d in DOMAINS for c in by_domain[d].values())

    conditions: dict[str, tuple[ConditionView, ...]] = {}
    for d in DOMAINS:
        for sid, c in by_domain[d].items():
            if sid in known:
                conditions.setdefault(sid, conditions_of(c))

    picks: dict[str, ReviewedPick] = {}
    for d in DOMAINS:
        out = domain_out.get(d)
        cands = by_domain[d]
        raw = (
            [(p.service_id, p.reason, p.next_action) for p in out.picks]
            if out
            else [(sid, None, None) for sid in list(cands)[:FALLBACK_PICKS]]
        )
        for sid, reason, action in raw:
            if sid not in cands or sid not in known or sid in picks:
                continue
            picks[sid] = ReviewedPick(sid, _clean(reason, names), _clean(action, names), conditions[sid])

    live = domain_out.get("livelihood")
    chosen = live.doc_card_service_id if live else None
    if chosen not in by_domain["livelihood"] or chosen not in known:
        chosen = None
    legal = domain_out.get("legal")
    return Reviewed(
        picks=picks,
        conditions=conditions,
        doc_service_id=chosen or doc_service_id,
        first_sentence_draft=legal.first_sentence if legal else None,
    )
