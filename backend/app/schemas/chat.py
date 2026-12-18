from typing import Literal

from pydantic import Field

from app.schemas.base import ApiModel
from app.schemas.cards import Card
from app.schemas.crisis import Crisis

MAX_LLM_CALLS = 4


class Turn(ApiModel):
    role: Literal["user", "assistant"]
    text: str


class PrepItems(ApiModel):
    """준비서 항목. 총괄 에이전트가 채우고 대화 상태에 누적한다."""

    situation_summary: str = ""
    questions: list[str] = []


class ConvState(ApiModel):
    """클라이언트가 메모리에 보관하고 매 요청 그대로 보내는 누적 상태."""

    concern_raised: bool = False
    no_call: bool = False
    doc_service_id: str | None = None
    prep_items: PrepItems = PrepItems()
    summary: str = ""


class DemoFlags(ApiModel):
    demo_mode: bool = False
    force_llm_fail: bool = False


class ChatRequest(ApiModel):
    text: str = Field(min_length=1, max_length=2000)
    history: list[Turn] = []
    state: ConvState = ConvState()
    gu_code: str = Field(pattern=r"^\d{5}$")
    dong_code: str | None = Field(default=None, pattern=r"^\d{10}$")
    demo: DemoFlags = DemoFlags()


class Meta(ApiModel):
    llm_calls: int = Field(ge=0, le=MAX_LLM_CALLS)
    ms: int = Field(ge=0)
    tokens: int | None = None


class ChatResponse(ApiModel):
    """한 턴의 최종 결과. SSE로 보낼 때는 `app/schemas/sse.py` 이벤트로 나눠 보낸다."""

    crisis: Crisis
    cards: list[Card]
    reply: str
    followup_question: str | None = None
    retry_hint: bool = False
    quick_replies: list[str] = []
    notice: str | None = None
    state: ConvState
    meta: Meta
