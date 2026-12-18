"""총괄(supervisor). LLM 1회 + 코드 후처리(05 명세서 §4-1).

LLM은 유형·필요 분야·준비서 항목만 제안한다. 아래는 모두 코드가 정한다.
- 목록 밖 유형, 근거(evidence)가 이용자 글에 없는 유형은 버린다(07 §4).
- 안전 우려는 규칙 판정·이전 상태·LLM 신호 중 하나라도 있으면 켠다. 끄지 않는다(결정#B7).
- 부를 에이전트(생계·법률)를 정한다. LLM이 실패해도 규칙 판정만으로 이어 간다.
"""

import re

from app.agents.prompts import SUPERVISOR
from app.agents.ranking import LIFE_SUPPORTS, SAFETY_SUPPORTS
from app.agents.state import AgentState, Deps
from app.guard.wrap import wrap_user
from app.llm_client import call
from app.schemas.agents import Domain, SupervisorOutput
from app.schemas.chat import PrepItems

TYPES = (*SAFETY_SUPPORTS, *LIFE_SUPPORTS)  # 07 §2-1·2-2 표 순서
HISTORY_TURNS = 4  # 총괄에 보여 줄 이전 이용자 문장 수
MAX_PREP_QUESTIONS = 5
MIN_EVIDENCE = 4  # 공백·문장부호 뺀 글자 수. "이" 같은 한 글자 근거는 어디에나 있어 근거가 못 된다
_NOISE = re.compile(r"[\s\"'“”‘’.,!?…。·~]+")


def _squash(text: str) -> str:
    return _NOISE.sub("", text)


def messages(state: AgentState) -> list[dict]:
    history = state.get("masked_history", [])[-HISTORY_TURNS:]
    parts = []
    if history:
        parts.append("이전 이용자 글:\n" + wrap_user("\n".join(history)))
    parts.append("이번 이용자 글:\n" + wrap_user(state["masked_text"]))
    return [{"role": "system", "content": SUPERVISOR}, {"role": "user", "content": "\n\n".join(parts)}]


def _types(out: SupervisorOutput | None, said: str) -> tuple[list[str], list[str]]:
    clear: dict[str, None] = {}
    unclear: dict[str, None] = {}
    for f in out.risk_factors if out else ():
        evidence = _squash(f.evidence)
        if f.item not in TYPES or len(evidence) < MIN_EVIDENCE or evidence not in said:
            continue  # 목록 밖이거나 근거가 이용자 글에 없음
        (clear if f.clarity == "clear" else unclear)[f.item] = None
    return list(clear), [t for t in unclear if t not in clear]


def _prep(old: PrepItems, out: SupervisorOutput | None) -> PrepItems:
    if out is None:
        return old
    questions = list(dict.fromkeys([*old.questions, *(q.strip() for q in out.prep_items.questions if q.strip())]))
    return PrepItems(
        situation_summary=out.prep_items.situation_summary.strip() or old.situation_summary,
        questions=questions[:MAX_PREP_QUESTIONS],
    )


def postprocess(state: AgentState, out: SupervisorOutput | None) -> AgentState:
    detection, conv = state["detection"], state["conv"]
    said = _squash(" ".join([*state.get("masked_history", []), state["masked_text"]]))
    clear, unclear = _types(out, said)
    # 규칙이 잡은 안전 유형은 코드 판정이라 그대로 확실한 유형에 넣는다
    clear = list(dict.fromkeys([*clear, *(t for t in detection.types if t in TYPES)]))
    unclear = [t for t in unclear if t not in clear]

    concern = (
        conv.concern_raised
        or detection.level == "concern"
        or bool(out and out.raise_concern)
        or any(t in SAFETY_SUPPORTS for t in clear)
    )

    domains: list[Domain]
    if out is None:  # LLM 실패: 서류·생계 안내는 계속, 안전 우려면 상담 경로도
        domains = ["livelihood", "legal"] if concern else ["livelihood"]
    else:
        want_livelihood = "livelihood" in out.needs or any(t in LIFE_SUPPORTS for t in clear)
        want_legal = "legal" in out.needs or concern
        domains = [d for d, on in (("livelihood", want_livelihood), ("legal", want_legal)) if on]

    return {
        "supervisor": out,
        "clear_types": clear,
        "unclear_types": unclear,
        "concern_raised": concern,
        "domains": domains,
        "conv": conv.model_copy(update={"concern_raised": concern, "prep_items": _prep(conv.prep_items, out)}),
    }


async def supervise(state: AgentState, deps: Deps) -> AgentState:
    res = await call(messages(state), SupervisorOutput, turn=deps.turn, provider=deps.provider, settings=deps.settings)
    return postprocess(state, res.data if res.ok else None)
