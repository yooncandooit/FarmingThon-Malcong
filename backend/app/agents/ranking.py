from collections.abc import Iterable
from dataclasses import dataclass

LEGAL_AID = "WLF00001072"
EMERGENCY_LIVING = "WLF00003180"
LIVING_BENEFIT = "WLF00001132"
HOUSING_BENEFIT = "WLF00003201"
EMERGENCY_HOUSING = "WLF00000917"
EMERGENCY_MEDICAL = "WLF00003179"
RECOVERY_MEDICAL = "WLF00001105"
SEXUAL_VIOLENCE_SUPPORT = "WLF00001166"

SAFETY_SUPPORTS: dict[str, tuple[str, ...]] = {
    "control": (LEGAL_AID, EMERGENCY_LIVING),
    "isolation": (LEGAL_AID,),
    "anger": (),
    "physical": (RECOVERY_MEDICAL, LEGAL_AID),
    "sexual": (SEXUAL_VIOLENCE_SUPPORT,),
    "stalking": (LEGAL_AID,),
}
LIFE_SUPPORTS: dict[str, tuple[str, ...]] = {
    "money": (EMERGENCY_LIVING, LIVING_BENEFIT),
    "housing": (HOUSING_BENEFIT, EMERGENCY_HOUSING),
    "medical": (EMERGENCY_MEDICAL,),
}
SUPPORTS = SAFETY_SUPPORTS | LIFE_SUPPORTS

FOLLOWUP_QUESTIONS: dict[str, str] = {
    "control": "돈을 쓸 때 다른 사람의 허락을 받아야 하나요?",
    "isolation": "만나는 사람이나 연락, 외출을 못 하게 할 때가 있나요?",
    "anger": "그 사람 앞에서 겁이 나거나 눈치를 보게 될 때가 있나요?",
    "physical": "어쩌다 다치게 됐는지 편한 만큼만 말해 줄 수 있나요?",
    "sexual": "어떤 일이었는지 편한 만큼만 말해 줄 수 있나요?",
    "stalking": "원하지 않는데 찾아오거나 계속 연락이 오나요?",
}


@dataclass(frozen=True)
class CardPlan:
    card_ids: tuple[str, ...] = ()
    ask_about: str | None = None

    @property
    def followup_question(self) -> str | None:
        return FOLLOWUP_QUESTIONS.get(self.ask_about)


def plan_cards(
    clear: Iterable[str],
    unclear: Iterable[str] = (),
    *,
    urgent: bool = False,
    concern_raised: bool = False,
    doc_service_id: str | None = None,
) -> CardPlan:
    clear = set() if urgent else set(clear)
    ids = ["emergency"] if urgent else []
    if concern_raised or clear & SAFETY_SUPPORTS.keys():
        ids.append("safety")
    if doc_service_id:
        ids.append(f"document:{doc_service_id}")
    supports = dict.fromkeys(s for kind in SUPPORTS if kind in clear for s in SUPPORTS[kind])
    ids += [f"support:{s}" for s in supports if s != doc_service_id]
    asking = set() if urgent else set(unclear) - clear
    return CardPlan(tuple(ids), next((kind for kind in SUPPORTS if kind in asking), None))
