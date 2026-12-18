"""검수 원본과 실제 SQLite에서 조립되는 채팅 카드."""

from contextlib import closing

from app.chat_cards import assemble_cards
from app.crisis import Detection
from app.db import connect
from app.schemas.chat import ConvState

HOUSING = "WLF00003201"
LEGAL_AID = "WLF00001072"


def test_assemble_cards_keeps_document_below_safety_and_uses_db():
    state = ConvState(concern_raised=True, doc_service_id=HOUSING)
    detection = Detection(level="concern", types=("control",), no_call=True)
    with closing(connect()) as con:
        codes = con.execute(
            "SELECT sigungu_code, dong_code, address FROM community_centers WHERE sigungu_code='11560' LIMIT 1"
        ).fetchone()
        cards = assemble_cards(
            con, detection, state, gu_code=codes["sigungu_code"], dong_code=codes["dong_code"],
            support_ids=(LEGAL_AID, HOUSING, "unknown"),
        )
        support = con.execute("SELECT name, agency, phone FROM services WHERE service_id=?", (LEGAL_AID,)).fetchone()

    assert [card.id for card in cards] == ["safety", f"document:{HOUSING}", f"support:{LEGAL_AID}", "support:WLF00003180"]
    safety, document, legal_aid, _ = cards
    assert [(channel.kind, channel.phone) for channel in safety.channels] == [("chat", None), ("sms", "112"), ("call", "1366")]
    assert document.center.address == codes["address"]
    assert document.apply_url == "https://www.bokjiro.go.kr/"
    assert any("임대차" in item.name for item in document.bring_docs)
    assert any(item.issue_url for item in document.write_docs)
    assert (legal_aid.service_name, legal_aid.agency, legal_aid.phone) == tuple(support)


def test_urgent_cards_only_keep_previous_safety_and_document():
    state = ConvState(concern_raised=True, doc_service_id=HOUSING)
    with closing(connect()) as con:
        cards = assemble_cards(
            con, Detection(level="urgent"), state, gu_code="11000", dong_code=None, support_ids=(LEGAL_AID,),
        )
    assert [card.id for card in cards] == ["emergency", "safety", f"document:{HOUSING}"]
    assert cards[0].police_station is None


def test_a_dong_in_another_district_is_not_used_for_document():
    with closing(connect()) as con:
        dong, = con.execute("SELECT dong_code FROM community_centers WHERE sigungu_code <> '11560' LIMIT 1").fetchone()
        cards = assemble_cards(
            con, Detection(), ConvState(doc_service_id=HOUSING), gu_code="11560", dong_code=dong,
        )
    assert cards[0].center is None
