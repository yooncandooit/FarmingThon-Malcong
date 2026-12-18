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
from app.replies import NO_CARD_QUESTION
from app.schemas.cards import SupportCard
from app.schemas.chat import ConvState
from app.support_cards import support_card

@dataclass(frozen=True)
class AgentResult:
    card_plan: CardPlan
    support_cards: dict[str, SupportCard] = field(default_factory=dict)
    first_sentence: str | None = None
    first_sentence_is_fallback: bool = False
    followup_question: str | None = None
    clear_types: tuple[str, ...] = ()
    picks: dict[str, ReviewedPick] = field(default_factory=dict)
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
    g.add_conditional_edges("supervisor", _route, ["livelihood", "legal", "reviewer"])
    g.add_edge("livelihood", "reviewer")
    g.add_edge("legal", "reviewer")
    g.add_edge("reviewer", END)
    return g.compile()


GRAPH = build_graph()


def _followup(plan: CardPlan, reviewed: Reviewed) -> str | None:
    if plan.followup_question:
        return plan.followup_question
    for card_id in plan.card_ids:
        kind, _, service_id = card_id.partition(":")
        if kind not in ("document", "support"):
            continue
        for cond in reviewed.conditions.get(service_id, ()):
            if cond.status == "unknown" and cond.question:
                return cond.question
    return None if plan.card_ids else NO_CARD_QUESTION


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
