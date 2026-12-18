"""검토(reviewer). LLM 없이 코드로만 대조, 같은 입력이면 항상 같은 결과(결정#A3, 05 명세서 §4-4).

- 후보(retrieval이 DB 원본에서 준 것) 밖 id, DB에 없는 id는 버린다. 원본에 없는 내용은 더하지 않는다.
- 조건 상태는 코드 판정(retrieval)만 쓴다. LLM의 조건 판단은 쓰지 않는다(프롬프트도 비워 두라고 함).
  소득·재산 조건은 언제나 unknown(결정#C4). mismatch는 순서에만 쓰고 화면에 "해당 안 됨"으로 쓰지 않는다.
- 추천 이유·다음 행동에 번호(숫자 3개 이상, 한글로 쓴 번호), 기관 이름 같은 말, 제도 이름이 섞이면 그 문장만 비운다(절대 규칙 2·8).
- 도메인 LLM이 실패하면 그 도메인 후보 위에서부터 이유 없이 채운다(검색 카드로 대체).
"""

import re
import sqlite3

from app.agents.state import CandidateLike, Reviewed, ReviewedPick
from app.schemas.agents import DomainOutput
from app.schemas.cards import ConditionView

FALLBACK_PICKS = 3
DOMAINS = ("livelihood", "legal")  # 순서 고정 → 같은 입력이면 같은 출력
_DIGIT = re.compile(r"\d")  # 숫자 3개 이상이면 번호로 본다: 1366, 1 3 6 6, 02-…
_SPELLED = re.compile(r"[공영일이삼사오육칠팔구]{3,}")  # "일삼육육" 같은 한글로 쓴 번호
# 기관 이름처럼 보이는 말. 이름·기관은 DB 값만 쓴다(절대 규칙 2). 쉼터는 어디에도 노출하지 않는다(절대 규칙 8)
_INSTITUTION = re.compile(r"센터|상담소|쉼터|보호시설|경찰서|공단|재단|협회|지원단|사무소")
_CODE_STATUS = {"met": "match", "not_met": "mismatch"}  # retrieval → 화면 표기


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
        doc_service_id=chosen or doc_service_id,  # 서류 카드는 지우지 않는다(결정#C14)
        first_sentence_draft=legal.first_sentence if legal else None,
    )
