"""서버 카드 순서와 SQLite에서 채운 카드 본문을 결합한다."""

import sqlite3
from collections.abc import Iterable

from app.agents.ranking import plan_cards
from app.crisis import Detection
from app.crisis.emergency import emergency_card
from app.document_cards import DocumentNotAvailable, document_card, nonphone_channels
from app.places import find_center, nearest_police
from app.schemas.cards import Card, Channel, SafetyCard
from app.schemas.chat import ConvState
from app.schemas.places import SEOUL_ALL_GU
from app.support_cards import support_cards

MAX_SUPPORT_CARDS = 5


def assemble_cards(
    con: sqlite3.Connection,
    detection: Detection,
    state: ConvState,
    *,
    gu_code: str,
    dong_code: str | None,
    support_ids: Iterable[str] = (),
) -> list[Card]:
    urgent = detection.level == "urgent"
    plan = plan_cards(
        detection.types, urgent=urgent, concern_raised=state.concern_raised, doc_service_id=state.doc_service_id,
    )
    if gu_code == SEOUL_ALL_GU or (dong_code and not dong_code.startswith(gu_code)):
        dong_code = None

    cards: dict[str, Card] = {}
    if urgent:
        center = find_center(con, dong_code) if dong_code else None
        stations, _ = nearest_police(con, gu_code, center[0] if center else None)
        cards["emergency"] = emergency_card(detection).model_copy(
            update={"police_station": stations[0] if stations else None},
        )
    if "safety" in plan.card_ids:
        channels, channel_source = nonphone_channels(con)
        cards["safety"] = SafetyCard(
            id="safety", source=channel_source,
            channels=[*channels, Channel(kind="call", name="1366 전화", phone="1366", hours="24시간")],
        )

    fallback_id = None
    document = None
    if state.doc_service_id:
        try:
            document = document_card(con, state.doc_service_id, dong_code)
        except DocumentNotAvailable:
            fallback_id = state.doc_service_id
        else:
            cards[document.id] = document

    rule_ids = (card_id.removeprefix("support:") for card_id in plan.card_ids if card_id.startswith("support:"))
    ordered = [cards[card_id] for card_id in plan.card_ids if card_id in cards]
    if urgent:
        return ordered
    selected = [*rule_ids, *support_ids]
    if fallback_id:
        selected.insert(0, fallback_id)
    supports = support_cards(con, [sid for sid in selected if document is None or sid != document.service_id])
    return ordered + supports[:MAX_SUPPORT_CARDS]
