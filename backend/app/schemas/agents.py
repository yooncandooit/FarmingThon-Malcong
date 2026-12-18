from typing import Literal

from app.schemas.base import LlmModel

Domain = Literal["livelihood", "legal"]


class RiskFactor(LlmModel):
    item: str
    clarity: Literal["clear", "unclear"]
    evidence: str


class LlmPrepItems(LlmModel):
    situation_summary: str = ""
    questions: list[str] = []


class SupervisorOutput(LlmModel):

    needs: list[Domain] = []
    risk_factors: list[RiskFactor] = []
    raise_concern: bool = False
    prep_items: LlmPrepItems = LlmPrepItems()


class CondCheck(LlmModel):
    cond_id: str
    status: Literal["match", "mismatch", "unknown"]


class Pick(LlmModel):
    service_id: str
    reason: str
    next_action: str
    conditions: list[CondCheck] = []


class DomainOutput(LlmModel):

    picks: list[Pick] = []
    doc_card_service_id: str | None = None
    first_sentence: str | None = None
