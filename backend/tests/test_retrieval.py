import sqlite3

import pytest

from app.retrieval import search


@pytest.fixture
def catalog(tmp_path, monkeypatch):
    db = tmp_path / "services.sqlite"
    with sqlite3.connect(db) as conn:
        conn.execute(
            "CREATE TABLE services (service_id TEXT PRIMARY KEY, name TEXT, "
            "agency TEXT, phone TEXT, summary TEXT, themes TEXT)"
        )
        conn.executemany(
            "INSERT INTO services VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("03", "월세 안내", None, None, None, "주거"),
                ("02", "기초 주거 안내", "기관 A", "02-0000-0000", "월세 지원", None),
                ("01", "월세 도움", None, " 1234 ", None, None),
                ("04", "알 수 없는 사업", None, None, "월세 지원", None),
                ("05", "무료법률지원", None, None, "월세 분쟁 상담", "법률"),
            ],
        )
    monkeypatch.setenv("MALCONG_DB", str(db))
    return db


def test_keyword_keeps_only_classifiable_services_and_preserves_db_fields(catalog):
    results = search("월세가 부담돼요", "livelihood", {}, "keyword")
    assert [result.service_id for result in results] == ["01", "03", "02"]
    assert (results[0].name, results[0].agency, results[0].phone) == ("월세 도움", None, " 1234 ")
    assert all(result.reason_path and not result.conditions for result in results)
    assert [result.service_id for result in search("월세", "legal", {}, "keyword")] == ["05"]


def test_keyword_rejects_invalid_arguments_and_handles_no_matches(catalog):
    assert search(" ", "livelihood", {}, "keyword") == []
    assert search("무관한말", "livelihood", {}, "keyword") == []
    with pytest.raises(ValueError, match="domain"):
        search("월세", "other", {}, "keyword")
    with pytest.raises(ValueError, match="mode"):
        search("월세", "livelihood", {}, "other")
