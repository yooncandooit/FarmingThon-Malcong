"""Check curated conditions against explicit structured facts."""

import hashlib
import math
import operator
import os
from contextlib import closing
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator

from app.config import ROOT
from app.db import connect

from . import Condition, ConditionStatus

OPERATORS = {
    "eq": operator.eq,
    "lt": operator.lt,
    "lte": operator.le,
    "gt": operator.gt,
    "gte": operator.ge,
}


def _is_number(value: object) -> bool:
    return type(value) is int or (type(value) is float and math.isfinite(value))


class Rule(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)
    fact: str
    op: Literal["eq", "lt", "lte", "gt", "gte"]
    value: bool | int | float | str
    unit: str | None = None
    condition_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")

    @model_validator(mode="after")
    def check_comparison(self) -> "Rule":
        if not self.fact.strip():
            raise ValueError("The fact key must not be blank")
        if self.op != "eq" and not _is_number(self.value):
            raise ValueError("Ordered comparisons require a numeric value")
        if self.unit is not None and (not self.unit.strip() or not _is_number(self.value)):
            raise ValueError("Units require a non-empty unit and a numeric value")
        return self


RULES = TypeAdapter(dict[str, dict[str, Rule]])


def rules_path() -> Path:
    return Path(os.environ.get("MALCONG_CONDITION_RULES") or ROOT / "data/kg/support_condition_rules.json")


def assess(rule: Rule | None, facts: dict) -> ConditionStatus:
    if rule is None:
        return "unknown"
    value = facts.get(rule.fact)
    if isinstance(value, dict):
        if value.get("unit") != rule.unit or value.get("conflicted"):
            return "unknown"
        value = value.get("value")
    elif rule.unit is not None:
        return "unknown"

    compatible = (
        _is_number(value) if _is_number(rule.value)
        else type(value) is type(rule.value)
    )
    if not compatible:
        return "unknown"
    if rule.unit in ("KRW", "vehicles") and (type(value) is not int or value < 0):
        return "unknown"
    return "met" if OPERATORS[rule.op](value, rule.value) else "not_met"


def check(service_ids: list[str], facts: dict) -> dict[str, tuple[Condition, ...]]:
    if not service_ids:
        return {}
    placeholders = ", ".join("?" for _ in service_ids)
    with closing(connect()) as db:
        rows = db.execute(
            "SELECT * FROM support_condition "
            f"WHERE service_id IN ({placeholders}) ORDER BY service_id, cond_id",
            service_ids,
        ).fetchall()
    if not rows:
        return {}

    path = rules_path()
    rules = RULES.validate_json(path.read_bytes()) if path.is_file() else {}
    result: dict[str, list[Condition]] = {}
    for row in map(dict, rows):
        service_id = row["service_id"]
        cond_id = row["cond_id"]
        text = row["text"]
        rule = rules.get(service_id, {}).get(cond_id)
        if rule and rule.condition_sha256 and rule.condition_sha256 != hashlib.sha256(text.encode()).hexdigest():
            rule = None
        condition = Condition(
            cond_id=cond_id,
            text=text,
            status=assess(rule, facts),
            question=row["question"],
            basis=row["basis"],
            is_income_asset=bool(row["is_income_asset"]),
            fact=row.get("fact"),
            basis_text=row.get("basis_text"),
            source_url=row.get("source_url"),
            checked_at=row.get("checked_at"),
        )
        result.setdefault(service_id, []).append(condition)
    return {service_id: tuple(conditions) for service_id, conditions in result.items()}
