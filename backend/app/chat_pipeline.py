"""한 턴의 위기 판정, 즉시 카드, 모델 보강을 SSE 이벤트로 만든다."""

import asyncio
import sqlite3
import time
from collections.abc import AsyncIterator
from contextlib import closing, contextmanager
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from app.chat_cards import assemble_cards
from app.crisis import Detection, detect
from app.crisis.emergency import emergency_card
from app.db import connect
from app.guard.mask import mask
from app.llm_client import LLMTurn
from app.replies import notice_for, quick_replies_for
from app.retrieval import Candidate, search
from app.schemas.agents import Domain
from app.schemas.cards import Card, DocumentCard, SafetyCard, SupportCard, first_sentence_fallback
from app.schemas.chat import ChatRequest, ConvState, Meta, PrepItems
from app.schemas.sse import CardsEvent, ChatEvent, CrisisEvent, DoneEvent

if TYPE_CHECKING:
    from app.agents.graph import AgentResult

CAUTION_REPLY = "이야기해 줘서 고마워요. 통화 없이 상담을 시작할 수 있는 방법을 준비했어요."
SUPPORT_REPLY = "확인해 볼 수 있는 안내를 정리했어요."
NO_SUPPORT_REPLY = "어떤 도움이 필요하신지 조금 더 알려 주세요. 가까운 주민센터에서도 확인할 수 있어요."
URGENT_REPLY = "지금 바로 도움을 요청할 수 있는 곳을 위에 띄웠어요."
AI_FAIL_REPLY = "지금은 AI 설명을 불러오지 못했어요. 찾은 안내는 그대로 볼 수 있어요."
AI_FAIL_NO_CARDS = "지금은 AI 설명을 불러오지 못했어요. 잠시 후 다시 시도해 주세요."


@dataclass
class ChatMetrics:
    request_id: str
    started: float = field(default_factory=time.perf_counter)
    stages: dict[str, int] = field(default_factory=dict)
    turn: LLMTurn | None = None
    error_code: str | None = None

    @contextmanager
    def measure(self, stage: str):
        started = time.perf_counter()
        try:
            yield
        finally:
            self.stages[stage] = int((time.perf_counter() - started) * 1000)

    def meta(self) -> Meta:
        return Meta(
            llm_calls=self.turn.calls if self.turn else 0,
            ms=int((time.perf_counter() - self.started) * 1000),
            tokens=(self.turn.tokens or None) if self.turn else None,
        )


@dataclass
class PreparedTurn:
    text: str
    history: list[str]
    state: ConvState
    cards: list[Card]
    candidates: dict[Domain, list[Candidate]]


def judge(req: ChatRequest) -> Detection:
    history = [turn.text for turn in req.history if turn.role == "user"]
    detected = detect(req.text, history)
    return replace(detected, no_call=detected.no_call or req.state.no_call)


def _masked_state(state: ConvState) -> ConvState:
    return state.model_copy(update={
        "summary": mask(state.summary),
        "prep_items": PrepItems(
            situation_summary=mask(state.prep_items.situation_summary),
            questions=[mask(question) for question in state.prep_items.questions],
        ),
    })


def find_candidates(text: str, domain: Domain, facts: dict) -> list[Candidate]:
    try:
        return search(text, domain, facts)
    except FileNotFoundError:
        # 의미 검색 파일이 준비되기 전에도 기존 로컬 키워드 검색으로 안내한다.
        return search(text, domain, facts, mode="keyword")


def _prepare(req: ChatRequest, detection: Detection, state: ConvState, metrics: ChatMetrics) -> PreparedTurn:
    from app.agents.reviewer import conditions_of

    with metrics.measure("guard"):
        text = mask(req.text)
        history = [mask(item.text) for item in req.history if item.role == "user"]
        state = _masked_state(state)
    with metrics.measure("search"):
        primary: Domain = "legal" if state.concern_raised else "livelihood"
        candidates = {primary: find_candidates(text, primary, {})}
        if primary == "livelihood" and search(text, "legal", {}, mode="keyword"):
            candidates["legal"] = find_candidates(text, "legal", {})
        by_id = {candidate.service_id: candidate for group in candidates.values() for candidate in group}
    with metrics.measure("first_cards"):
        with closing(connect()) as con:
            cards = assemble_cards(con, detection, state, gu_code=req.gu_code, dong_code=req.dong_code, support_ids=by_id)
        cards = [
            card.model_copy(update={"conditions": list(conditions_of(by_id[card.service_id]))})
            if isinstance(card, SupportCard) and card.service_id in by_id else card
            for card in cards
        ]
    return PreparedTurn(text, history, _set_document_state(state, cards), cards, candidates)


def _set_document_state(state: ConvState, cards: list[Card]) -> ConvState:
    doc_service_id = next((card.service_id for card in cards if isinstance(card, DocumentCard)), None)
    return state.model_copy(update={"doc_service_id": doc_service_id})


def _fallback_sentence(card: Card, no_call: bool) -> Card:
    """첫 문장이 비면 고정 문장(결정#C12). 통화 불가 신호가 없으면 '전화하기 어렵다'를 넣지 않는다."""
    if isinstance(card, SafetyCard) and card.first_sentence is None:
        return card.model_copy(update={
            "first_sentence": first_sentence_fallback(no_call), "first_sentence_is_fallback": True,
        })
    return card


def _emergency_cards(req: ChatRequest, detection: Detection, state: ConvState) -> list[Card]:
    with closing(connect()) as con:
        cards = assemble_cards(con, detection, state, gu_code=req.gu_code, dong_code=req.dong_code)
    return [_fallback_sentence(card, state.no_call) for card in cards]


async def run_agent(prepared: PreparedTurn, detection: Detection, turn: LLMTurn) -> "AgentResult":
    from app.agents.graph import run

    def search(query: str, domain: Domain, facts: dict) -> list[Candidate]:
        if query == prepared.text and not facts and domain in prepared.candidates:
            return prepared.candidates[domain]
        return find_candidates(query, domain, facts)

    with closing(connect()) as con:
        return await run(prepared.text, prepared.history, detection, prepared.state, search=search, turn=turn, con=con)


def _final_cards(req: ChatRequest, detection: Detection, prepared: PreparedTurn, result: "AgentResult") -> tuple[list[Card], ConvState]:
    state = result.state.model_copy(update={
        "no_call": prepared.state.no_call,
        "concern_raised": prepared.state.concern_raised or result.state.concern_raised,
        "doc_service_id": prepared.state.doc_service_id or result.state.doc_service_id,
    })
    existing = {card.id: card for card in prepared.cards if isinstance(card, SupportCard)}
    with closing(connect()) as con:
        cards = assemble_cards(
            con, detection, state, gu_code=req.gu_code, dong_code=req.dong_code,
            support_ids=[card.service_id for card in result.support_cards.values()],
        )
    hydrated = []
    for card in cards:
        if isinstance(card, SafetyCard):
            card = card.model_copy(update={
                "first_sentence": result.first_sentence,
                "first_sentence_is_fallback": result.first_sentence_is_fallback,
            })
            card = _fallback_sentence(card, state.no_call)
        elif isinstance(card, SupportCard):
            previous = existing.get(card.id) or card
            reviewed = result.support_cards.get(card.id)
            if reviewed is not None:
                card = card.model_copy(update={
                    "reason": reviewed.reason,
                    "next_action": reviewed.next_action,
                    "conditions": reviewed.conditions or previous.conditions,
                })
            else:
                card = previous
        hydrated.append(card)
    return hydrated, _masked_state(_set_document_state(state, hydrated))


async def chat_events(req: ChatRequest, metrics: ChatMetrics) -> AsyncIterator[ChatEvent]:
    with metrics.measure("crisis"):
        detection = judge(req)
    state = req.state.model_copy(update={
        "no_call": detection.no_call,
        "concern_raised": detection.level == "concern" or req.state.concern_raised,
    })
    yield CrisisEvent(crisis=detection.to_api())

    if detection.level == "urgent":
        with metrics.measure("first_cards"):
            try:
                cards = await asyncio.to_thread(_emergency_cards, req, detection, state)
            except (sqlite3.Error, OSError, LookupError, ValueError):
                metrics.error_code = "emergency_data_unavailable"
                cards = [emergency_card(detection)]
        yield CardsEvent(cards=cards)
        yield DoneEvent(reply=URGENT_REPLY, state=state, meta=metrics.meta())
        return

    prepared = await asyncio.to_thread(_prepare, req, detection, state, metrics)
    turn = metrics.turn = LLMTurn.for_request(req.demo)
    if turn.force_fail:
        prepared.cards = [_fallback_sentence(card, prepared.state.no_call) for card in prepared.cards]
    yield CardsEvent(cards=prepared.cards)

    result = None
    if not turn.force_fail:
        with metrics.measure("agents"):
            result = await run_agent(prepared, replace(detection, matched=()), turn)
    # 일부 노드만 실패하면 run()이 이미 대체(고정 첫 문장·검색 후보)로 채웠으니 결과를 쓴다.
    # LLM 호출이 하나도 성공하지 못했을 때만 '다시 시도' 상태로 보낸다.
    if turn.failures:
        metrics.error_code = next(iter(turn.failures))
    if result is None or not result.llm_ok:
        metrics.error_code = "forced" if turn.force_fail else metrics.error_code or "agent_unavailable"
        yield DoneEvent(
            reply=AI_FAIL_REPLY if prepared.cards else AI_FAIL_NO_CARDS,
            retry_hint=True, notice=notice_for(detection), state=prepared.state, meta=metrics.meta(),
        )
        return

    with metrics.measure("final_cards"):
        final_detection = replace(
            detection,
            level="concern" if result.state.concern_raised else detection.level,
            types=tuple(dict.fromkeys((*detection.types, *result.clear_types))),
        )
        cards, final_state = await asyncio.to_thread(_final_cards, req, final_detection, prepared, result)
    yield CardsEvent(cards=cards)
    reply = CAUTION_REPLY if final_state.concern_raised else SUPPORT_REPLY if cards else NO_SUPPORT_REPLY
    yield DoneEvent(
        reply=reply, followup_question=result.followup_question,
        quick_replies=quick_replies_for(
            final_detection, concern_raised=final_state.concern_raised, ai_failed=False, has_cards=bool(cards),
        ),
        notice=notice_for(final_detection), state=final_state, meta=metrics.meta(),
    )
