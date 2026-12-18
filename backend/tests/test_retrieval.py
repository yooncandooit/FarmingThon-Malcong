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


@pytest.fixture
def graph_catalog(catalog, monkeypatch):
    from app.retrieval import embeddings

    with sqlite3.connect(catalog) as conn:
        conn.executescript("""
            CREATE TABLE kg_concept (concept_id TEXT, kind TEXT, label TEXT);
            CREATE TABLE kg_edge (src TEXT, dst TEXT, rel TEXT, service_id TEXT);
            INSERT INTO kg_concept VALUES
                ('e', 'expression', '월세가 부담된다'),
                ('m', 'meaning', '주거비 부담'),
                ('n', 'need', '주거비 지원');
            INSERT INTO kg_edge VALUES
                ('e', 'm', 'means', NULL),
                ('m', 'n', 'needs', NULL),
                ('n', '02', 'supported_by', '02'),
                ('n', '02', 'supported_by', '02'),
                ('n', '05', 'supported_by', '05'),
                ('n', 'missing', 'supported_by', 'missing'),
                ('n', 'e', 'means', NULL);
            CREATE TABLE support_condition (
                service_id TEXT, cond_id TEXT, text TEXT, question TEXT, basis TEXT, is_income_asset INTEGER
            );
            INSERT INTO support_condition VALUES
                ('02', 'a', '테스트 금액 조건', '금액이 얼마인가요?', 'team', 1),
                ('02', 'b', '테스트 상태 조건', '해당 상태인가요?', 'team', 0),
                ('02', 'c', '비교 규칙이 없는 조건', NULL, 'law_or_agency', 0);
        """)
    monkeypatch.setattr(
        embeddings, "rank",
        lambda query, services, ids: [(item, 1 / n) for n, item in enumerate(services, 1) if item.service_id in ids],
    )
    return catalog


def test_graph_path_boosts_curated_matches_only(graph_catalog):
    query = "이번 달 월세가 부담돼요"
    semantic = search(query, "livelihood", {}, "semantic")
    graph = search(query, "livelihood", {}, "semantic+kg")
    assert [candidate.service_id for candidate in semantic] == ["01", "02", "03"]
    assert [candidate.service_id for candidate in graph] == ["02", "01", "03"]
    assert graph[0].reason_path == ("월세가 부담된다", "주거비 부담", "주거비 지원", "기초 주거 안내")
    other = search("아무 표현도 안 맞아요", "livelihood", {}, "semantic+kg")
    assert [candidate.service_id for candidate in other] == ["01", "02", "03"]


def test_full_checks_explicit_facts_without_removing_candidates(graph_catalog, tmp_path, monkeypatch):
    import json

    rule_path = tmp_path / "rules.json"
    monkeypatch.setenv("MALCONG_CONDITION_RULES", str(rule_path))
    rule_path.write_text(json.dumps({"02": {
        "a": {"fact": "test_amount", "op": "lte", "value": 100, "unit": "test_unit"},
        "b": {"fact": "test_flag", "op": "eq", "value": True},
    }}))
    query = "이번 달 월세가 부담돼요"
    facts = {"test_amount": {"value": 0, "unit": "test_unit"}, "test_flag": False}
    results = search(query, "livelihood", facts, "full")
    assert [candidate.service_id for candidate in results] == ["02", "01", "03"]
    assert [condition.status for condition in results[0].conditions] == ["met", "not_met", "unknown"]
    assert results[0].conditions[0].question == "금액이 얼마인가요?"
    assert results[0].conditions[0].is_income_asset
    assert not search(query, "livelihood", facts, "semantic+kg")[0].conditions

    for fact in (None, "0", {"value": 0, "unit": "wrong"}, {"value": 0, "unit": "test_unit", "conflicted": True}):
        result = search(query, "livelihood", {"test_amount": fact, "test_flag": 0}, "full")
        assert [condition.status for condition in result[0].conditions] == ["unknown"] * 3


def test_published_condition_rules_match_the_condition_table(monkeypatch):
    import csv
    import hashlib

    from app.config import ROOT
    from app.retrieval.conditions import RULES, check, rules_path

    db = ROOT / "data/clean/malcong.sqlite"
    monkeypatch.setenv("MALCONG_DB", str(db))
    monkeypatch.delenv("MALCONG_CONDITION_RULES", raising=False)
    with (ROOT / "data/kg/support_conditions.csv").open(encoding="utf-8", newline="") as source:
        rows = {(row["service_id"], row["cond_id"]): row for row in csv.DictReader(source)}
    rules = RULES.validate_json(rules_path().read_bytes())
    for service_id, by_condition in rules.items():
        for cond_id, rule in by_condition.items():
            text = rows[service_id, cond_id]["text"]
            assert rule.condition_sha256 == hashlib.sha256(text.encode()).hexdigest()

    service_ids = sorted({service_id for service_id, _ in rows})
    conditions = check(service_ids, {})
    assert {(service_id, item.cond_id) for service_id, items in conditions.items() for item in items} == rows.keys()
    for service_id, items in conditions.items():
        for item in items:
            row = rows[service_id, item.cond_id]
            assert item.status == "unknown"
            assert (item.question, item.fact, item.basis, item.basis_text, item.source_url, item.checked_at) == (
                row["question"], row["fact"], row["basis"], row["basis_text"], row["source_url"], row["checked_at"],
            )

    def status(service_id, cond_id, facts):
        return next(item.status for item in check([service_id], facts)[service_id] if item.cond_id == cond_id)

    at_boundary = {"recognized_household_income_pct": {"value": 48, "unit": "percent"}}
    assert status("WLF00003201", "C01", at_boundary) == "met"
    assert status("WLF00001132", "C01", at_boundary) == "not_met"
    assert status("WLF00003180", "C02", at_boundary) == "unknown"
    assert status("WLF00003201", "C01", {"income": 0}) == "unknown"
    assert status("WLF00003201", "C01", {"recognized_household_income_pct": 48}) == "unknown"
    assert status("MANUAL-SEOUL-HOUSING-VOUCHER", "C02", {"rental_deposit": {"value": -1, "unit": "KRW"}}) == "unknown"
    assert status("MANUAL-SEOUL-HOUSING-VOUCHER", "C05", {
        "max_vehicles_owned_by_household_member": {"value": 2, "unit": "vehicles"},
    }) == "not_met"
    assert status("WLF00003180", "C03", {"assets": 0}) == "unknown"


def test_changed_condition_text_disables_a_stale_rule(graph_catalog, tmp_path, monkeypatch):
    import hashlib
    import json

    from app.retrieval.conditions import check

    path = tmp_path / "rules.json"
    monkeypatch.setenv("MALCONG_CONDITION_RULES", str(path))
    path.write_text(json.dumps({"02": {"b": {
        "fact": "test_flag", "op": "eq", "value": True,
        "condition_sha256": hashlib.sha256("테스트 상태 조건".encode()).hexdigest(),
    }}}), encoding="utf-8")
    assert check(["02"], {"test_flag": True})["02"][1].status == "met"
    with sqlite3.connect(graph_catalog) as db:
        db.execute("UPDATE support_condition SET text = ? WHERE service_id = '02' AND cond_id = 'b'", ("바뀐 조건",))
    assert check(["02"], {"test_flag": True})["02"][1].status == "unknown"
