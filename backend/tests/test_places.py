import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import places as repo
from app.config import ROOT
from app.main import app

SCHEMA = """
CREATE TABLE admin_dongs (dong_code TEXT PRIMARY KEY, sigungu_code TEXT, gu_name TEXT, dong_name TEXT,
  households INTEGER, source TEXT, checked_at TEXT);
CREATE TABLE community_centers (dong_code TEXT PRIMARY KEY, name TEXT, address TEXT, phone TEXT, sigungu_code TEXT,
  lat REAL, lng REAL, matched_by TEXT, source TEXT, checked_at TEXT);
CREATE TABLE police_stations (id INTEGER PRIMARY KEY, sido_agency TEXT, station TEXT, name TEXT, kind TEXT,
  address TEXT, sigungu_code TEXT, lat REAL, lng REAL, source TEXT, checked_at TEXT);
"""
DONG_SRC = ("행안부 행정동", "2026-12-19")


@pytest.fixture(autouse=True)
def tiny_db(tmp_path, monkeypatch):
    db = tmp_path / "t.sqlite"
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO admin_dongs VALUES (?,?,?,?,?,?,?)", [
        ("1156054000", "11560", "영등포구", "여의동", 1, *DONG_SRC),
        ("1156051500", "11560", "영등포구", "영등포본동", 1, *DONG_SRC),
        ("1111051500", "11110", "종로구", "청운효자동", 1, *DONG_SRC),
        ("1156099000", "11560", "영등포구", "좌표없는동", 1, *DONG_SRC),
    ])
    con.executemany("INSERT INTO community_centers VALUES (?,?,?,?,?,?,?,?,?,?)", [
        ("1156054000", "여의동 주민센터", "서울특별시 영등포구 국제금융로 124", None, "11560", 37.5255, 126.9250,
         "search", "주소검색", "2026-12-19"),
        ("1156099000", "좌표없는동 주민센터", "서울특별시 영등포구 어딘가 1", None, "11560", None, None,
         "search", "주소검색", "2026-12-19"),
    ])
    police = [
        ("가먼지구대", 37.4900, 126.9000), ("여의도지구대", 37.5260, 126.9240), ("나중파출소", 37.5000, 126.8900),
        ("다리지구대", 37.5100, 126.9100), ("좌표없음파출소", None, None),
    ]
    con.executemany("INSERT INTO police_stations VALUES (?,?,?,?,?,?,?,?,?,?,?)", [
        (i, "서울청", "영등포서", n, "지구대", f"서울특별시 영등포구 {n} 1", "11560", lat, lng, "경찰청", "2026-12-18")
        for i, (n, lat, lng) in enumerate(police, 1)
    ])
    con.commit()
    con.close()
    monkeypatch.setenv("MALCONG_DB", str(db))
    repo.regions.cache_clear()
    yield
    repo.regions.cache_clear()


client = TestClient(app)


def test_regions_groups_dongs_by_gu():
    res = client.get("/api/regions")
    assert res.status_code == 200 and res.headers["cache-control"] == "no-store"
    body = res.json()
    assert [g["code"] for g in body["gus"]] == ["11110", "11560"]
    ydp = body["gus"][1]
    assert ydp["name"] == "영등포구"
    assert [d["code"] for d in ydp["dongs"]] == ["1156051500", "1156054000", "1156099000"]
    assert body["source"] == {"name": "행안부 행정동", "checkedAt": "2026-12-19"}


def test_places_center_and_nearest_police():
    body = client.get("/api/places", params={"gu": "11560", "dong": "1156054000"}).json()
    assert body["center"] == {"name": "여의동 주민센터", "address": "서울특별시 영등포구 국제금융로 124",
                              "lat": 37.5255, "lng": 126.925}
    assert [p["name"] for p in body["policeStations"]] == ["여의도지구대", "다리지구대", "나중파출소"]
    assert {s["name"] for s in body["sources"]} == {"주소검색", "경찰청"}


def test_places_without_dong_lists_police_by_name():
    body = client.get("/api/places", params={"gu": "11560"}).json()
    assert body["center"] is None
    assert [p["name"] for p in body["policeStations"]] == ["가먼지구대", "나중파출소", "다리지구대"]


def test_center_without_coords_is_null():
    body = client.get("/api/places", params={"gu": "11560", "dong": "1156099000"}).json()
    assert body["center"] is None and len(body["policeStations"]) == 3


def test_gu_without_police_returns_empty_list():
    body = client.get("/api/places", params={"gu": "11110", "dong": "1111051500"}).json()
    assert body == {"center": None, "policeStations": [], "sources": []}


def test_seoul_all_gu_returns_no_nearby_places():
    body = client.get("/api/places", params={"gu": "11000"}).json()
    assert body == {"center": None, "policeStations": [], "sources": []}


@pytest.mark.parametrize(("params", "status"), [
    ({"gu": "11560", "dong": "1111051500"}, 422),
    ({"gu": "26110"}, 422),
    ({"gu": "1156"}, 422),
    ({"gu": "11999"}, 404),
    ({"gu": "11000", "dong": "1156054000"}, 422),
    ({}, 422),
])
def test_places_rejects_bad_codes(params, status):
    res = client.get("/api/places", params=params)
    assert res.status_code == status
    assert "1111051500" not in res.text and "26110" not in res.text



@pytest.mark.parametrize(("dong", "name", "address", "manual_source"), [
    ("1156054000", "여의동 주민센터", "서울특별시 영등포구 국제금융로 124", None),
    ("1156055000", "당산1동 주민센터", "서울특별시 영등포구 양산로23길 11",
     "https://www.ydp.go.kr/www/sub.do?key=2997"),
])
def test_places_returns_demo_and_backfilled_centers(monkeypatch, dong, name, address, manual_source):
    path = ROOT / "data" / "clean" / "malcong.sqlite"
    monkeypatch.setenv("MALCONG_DB", str(path))
    res = client.get("/api/places", params={"gu": "11560", "dong": dong})
    assert res.status_code == 200
    body = res.json()
    center = body["center"]
    assert (center["name"], center["address"]) == (name, address)
    assert 37 < center["lat"] < 38 and 126 < center["lng"] < 128
    if manual_source:
        assert any(s["name"] == manual_source and s["checkedAt"] for s in body["sources"])
