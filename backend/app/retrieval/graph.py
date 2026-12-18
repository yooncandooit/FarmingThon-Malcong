"""Read verified expression-to-service paths from the curated SQLite graph."""

import re
from contextlib import closing

from app.db import connect

PATHS = """
SELECT expression.label, meaning.label, need.label, service.service_id
FROM kg_concept AS expression
JOIN kg_edge AS e ON e.src = expression.concept_id AND e.rel = 'means'
JOIN kg_concept AS meaning ON meaning.concept_id = e.dst AND meaning.kind = 'meaning'
JOIN kg_edge AS m ON m.src = meaning.concept_id AND m.rel = 'needs'
JOIN kg_concept AS need ON need.concept_id = m.dst AND need.kind = 'need'
JOIN kg_edge AS n ON n.src = need.concept_id AND n.rel = 'supported_by' AND n.dst = n.service_id
JOIN services AS service ON service.service_id = n.service_id
WHERE expression.kind = 'expression'
ORDER BY expression.label, meaning.label, need.label, service.service_id
"""


def _mentioned(query: str, expression: str) -> bool:
    if expression.endswith("된다"):
        pattern = re.escape(expression[:-2]) + r"[되돼됐된]"
    elif expression.endswith("다"):
        pattern = re.escape(expression[:-1])
    else:
        pattern = re.escape(expression)
    return re.search(r"(?<!\w)" + pattern, query) is not None


def matching_paths(query: str, eligible_ids: set[str]) -> dict[str, tuple[str, ...]]:
    if not eligible_ids:
        return {}
    result: dict[str, tuple[str, ...]] = {}
    with closing(connect()) as db:
        for expression, meaning, need, service_id in db.execute(PATHS):
            if service_id in eligible_ids and _mentioned(query, expression):
                result.setdefault(service_id, (expression, meaning, need))
    return result
