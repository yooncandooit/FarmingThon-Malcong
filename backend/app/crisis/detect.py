import re
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

import yaml

from app.schemas.crisis import Crisis, CrisisLevel

RULES = Path(__file__).with_name("rules.yaml")
_NOISE = re.compile(r"[\s\W_]+")
_CLAUSE_BOUNDARY = re.compile(r"[.!?…。！？,，;\n]+|(?<=요)\s+|그런데|하지만|근데|그러나")


@dataclass(frozen=True)
class Detection:
    level: CrisisLevel = "none"
    category: str | None = None
    types: tuple[str, ...] = ()
    matched: tuple[str, ...] = field(default=(), repr=False)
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
    return _rules()["exclude"].sub("|", _NOISE.sub("", text.lower()))


def _negated(match: re.Match, text: str) -> bool:
    r = _rules()
    return bool(r["neg"].search(text[match.end() : match.end() + r["neg_window"]].split("|")[0]))


def _find(pat: re.Pattern, text: str, negatable: bool = False) -> str | None:
    for m in pat.finditer(text):
        if not negatable or not _negated(m, text):
            return m.group()
    return None


def _incident_hits(pattern: re.Pattern, clauses: list[str]) -> tuple[str | None, str | None]:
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
    r = _rules()
    clauses = [_compact(clause) for clause in _CLAUSE_BOUNDARY.split(text)]
    compact = "|".join(clauses)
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
        if (hit := historical_hits.get(cat) or _find(pat, compact, negatable=True))
    }
    if hits:
        return Detection("concern", "concern", tuple(hits), tuple(hits.values()), no_call)
    return Detection(no_call=no_call)
