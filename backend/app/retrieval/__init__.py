"""Local welfare service retrieval."""

from dataclasses import dataclass, replace
import re
import unicodedata
from typing import Literal

from .catalog import Service, load_services

Domain = Literal["livelihood", "legal"]
Mode = Literal["keyword", "semantic", "semantic+kg", "full"]
ConditionStatus = Literal["met", "unknown", "not_met"]

MODES = ("keyword", "semantic", "semantic+kg", "full")
LIMIT = 5
DOMAIN_TAGS = {
    "livelihood": {"생활지원", "주거"},
    "legal": {"법률"},
}
DOMAIN_NAMES = {
    "livelihood": ("생계", "주거", "월세", "임대주택", "주택바우처", "생활비"),
    "legal": ("법률", "법적", "소송", "1366", "여성긴급전화", "폭력피해", "폭력 피해"),
}
WORDS = re.compile(r"[^\W_]+")
PARTICLE = re.compile(r"(?:에서는|에게서|까지|부터|으로|에서|에게|라도|만|[은는이가을를에의도와과])$")


@dataclass(frozen=True)
class Condition:
    cond_id: str
    text: str
    status: ConditionStatus
    question: str | None
    basis: str | None
    is_income_asset: bool
    fact: str | None = None
    basis_text: str | None = None
    source_url: str | None = None
    checked_at: str | None = None


@dataclass(frozen=True)
class Candidate:
    service_id: str
    name: str
    agency: str | None
    phone: str | None
    reason_path: tuple[str, ...]
    conditions: tuple[Condition, ...]
    score: float


def normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text).casefold()


def in_domain(service: Service, domain: Domain) -> bool:
    tags = {tag.strip() for tag in normalize(service.themes or "").split(",")}
    name = normalize(service.name)
    return bool(tags & DOMAIN_TAGS[domain]) or any(term in name for term in DOMAIN_NAMES[domain])


def _query_terms(query: str) -> tuple[str, ...]:
    terms = []
    for word in WORDS.findall(normalize(query)):
        root = PARTICLE.sub("", word) if len(word) >= 3 else word
        if len(root) >= 2:
            terms.append(root)
    return tuple(dict.fromkeys(terms))


def _candidate(service: Service, path: tuple[str, ...], score: float) -> Candidate:
    return Candidate(service.service_id, service.name, service.agency, service.phone, path, (), score)


def _keyword(query: str, services: list[Service]) -> list[Candidate]:
    terms = _query_terms(query)
    candidates = []
    for service in services:
        name = normalize(service.name)
        description = normalize(" ".join(filter(None, (service.themes, service.summary))))
        name_hits = [term for term in terms if term in name]
        detail_hits = [term for term in terms if term not in name_hits and term in description]
        if name_hits or detail_hits:
            matches = ", ".join((*name_hits, *detail_hits))
            path = ("키워드 일치", matches, service.name)
            candidates.append(_candidate(service, path, float(3 * len(name_hits) + len(detail_hits))))
    return sorted(candidates, key=lambda item: (-item.score, item.service_id))[:LIMIT]


def search(query: str, domain: Domain, facts: dict, mode: Mode = "full") -> list[Candidate]:
    if domain not in DOMAIN_TAGS:
        raise ValueError(f"Unknown search domain: {domain!r}")
    if mode not in MODES:
        raise ValueError(f"Unknown search mode: {mode!r}")
    if not query.strip():
        return []

    catalog = load_services()
    services = [service for service in catalog if in_domain(service, domain)]
    if mode == "keyword":
        return _keyword(query, services)
    from .embeddings import rank

    eligible_ids = {service.service_id for service in services}
    ranked = rank(query, catalog, eligible_ids)
    if mode == "semantic":
        return [_candidate(service, ("의미 유사도", service.name), score) for service, score in ranked[:LIMIT]]

    from .graph import matching_paths

    paths = matching_paths(normalize(query), eligible_ids)
    # Graph-backed candidates come first. Preserve cosine order within each group.
    ranked.sort(key=lambda item: item[0].service_id not in paths)
    results = [
        _candidate(service, (*paths.get(service.service_id, ("의미 유사도",)), service.name), score)
        for service, score in ranked[:LIMIT]
    ]
    if mode == "full":
        from .conditions import check

        conditions = check([candidate.service_id for candidate in results], facts)
        return [replace(candidate, conditions=conditions.get(candidate.service_id, ())) for candidate in results]
    return results
