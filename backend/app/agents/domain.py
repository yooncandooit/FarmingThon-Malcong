"""생계(livelihood)·법률(legal) 에이전트. 각 LLM ≤1회(05 명세서 §4-2).

검색(retrieval)이 준 후보 id 안에서만 고르게 하고, 프롬프트에는 id·추천 경로·조건만 넣는다.
이름·전화번호는 넣지 않는다(검토 후 DB 값으로 채움).
"""

import asyncio
import json
import logging

from app.agents.prompts import LEGAL, LIVELIHOOD
from app.agents.state import AgentState, CandidateLike, Deps
from app.guard.wrap import wrap_user
from app.llm_client import call
from app.schemas.agents import Domain, DomainOutput

log = logging.getLogger("malcong.agents")

PROMPTS: dict[Domain, str] = {"livelihood": LIVELIHOOD, "legal": LEGAL}
MAX_CANDIDATES = 5


def _candidate_lines(candidates: list[CandidateLike]) -> str:
    rows = [
        {
            "service_id": c.service_id,
            "reason_path": list(c.reason_path),
            "conditions": [{"cond_id": x.cond_id, "status": x.status} for x in c.conditions],
        }
        for c in candidates
    ]
    return "\n".join(json.dumps(r, ensure_ascii=False) for r in rows)


def messages(domain: Domain, state: AgentState, candidates: list[CandidateLike]) -> list[dict]:
    user_said = [*state.get("masked_history", []), state["masked_text"]]
    summary = state["conv"].prep_items.situation_summary
    content = "\n\n".join(
        filter(
            None,
            [
                "이용자 글(이전 → 이번 순):\n" + wrap_user("\n".join(user_said[-5:])),
                f"상황 요약: {wrap_user(summary)}" if summary and domain == "livelihood" else "",
                "후보(이 안에서만 고른다):\n" + _candidate_lines(candidates),
            ],
        )
    )
    return [{"role": "system", "content": PROMPTS[domain]}, {"role": "user", "content": content}]


async def find(domain: Domain, state: AgentState, deps: Deps) -> list[CandidateLike]:
    # TODO(결정#C4): 대화에서 뽑은 사실(facts)이 아직 없어 조건은 대부분 unknown으로 나온다
    try:
        found = await asyncio.to_thread(deps.search, state["masked_text"], domain, {})
    except Exception as e:  # 검색이 죽어도 턴은 이어 간다(카드 없이). 본문은 남기지 않는다
        log.error("search_error domain=%s type=%s", domain, type(e).__name__)
        return []
    return list(found)[:MAX_CANDIDATES]


async def run_domain(domain: Domain, state: AgentState, deps: Deps) -> AgentState:
    candidates = await find(domain, state, deps)
    out = None
    if candidates:  # 후보가 없으면 고를 것이 없으니 LLM을 부르지 않는다
        res = await call(
            messages(domain, state, candidates),
            DomainOutput,
            turn=deps.turn,
            provider=deps.provider,
            settings=deps.settings,
        )
        out = res.data if res.ok else None
    return {"candidates": {domain: candidates}, "domain_out": {domain: out}}
