"""Read the public service records used by every retrieval mode."""

from contextlib import closing
from dataclasses import dataclass

from app.db import connect


@dataclass(frozen=True)
class Service:
    service_id: str
    name: str
    agency: str | None
    phone: str | None
    summary: str | None
    themes: str | None


def load_services() -> list[Service]:
    with closing(connect()) as db:
        rows = db.execute(
            "SELECT service_id, name, agency, phone, summary, themes "
            "FROM services ORDER BY service_id"
        )
        return [Service(*row) for row in rows]
