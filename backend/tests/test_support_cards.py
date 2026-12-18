import pytest

from app.db import connect, db_path
from app.support_cards import support_card, support_cards

pytestmark = pytest.mark.skipif(not db_path().exists(), reason="정제 DB 없음")


def test_support_card_fills_summary_from_db():
    with connect() as con:
        row = con.execute("SELECT name, summary, agency, phone FROM services WHERE service_id='WLF00003180'").fetchone()
        card = support_card(con, "WLF00003180")
    assert card is not None
    assert (card.service_name, card.summary, card.agency, card.phone) == tuple(row)
    assert card.id == "support:WLF00003180"
    assert card.reason is None and card.next_action is None and card.conditions == []


def test_unknown_ids_and_duplicates_are_dropped():
    with connect() as con:
        cards = support_cards(con, ["WLF00003180", "WLF99999999", "WLF00003180", "WLF00003201"])
    assert [c.service_id for c in cards] == ["WLF00003180", "WLF00003201"]
