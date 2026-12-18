import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
run = pytest.importorskip("evals.run")


def test_support_without_case_file_is_clear_error(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "CASES", tmp_path)
    with pytest.raises(ValueError, match="support.jsonl"):
        run.run_support("keyword")


def test_support_keyword_counts_each_grader(monkeypatch, tmp_path):
    from app import retrieval

    (tmp_path / "support.jsonl").write_text(
        '{"id": "s1", "kind": "general", "text": "월세", "answers_a": ["A"], "answers_b": ["B"]}\n'
        '{"id": "s2", "kind": "concern", "text": "상담", "answers_a": ["X"], "answers_b": ["X"]}\n',
        encoding="utf-8",
    )
    found = {"livelihood": ["A", "C"], "legal": ["C", "D"]}

    def fake_search(query, domain, facts, mode):
        return [type("C", (), {"service_id": sid})() for sid in found[domain]]

    monkeypatch.setattr(run, "CASES", tmp_path)
    monkeypatch.setattr(retrieval, "search", fake_search)
    monkeypatch.setattr(run, "_retrieval_fingerprints", lambda mode: {})
    out = run.run_support("keyword")
    assert out["cases"][0]["shown"] == ["A", "C", "D"]
    assert (out["correct_a"], out["correct_b"]) == ("1/2", "0/2")
    assert out["by_kind"]["concern"]["correct_a"] == "0/1"
    assert out["failed_ids"] == ["s1", "s2"]


def test_digits_and_phone_raw_rule():
    assert run._digits("02-123-4567") == "021234567"
    assert run._digits("02-123-4567") in run._digits("대표 02) 123-4567 / 팩스 02-000-0000")


def test_code_version_has_commit():
    v = run._code_version()
    assert set(v) == {"commit", "dirty"}
