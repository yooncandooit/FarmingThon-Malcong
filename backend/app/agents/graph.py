"""에이전트 그래프와 `run()`(agents/외부 모델.md, 05 명세서 §1).

START → supervisor(LLM 1회) → livelihood ∥ legal(각 ≤1회, 필요한 것만) → reviewer(코드) → END
그 뒤 카드 순서(ranking)·되묻기·첫 문장 검사는 코드로 정한다. LLM은 관여하지 않는다.

정상 흐름의 LLM 호출은 최대 3회, 파싱 실패 재시도를 포함한 상한은 4회(llm_client가 센다).
긴급(urgent)은 라우터가 먼저 끝내므로 여기 오지 않는다. 와도 LLM 없이 순서만 정한다.
"""

from dataclasses import dataclass, field

from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph

from app.agents.domain import run_domain
from app.agents.first_sentence import check_first_sentence
from app.agents.ranking import CardPlan, plan_cards
from app.agents.reviewer import review
from app.agents.state import AgentState, Deps, Reviewed, ReviewedPick, SearchFn
from app.agents.supervisor import supervise
from app.crisis import Detection
from app.llm_client import LLMTurn
from app.schemas.cards import SupportCard
from app.schemas.chat import ConvState
from app.support_cards import support_card

# 결정#C2 되묻기 문장(2026-12-19 확정). 07 §2-3 unsure일 때 쓴다.
FOLLOWUP_BY_TYPE = {
    "control": "돈을 쓰거나 카드를 쓰는 걸 다른 사람이 정하고 있나요?",
    "isolation": "누구를 만나거나 연락하는 걸 막는 사람이 있나요?",
    "anger": "함께 있을 때 겁이 나거나 눈치를 보게 되나요?",
    "physical": "다친 곳이 있다면, 어떻게 다치게 됐는지 말해 줄 수 있나요?",
    "sexual": "원하지 않는 일이 있었다면, 편한 만큼만 말해 줄 수 있나요?",
    "stalking": "원하지 않는데 계속 찾아오거나 연락하는 사람이 있나요?",
    "money": "이번 달 생활비가 부족한가요, 소득이 줄었나요?",
    "housing": "월세를 내기 어려운가요, 지낼 곳이 걱정되나요?",
    "medical": "병원비를 내기 어려운 상황인가요?",
}


@dataclass(frozen=True)
class AgentResult:
    """#47(/api/chat)이 카드를 조립할 때 쓰는 결과. 긴급·안전·서류 카드 본문은 라우터가 DB·고정값으로 만든다."""

    card_plan: CardPlan  # 화면 순서 그대로의 카드 id
    support_cards: dict[str, SupportCard] = field(default_factory=dict)  # "support:<id>" → DB 값 + 검토 통과한 AI 설명
    first_sentence: str | None = None  # 안전 카드가 있을 때만. 고치기·건너뛰기는 화면 몫
    first_sentence_is_fallback: bool = False
    followup_question: str | None = None
    clear_types: tuple[str, ...] = ()  # 안내 한 줄(notice) 고르기용. 화면에 유형을 보여 주지 않는다
    # 검토를 통과한 추천 전체(07 표 밖 포함). 카드는 card_plan만 그린다. AI 실패 때 #47이 검색 카드로 쓸 수 있다
    picks: dict[str, ReviewedPick] = field(default_factory=dict)
    # LLM 호출이 하나라도 성공했는지. False면 규칙·검색만으로 만든 결과라 #47이 '다시 시도' 상태로 보낸다.
    # 일부만 실패하면 True이고, 실패한 노드는 이미 대체(고정 첫 문장·검색 후보)로 채워져 있다.
    llm_ok: bool = False
    state: ConvState = field(default_factory=ConvState)


def _deps(config: RunnableConfig) -> Deps:
    return config["configurable"]["deps"]


async def _supervisor(state: AgentState, config: RunnableConfig) -> AgentState:
    return await supervise(state, _deps(config))


async def _livelihood(state: AgentState, config: RunnableConfig) -> AgentState:
    return await run_domain("livelihood", state, _deps(config))


async def _legal(state: AgentState, config: RunnableConfig) -> AgentState:
    return await run_domain("legal", state, _deps(config))


async def _reviewer(state: AgentState, config: RunnableConfig) -> AgentState:
    # async: 동기 노드는 LangGraph가 다른 스레드에서 돌려 sqlite 연결을 못 쓴다
    reviewed = review(
        state.get("domain_out", {}),
        state.get("candidates", {}),
        _deps(config).con,
        doc_service_id=state["conv"].doc_service_id,
    )
    return {"reviewed": reviewed}


def _route(state: AgentState) -> list[str]:
    return list(state["domains"]) or ["reviewer"]


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("supervisor", _supervisor)
    g.add_node("livelihood", _livelihood)
    g.add_node("legal", _legal)
    g.add_node("reviewer", _reviewer)
    g.add_edge(START, "supervisor")
    # 반환한 노드들이 같은 단계에서 병렬로 돈다. 둘 다 끝나면 reviewer가 한 번 돈다.
    g.add_conditional_edges("supervisor", _route, ["livelihood", "legal", "reviewer"])
    g.add_edge("livelihood", "reviewer")
    g.add_edge("legal", "reviewer")
    g.add_edge("reviewer", END)
    return g.compile()


GRAPH = build_graph()


def _followup(plan: CardPlan, reviewed: Reviewed) -> str | None:
    """되묻기 1개(결정#C2): 모호한 유형이 있으면 미리 쓴 질문, 없으면 맨 위 지원의 확인 안 된 조건 질문."""
    if plan.ask_about:
        return FOLLOWUP_BY_TYPE.get(plan.ask_about)
    for card_id in plan.card_ids:
        kind, _, service_id = card_id.partition(":")
        if kind not in ("document", "support"):
            continue
        for cond in reviewed.conditions.get(service_id, ()):
            if cond.status == "unknown" and cond.question:
                return cond.question
    return None


def _support_cards(plan: CardPlan, reviewed: Reviewed, deps: Deps) -> dict[str, SupportCard]:
    out = {}
    for card_id in plan.card_ids:
        kind, _, service_id = card_id.partition(":")
        if kind != "support" or (card := support_card(deps.con, service_id)) is None:
            continue
        pick = reviewed.picks.get(service_id)
        out[card_id] = card.model_copy(
            update={
                "reason": pick.reason if pick else None,
                "next_action": pick.next_action if pick else None,
                "conditions": list(reviewed.conditions.get(service_id, ())),
            }
        )
    return out


async def run(
    masked_text: str,
    masked_history: list[str],
    detection: Detection,
    conv: ConvState,
    *,
    search: SearchFn,
    turn: LLMTurn,
    con,
    provider=None,
    settings=None,
) -> AgentResult:
    """이용자 1턴. 입력 문장은 이미 가린(guard.mask) 것이어야 한다. 호출 수는 `turn.calls`."""
    if detection.level == "urgent":
        plan = plan_cards((), urgent=True, concern_raised=conv.concern_raised, doc_service_id=conv.doc_service_id)
        return AgentResult(card_plan=plan, state=conv)

    deps = Deps(turn=turn, search=search, con=con, provider=provider, settings=settings)
    start: AgentState = {
        "masked_text": masked_text,
        "masked_history": masked_history,
        "detection": detection,
        "conv": conv,
        "candidates": {},
        "domain_out": {},
    }
    final = await GRAPH.ainvoke(start, config={"configurable": {"deps": deps}})

    reviewed: Reviewed = final["reviewed"]
    conv = final["conv"].model_copy(
        update={"doc_service_id": reviewed.doc_service_id, "no_call": conv.no_call or detection.no_call}
    )
    plan = plan_cards(
        final["clear_types"],
        final["unclear_types"],
        concern_raised=final["concern_raised"],
        doc_service_id=reviewed.doc_service_id,
    )
    sentence, fallback = None, False
    if "safety" in plan.card_ids:
        sentence, fallback = check_first_sentence(
            reviewed.first_sentence_draft, [*masked_history, masked_text], no_call=conv.no_call
        )
    return AgentResult(
        card_plan=plan,
        support_cards=_support_cards(plan, reviewed, deps),
        first_sentence=sentence,
        first_sentence_is_fallback=fallback,
        followup_question=_followup(plan, reviewed),
        clear_types=tuple(final["clear_types"]),
        picks=reviewed.picks,
        llm_ok=final.get("supervisor") is not None or any(v is not None for v in final.get("domain_out", {}).values()),
        state=conv,
    )
