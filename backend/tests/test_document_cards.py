import json
import sqlite3
from pathlib import Path

import pytest

from app.db import connect, db_path
from app.document_cards import DocumentNotAvailable, document_card, nonphone_channels
from app.schemas.cards import DocumentCard

pytestmark = pytest.mark.skipif(not db_path().exists(), reason="정제 DB 없음")

EXAMPLE = Path(__file__).resolve().parents[1] / "app" / "schemas" / "examples" / "jieun_step2.json"
TARGETS = ["WLF00003201", "WLF00004661", "MANUAL-SEOUL-HOUSING-VOUCHER", "WLF00003180"]
YEOUI_DONG = "1156054000"


@pytest.fixture
def con():
    c = connect()
    yield c
    c.close()


@pytest.mark.parametrize("service_id", TARGETS)
def test_doc_guide_rows_have_source_and_date(con, service_id):
    rows = con.execute("SELECT kind, source_url, checked_at FROM doc_guide WHERE service_id=?", (service_id,)).fetchall()
    assert {r["kind"] for r in rows} >= {"bring", "route"}
    assert all(r["source_url"] and r["checked_at"] for r in rows)


def test_housing_benefit_card_matches_example_shape_and_db(con):
    card = document_card(con, "WLF00003201", YEOUI_DONG)
    example = next(c for c in json.loads(EXAMPLE.read_text(encoding="utf-8"))["cards"] if c["type"] == "document")
    dumped = card.model_dump(mode="json")
    assert dumped.keys() == example.keys()

    name = con.execute("SELECT name FROM services WHERE service_id='WLF00003201'").fetchone()[0]
    bring = [r[0] for r in con.execute(
        "SELECT item FROM doc_guide WHERE service_id='WLF00003201' AND kind='bring' ORDER BY seq")]
    center = con.execute("SELECT name, address FROM community_centers WHERE dong_code=?", (YEOUI_DONG,)).fetchone()
    assert card.service_name == name
    assert [d.name for d in card.bring_docs] == bring
    assert (card.center.name, card.center.address) == tuple(center)
    assert card.apply_url == "https://www.bokjiro.go.kr/"


@pytest.mark.parametrize("dong", [None, "11000"])
def test_center_is_null_when_unknown(con, dong):
    assert document_card(con, "WLF00003201", dong).center is None


def test_center_is_null_when_dong_has_no_center(con):
    with sqlite3.connect(":memory:") as db:
        con.backup(db)
        db.row_factory = sqlite3.Row
        db.execute("DELETE FROM community_centers WHERE dong_code = ?", (YEOUI_DONG,))
        assert document_card(db, "WLF00003201", YEOUI_DONG).center is None


@pytest.mark.parametrize("service_id", TARGETS)
def test_all_target_services_build(con, service_id):
    card = document_card(con, service_id, YEOUI_DONG)
    assert isinstance(card, DocumentCard) and card.bring_docs and card.apply_route


@pytest.mark.parametrize(("service_id", "reason"), [("WLF99999999", "unknown_service"), ("WLF00001132", "no_doc_rows")])
def test_missing_service_or_rows_raise(con, service_id, reason):
    with pytest.raises(DocumentNotAvailable) as e:
        document_card(con, service_id)
    assert e.value.reason == reason


def test_nonphone_channels_chat_first(con):
    channels, src = nonphone_channels(con)
    assert [(c.kind, c.phone, c.url) for c in channels] == [
        ("chat", None, "https://www.women1366.kr/?menuno=229"),
        ("sms", "112", None),
    ]
    assert src.checked_at.isoformat() == "2026-12-18"
