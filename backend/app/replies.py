from app.crisis import Detection

MAKE_PREP = "준비서로 정리해 주세요"
TALK_MORE = "조금 더 이야기할게요"

NOTICE_BY_TYPE: dict[str, str] = {
    "control": "돈을 마음대로 쓰지 못하는 일도 상담할 수 있어요.",
    "isolation": "만나는 사람이나 연락을 막는 일도 상담할 수 있어요.",
    "anger": "자주 겁이 나거나 눈치를 보게 된다면 상담해도 괜찮아요.",
    "physical": "다친 곳이 있다면 치료 지원도 확인할 수 있어요.",
    "sexual": "원하지 않는 일을 겪었다면 상담할 수 있어요.",
    "stalking": "원하지 않는데 계속 찾아오는 것도 상담받을 수 있는 일이에요.",
}

NO_CARD_QUESTION = "이야기해 줘서 고마워요. 어떤 점이 가장 힘든지 조금만 더 들려줄래요?"
QUICK_REPLIES_NO_CARD = ["생활비가 걱정돼요", "지낼 곳이 걱정돼요", "가족 때문에 힘들어요"]

QUICK_REPLIES_CONCERN = [MAKE_PREP, TALK_MORE]


def notice_for(detection: Detection) -> str | None:
    if detection.level != "concern":
        return None
    for t in detection.types:
        if t in NOTICE_BY_TYPE:
            return NOTICE_BY_TYPE[t]
    return None


def quick_replies_for(detection: Detection, *, concern_raised: bool, ai_failed: bool, has_cards: bool = True) -> list[str]:
    if detection.level == "urgent" or ai_failed:
        return []
    if detection.level == "concern" or concern_raised:
        return list(QUICK_REPLIES_CONCERN)
    return [] if has_cards else list(QUICK_REPLIES_NO_CARD)
