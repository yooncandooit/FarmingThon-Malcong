"""에이전트 그래프의 상태와 검색 계약(05 명세서 §4, §5).

State에는 원문이 아니라 가린(mask) 텍스트만 담는다(agents/외부 모델.md).
검색 후보 타입은 retrieval(#45)이 정한다. 여기서는 에이전트가 읽는 필드만 Protocol로 적어
retrieval 구현과 테스트용 가짜 검색을 같은 방식으로 주입받는다.
"""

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
    status: Literal["met", "unknown", "not_met"]  # 코드가 판정(retrieval.conditions)
    question: str | None
    is_income_asset: bool  # 소득·재산 조건은 에이전트 출력과 상관없이 unknown(결정#C4)


class CandidateLike(Protocol):
    service_id: str
    name: str  # DB 원본. LLM 문장에 섞였는지 검토가 대조할 때만 쓴다
    reason_path: Sequence[str]
    conditions: Sequence[ConditionLike]


# retrieval.search(query, domain, facts) 와 같은 모양
SearchFn = Callable[[str, Domain, dict], Sequence[CandidateLike]]


def _merge(a: dict, b: dict) -> dict:
    """생계·법률 노드가 병렬로 같은 키에 쓰므로 합친다."""
    return {**a, **b}


class AgentState(TypedDict, total=False):
    # 입력(호출하는 쪽이 채움)
    masked_text: str  # 이번 턴 이용자 문장(가린 것)
    masked_history: list[str]  # 이전 이용자 문장들(가린 것). 첫 문장 검사의 '당사자가 쓴 표현' 범위
    detection: Detection  # 규칙 위기 판정. 에이전트는 낮추지 못한다
    conv: ConvState

    # 총괄 후
    supervisor: SupervisorOutput | None  # LLM 실패면 None
    clear_types: list[str]
    unclear_types: list[str]
    concern_raised: bool
    domains: list[Domain]  # 코드가 정한 부를 에이전트

    # 생계·법률 후(병렬 쓰기)
    candidates: Annotated[dict[str, list[CandidateLike]], _merge]
    domain_out: Annotated[dict[str, DomainOutput | None], _merge]

    # 검토 후
    reviewed: "Reviewed"


@dataclass
class Deps:
    """노드가 함께 쓰는 도구. 요청마다 하나(LLMTurn이 턴 단위 호출 수를 센다)."""

    turn: LLMTurn
    search: SearchFn
    con: sqlite3.Connection  # 읽기 전용 정제 DB(app.db.connect)
    provider: Provider | None = None  # 테스트에서 가짜 LLM을 넣는다
    settings: Settings | None = None


@dataclass(frozen=True)
class ReviewedPick:
    service_id: str
    reason: str | None  # 검토에서 지워졌거나 AI가 실패하면 None
    next_action: str | None
    conditions: tuple[ConditionView, ...]  # 코드 판정(retrieval) 그대로


@dataclass(frozen=True)
class Reviewed:
    picks: dict[str, ReviewedPick] = field(default_factory=dict)  # service_id → 검토를 통과한 추천
    conditions: dict[str, tuple[ConditionView, ...]] = field(default_factory=dict)  # 후보 전체의 조건 판정
    doc_service_id: str | None = None
    first_sentence_draft: str | None = None
