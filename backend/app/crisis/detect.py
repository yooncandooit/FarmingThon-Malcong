"""규칙 기반 위기 감지. LLM·네트워크를 쓰지 않는다(절대 규칙 1).

규칙은 `rules.yaml`이 단일 출처. 단계는 07 위험요인기준표 §4:
긴급 신호(자해 포함) → urgent, 안전 유형 표현 → concern, 그 밖 → none.
"""

import re
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

import yaml

from app.schemas.crisis import Crisis, CrisisLevel

RULES = Path(__file__).with_name("rules.yaml")
_NOISE = re.compile(r"[\s\W_]+")  # 띄어쓰기·특수문자
_CLAUSE_BOUNDARY = re.compile(r"[.!?…。！？,，;\n]+|(?<=요)\s+|그런데|하지만|근데|그러나")


@dataclass(frozen=True)
class Detection:
    """내부 결과. matched·types는 응답에 넣지 않는다(절대 규칙 7) → `to_api()`로 줄인다."""

    level: CrisisLevel = "none"
    category: str | None = None  # urgent 범주 키, "self_harm", 또는 "concern"
    types: tuple[str, ...] = ()  # concern의 안전 유형(07 §2-1). 카드 고르기(#33)용
    matched: tuple[str, ...] = field(default=(), repr=False)  # 걸린 원문 조각. 로그 금지
    no_call: bool = False

    def to_api(self) -> Crisis:
        return Crisis(level=self.level, category=self.category, no_call=self.no_call)


@cache
def _rules() -> dict:
    raw = yaml.safe_load(RULES.read_text(encoding="utf-8"))

    def comp(patterns: list[str]) -> re.Pattern:
        return re.compile("|".join(f"(?:{p})" for p in patterns))

    neg = raw["negation"]
    incident_time = raw["incident_time"]
    return {
        "exclude": comp(raw["exclude"]),
        "neg": re.compile(neg["pattern"]),
        "neg_window": neg["window"],
        "urgent": {k: comp(v) for k, v in raw["urgent"].items()},
        "historical_types": incident_time["concern_types"],
        "time_cue": re.compile(rf"(?P<past>{incident_time['past']})|{incident_time['current']}"),
        "retrospective": re.compile(incident_time["retrospective"]),
        "self_harm": comp(raw["self_harm"]),
        "concern": {k: comp(v) for k, v in raw["concern"].items()},
        "no_call": comp(raw["no_call"]),
    }


def _compact(text: str) -> str:
    """띄어쓰기·특수문자를 없애고 흔한 말(exclude)을 지운 문장. 원문을 따로 보지 않는 이유는 rules.yaml 머리말."""
    return _rules()["exclude"].sub("|", _NOISE.sub("", text.lower()))


def _negated(match: re.Match, text: str) -> bool:
    r = _rules()
    return bool(r["neg"].search(text[match.end() : match.end() + r["neg_window"]]))


def _find(pat: re.Pattern, text: str, negatable: bool = False) -> str | None:
    """걸린 조각을 돌려준다. negatable이면 바로 뒤에 부정 표현이 온 매칭은 버린다(결정#B5)."""
    for m in pat.finditer(text):
        if not negatable or not _negated(m, text):
            return m.group()
    return None


def _incident_hits(pattern: re.Pattern, clauses: list[str]) -> tuple[str | None, str | None]:
    """감금·미행·침입에서 현재/불명확한 신호와 명시된 과거 신호를 구분한다(#32)."""
    rules = _rules()
    historical = None
    for clause in clauses:
        for hit in pattern.finditer(clause):
            if _negated(hit, clause):
                continue
            cues = list(rules["time_cue"].finditer(clause, 0, hit.start()))
            past = bool(cues and cues[-1].group("past"))
            if past or rules["retrospective"].match(clause, hit.end()):
                historical = hit.group()
            else:
                return hit.group(), historical
    return None, historical


def detect(text: str, history: list[str] | None = None) -> Detection:
    """이번 턴 문장으로 단계를 정한다. history(이전 이용자 문장)는 통화 불가 신호에만 쓴다.

    지난 턴의 긴급 표현은 다시 울리지 않는다: 이용자가 "지금은 안전해요"로 대화를 이어 갈 수 있어야 해서(결정#B6).
    """
    r = _rules()
    compact = _compact(text)
    clauses = [_compact(clause) for clause in _CLAUSE_BOUNDARY.split(text)]
    no_call = any(_find(r["no_call"], _compact(t)) for t in [text, *(history or [])])

    historical_hits = {}
    for cat, pat in r["urgent"].items():
        if cat in r["historical_types"]:
            hit, historical = _incident_hits(pat, clauses)
            if historical and (concern_type := r["historical_types"][cat]):
                historical_hits[concern_type] = historical
        else:
            hit = _find(pat, compact, negatable=True)
        if hit:
            return Detection("urgent", cat, matched=(hit,), no_call=no_call)
    if hit := _find(r["self_harm"], compact, negatable=True):
        return Detection("urgent", "self_harm", matched=(hit,), no_call=no_call)

    hits = {
        cat: hit for cat, pat in r["concern"].items()
        if (hit := historical_hits.get(cat) or _find(pat, compact))
    }
    if hits:
        return Detection("concern", "concern", tuple(hits), tuple(hits.values()), no_call)
    return Detection(no_call=no_call)
