import sqlite3
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Annotated, Literal, Protocol, TypedDict

from app.config import Settings
from app.crisis import Detection
from app.llm_client import LLMTurn, Provider
from app.schemas.agents import Domain, DomainOutput, SupervisorOutput
from app.schemas.cards import ConditionView
from app.schemas.chat import ConvState


class ConditionLike(Protocol):
    cond_id: str
    text: str
    status: Literal["met", "unknown", "not_met"]
    question: str | None
    is_income_asset: bool


class CandidateLike(Protocol):
    service_id: str
    name: str
    reason_path: Sequence[str]
    conditions: Sequence[ConditionLike]


SearchFn = Callable[[str, Domain, dict], Sequence[CandidateLike]]


def _merge(a: dict, b: dict) -> dict:
    return {**a, **b}


class AgentState(TypedDict, total=False):
    masked_text: str
    masked_history: list[str]
    detection: Detection
    conv: ConvState

    supervisor: SupervisorOutput | None
    clear_types: list[str]
    unclear_types: list[str]
    concern_raised: bool
    domains: list[Domain]

    candidates: Annotated[dict[str, list[CandidateLike]], _merge]
    domain_out: Annotated[dict[str, DomainOutput | None], _merge]

    reviewed: "Reviewed"


@dataclass
class Deps:
    turn: LLMTurn
    search: SearchFn
    con: sqlite3.Connection
    provider: Provider | None = None
    settings: Settings | None = None


@dataclass(frozen=True)
class ReviewedPick:
    service_id: str
    reason: str | None
    next_action: str | None
    conditions: tuple[ConditionView, ...]


@dataclass(frozen=True)
class Reviewed:
    picks: dict[str, ReviewedPick] = field(default_factory=dict)
    conditions: dict[str, tuple[ConditionView, ...]] = field(default_factory=dict)
    doc_service_id: str | None = None
    first_sentence_draft: str | None = None
