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
    try:
        found = await asyncio.to_thread(deps.search, state["masked_text"], domain, {})
    except Exception as e:
        log.error("search_error domain=%s type=%s", domain, type(e).__name__)
        return []
    return list(found)[:MAX_CANDIDATES]


async def run_domain(domain: Domain, state: AgentState, deps: Deps) -> AgentState:
    candidates = await find(domain, state, deps)
    out = None
    if candidates:
        res = await call(
            messages(domain, state, candidates),
            DomainOutput,
            turn=deps.turn,
            provider=deps.provider,
            settings=deps.settings,
        )
        out = res.data if res.ok else None
    return {"candidates": {domain: candidates}, "domain_out": {domain: out}}
