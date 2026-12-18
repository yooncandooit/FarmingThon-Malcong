from typing import Annotated, Literal

from pydantic import Field

from app.schemas.base import ApiModel
from app.schemas.cards import Card
from app.schemas.chat import ChatResponse, ConvState, Meta
from app.schemas.crisis import Crisis


class CrisisEvent(ApiModel):
    type: Literal["crisis"] = "crisis"
    crisis: Crisis


class CardsEvent(ApiModel):
    type: Literal["cards"] = "cards"
    cards: list[Card]


class DoneEvent(ApiModel):
    type: Literal["done"] = "done"
    reply: str
    followup_question: str | None = None
    retry_hint: bool = False
    quick_replies: list[str] = []
    notice: str | None = None
    state: ConvState
    meta: Meta


class ErrorEvent(ApiModel):
    type: Literal["error"] = "error"
    code: str
    message: str


ChatEvent = Annotated[
    CrisisEvent | CardsEvent | DoneEvent | ErrorEvent,
    Field(discriminator="type"),
]


def to_sse(event: CrisisEvent | CardsEvent | DoneEvent | ErrorEvent) -> str:
    return f"event: {event.type}\ndata: {event.model_dump_json()}\n\n"


def response_to_events(resp: ChatResponse) -> list[CrisisEvent | CardsEvent | DoneEvent]:
    return [
        CrisisEvent(crisis=resp.crisis),
        CardsEvent(cards=resp.cards),
        DoneEvent(
            reply=resp.reply,
            followup_question=resp.followup_question,
            retry_hint=resp.retry_hint,
            quick_replies=resp.quick_replies,
            notice=resp.notice,
            state=resp.state,
            meta=resp.meta,
        ),
    ]
