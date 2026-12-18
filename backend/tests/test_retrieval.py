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


def test_semantic_index_order_and_mismatch(catalog, tmp_path, monkeypatch):
    import numpy as np

    from app.retrieval import embeddings

    class FixtureEncoder:
        fingerprint = "fixture"

        def encode(self, texts):
            vectors = np.zeros((len(texts), embeddings.DIMENSIONS), dtype=np.float32)
            for index, text in enumerate(texts):
                offset = 0 if text.startswith("query: ") or "월세" in text else 1
                vectors[index, offset] = 1
            return vectors

    path = tmp_path / "services.npy"
    monkeypatch.setenv("MALCONG_SERVICE_VECTORS", str(path))
    monkeypatch.setattr(embeddings, "_encoder", lambda _: FixtureEncoder())
    with pytest.raises(FileNotFoundError, match="index"):
        search("월세", "livelihood", {}, "semantic")
    embeddings.build_index()

    results = search("월세", "livelihood", {}, "semantic")
    assert [result.service_id for result in results] == ["01", "02", "03"]
    assert all(result.reason_path[0] == "의미 유사도" for result in results)
    with sqlite3.connect(catalog) as conn:
        conn.execute("UPDATE services SET name = '새로운 이름' WHERE service_id = '01'")
    with pytest.raises(ValueError, match="database or encoder"):
        search("월세", "livelihood", {}, "semantic")
