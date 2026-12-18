import os
import sqlite3
from datetime import date
from pathlib import Path

from app.config import ROOT
from app.schemas.base import Source


def db_path() -> Path:
    return Path(os.environ.get("MALCONG_DB") or ROOT / "data" / "clean" / "malcong.sqlite")


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(f"{db_path().resolve().as_uri()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def source(name: str, checked_at: str) -> Source:
    return Source(name=name, checked_at=date.fromisoformat(checked_at))
