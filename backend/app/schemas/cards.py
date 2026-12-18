from typing import Annotated, Literal

from pydantic import Field

from app.schemas.base import ApiModel, Place, Source

SAFETY_CARD_TITLE = "통화 없이 전문상담 시작하기"
DOCUMENT_NOTICE = "상황에 따라 더 필요할 수 있어요. 최종 확인: 주민센터"
FIRST_SENTENCE_FALLBACK = "상담받고 싶은 일이 있는데 지금은 전화하기 어려워요."
FIRST_SENTENCE_FALLBACK_PLAIN = "상담받고 싶은 일이 있어요."


def first_sentence_fallback(no_call: bool) -> str:
    return FIRST_SENTENCE_FALLBACK if no_call else FIRST_SENTENCE_FALLBACK_PLAIN


class CardBase(ApiModel):
    id: str
    source: Source


class Channel(ApiModel):

    kind: Literal["chat", "sms", "call", "web"]
    name: str
    phone: str | None = None
    url: str | None = None
    hours: str | None = None


class EmergencyCard(CardBase):

    type: Literal["emergency"] = "emergency"
    channels: list[Channel]
    police_station: Place | None = None


class SafetyCard(CardBase):

    type: Literal["safety"] = "safety"
    title: str = SAFETY_CARD_TITLE
    channels: list[Channel]
    first_sentence: str | None = None
    first_sentence_is_fallback: bool = False


class DocItem(ApiModel):
    name: str
    issue_url: str | None = None
    note: str | None = None


class DocumentCard(CardBase):

    type: Literal["document"] = "document"
    service_id: str
    service_name: str
    bring_docs: list[DocItem]
    write_docs: list[DocItem]
    apply_route: str
    apply_url: str | None = None
    center: Place | None = None
    notice: str = DOCUMENT_NOTICE
    verify_at: str = "주소지 동 주민센터"


ConditionStatus = Literal["match", "mismatch", "unknown"]


class ConditionView(ApiModel):
    cond_id: str
    text: str
    status: ConditionStatus = "unknown"
    question: str | None = None


class SupportCard(CardBase):

    type: Literal["support"] = "support"
    service_id: str
    service_name: str
    summary: str | None = None
    agency: str | None = None
    phone: str | None = None
    reason: str | None = None
    next_action: str | None = None
    conditions: list[ConditionView] = []
    verify_at: str


Card = Annotated[
    EmergencyCard | SafetyCard | DocumentCard | SupportCard,
    Field(discriminator="type"),
]
