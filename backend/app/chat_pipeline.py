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
from app.schemas.cards import FIRST_SENTENCE_FALLBACK, Card, DocumentCard, SafetyCard, SupportCard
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
CHAT_CALL_LIMIT = 3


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
