"""긴급 판정에 대한 고정 연락 채널. 카드 표시와 별개로 발신은 이용자가 선택한다."""

from datetime import date

from app.schemas.base import Source
from app.schemas.cards import Channel, EmergencyCard

from .detect import Detection


def emergency_card(detection: Detection) -> EmergencyCard:
    police = [
        Channel(kind="sms", name="112 문자신고", phone="112"),
        Channel(kind="call", name="112 전화", phone="112"),
    ]
    support = [
        Channel(kind="chat", name="1366 공식 채팅", url="https://www.women1366.kr/?menuno=229"),
        Channel(kind="call", name="1366 전화", phone="1366"),
    ]
    if detection.category == "fire":
        channels = [
            Channel(kind="sms", name="119 화재 문자신고", phone="119"),
            Channel(kind="call", name="119 화재 전화신고", phone="119"),
        ]
    elif detection.category == "arson":
        channels = police
    elif detection.category == "self_harm":
        prevention = Channel(kind="call", name="자살예방상담전화", phone="109")
        channels = [support[0], prevention, support[1]] if detection.no_call else [prevention, *support]
    else:
        channels = [support[0], *police, support[1]] if detection.no_call else [*police, *support]
    return EmergencyCard(
        id="emergency",
        source=Source(name="말콩 고정 긴급 안내", checked_at=date(2026, 12, 19)),
        channels=channels,
    )
