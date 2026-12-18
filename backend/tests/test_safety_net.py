import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import safety_net as repo
from app.db import db_path
from app.main import app

client = TestClient(app)
REAL_DB = db_path()

SCHEMA = """
CREATE TABLE counseling_centers (id TEXT PRIMARY KEY, name TEXT, kind TEXT, address TEXT, phone TEXT,
  phone_raw TEXT, sigungu_code TEXT, lat REAL, lng REAL, status TEXT, source TEXT, checked_at TEXT);
CREATE TABLE gu_office (sigungu_code TEXT PRIMARY KEY, gu_name TEXT, name TEXT, address TEXT, lat REAL, lng REAL,
  source TEXT, source_url TEXT, checked_at TEXT);
CREATE TABLE population (sigungu_code TEXT PRIMARY KEY, gu_name TEXT, population INTEGER, base_date TEXT,
  source TEXT, checked_at TEXT);
"""


@pytest.fixture
def tiny_db(tmp_path, monkeypatch):
    db = tmp_path / "t.sqlite"
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO counseling_centers VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", [
        ("dv-01", "가 상담소", "가정폭력", "서울특별시 영등포구 가 1", "02-1-1", "", "11560", 37.52, 126.90,
         "운영중", "가정폭력 목록", "2026-12-18"),
        ("sv-01", "나 상담소", "성폭력", "서울특별시 종로구 나 1", "02-2-2", "", "11110", 37.57, 126.98,
         "운영중", "성폭력 목록", "2026-12-18"),
    ])
    con.executemany("INSERT INTO gu_office VALUES (?,?,?,?,?,?,?,?,?)", [
        ("11110", "종로구", "종로구청", "서울특별시 종로구 종로1길 50", 37.5735, 126.9790, "구청 주소", "u", "2026-12-19"),
        ("11140", "중구", "중구청", "서울특별시 중구 창경궁로 17", 37.5640, 126.9975, "구청 주소", "u", "2026-12-19"),
        ("11560", "영등포구", "영등포구청", "서울특별시 영등포구 당산로 123", None, None, "구청 주소", "u", "2026-12-19"),
    ])
    con.executemany("INSERT INTO population VALUES (?,?,?,?,?,?)", [
        ("11110", "종로구", 140000, "2026-11-30", "행안부 인구", "2026-12-19"),
        ("11140", "중구", 120000, "2026-11-30", "행안부 인구", "2026-12-19"),
        ("11560", "영등포구", 370000, "2026-11-30", "행안부 인구", "2026-12-19"),
    ])
    con.commit()
    con.close()
    monkeypatch.setenv("MALCONG_DB", str(db))
    repo.safety_net.cache_clear()
    yield
    repo.safety_net.cache_clear()


def test_counts_nearest_and_per_100k(tiny_db):
    res = client.get("/api/safety-net")
    assert res.status_code == 200 and res.headers["cache-control"] == "no-store"
    body = res.json()
    by = {d["code"]: d for d in body["districts"]}
    assert [d["code"] for d in body["districts"]] == ["11110", "11140", "11560"]
    assert by["11110"]["counselingCenterCount"] == 1 and by["11110"]["nearest"] == {"id": "sv-01", "distanceKm": 0.4}
    assert by["11140"]["counselingCenterCount"] == 0 and by["11140"]["nearest"]["id"] == "sv-01"
    assert by["11140"]["centersPer100k"] == 0.0
    assert by["11110"]["centersPer100k"] == round(100_000 / 140_000, 2)
    assert by["11560"]["nearest"] is None and by["11560"]["office"] is None
    assert {c["id"] for c in body["centers"]} == {"dv-01", "sv-01"}
    assert {s["name"] for s in body["sources"]} == {"가정폭력 목록", "성폭력 목록", "행안부 인구", "구청 주소"}


def test_haversine_known_distance():
    assert repo.haversine_km(37.5663, 126.9779, 37.5759, 126.9769) == pytest.approx(1.07, abs=0.05)


@pytest.fixture
def real_db(monkeypatch):
    if not REAL_DB.exists():
        pytest.skip("정제 DB 없음")
    monkeypatch.setenv("MALCONG_DB", str(REAL_DB))
    repo.safety_net.cache_clear()
    yield client.get("/api/safety-net").json()
    repo.safety_net.cache_clear()


def test_real_all_25_gus_and_28_centers(real_db):
    assert len(real_db["districts"]) == 25
    assert sum(d["counselingCenterCount"] for d in real_db["districts"]) == 28 == len(real_db["centers"])
    assert all(d["population"] > 0 for d in real_db["districts"])


def test_real_gus_without_center_have_nearest(real_db):
    empty = [d for d in real_db["districts"] if d["counselingCenterCount"] == 0]
    assert empty and all(d["nearest"] and d["nearest"]["distanceKm"] > 0 for d in empty)


def test_real_no_shelter_anywhere(real_db):
    text = json.dumps(real_db, ensure_ascii=False)
    assert "쉼터" not in text and "보호시설" not in text
    con = sqlite3.connect(REAL_DB)
    shelters = {r[0] for r in con.execute(
        "SELECT name FROM welfare_facilities WHERE kind LIKE '%보호%' OR kind LIKE '%쉼터%'")}
    con.close()
    assert not any(n in text for n in shelters)


def test_no_request_content_in_logs(tiny_db, caplog):
    with caplog.at_level("INFO"):
        client.get("/api/safety-net?memo=내 주소는 여의도")
    assert "여의도" not in caplog.text
