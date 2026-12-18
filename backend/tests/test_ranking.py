import sqlite3
from pathlib import Path

import pytest
import yaml

from app.agents.ranking import SAFETY_SUPPORTS, SUPPORTS, plan_cards
from app.crisis import detect
from app.crisis.detect import RULES

CLEAN_DB = Path(__file__).resolve().parents[2] / "data" / "clean" / "malcong.sqlite"

LEGAL = "support:WLF00001072"
EMERGENCY_LIVING = "support:WLF00003180"
LIVING_BENEFIT = "support:WLF00001132"
HOUSING_BENEFIT = "support:WLF00003201"
EMERGENCY_HOUSING = "support:WLF00000917"
EMERGENCY_MEDICAL = "support:WLF00003179"
RECOVERY = "support:WLF00001105"
SEXUAL_SUPPORT = "support:WLF00001166"


@pytest.mark.parametrize(
    "kind, cards",
    [
        ("control", ["safety", LEGAL, EMERGENCY_LIVING]),
        ("isolation", ["safety", LEGAL]),
        ("anger", ["safety"]),
        ("physical", ["safety", RECOVERY, LEGAL]),
        ("sexual", ["safety", SEXUAL_SUPPORT]),
        ("stalking", ["safety", LEGAL]),
        ("money", [EMERGENCY_LIVING, LIVING_BENEFIT]),
        ("housing", [HOUSING_BENEFIT, EMERGENCY_HOUSING]),
        ("medical", [EMERGENCY_MEDICAL]),
    ],
)
def test_single_type_follows_criteria_table(kind, cards):
    assert list(plan_cards([kind]).card_ids) == cards


def test_no_type_gives_no_cards():
    assert plan_cards([]).card_ids == ()


def test_overlapping_types_share_one_card_per_service():
    plan = plan_cards(["money", "control"])
    assert list(plan.card_ids) == ["safety", LEGAL, EMERGENCY_LIVING, LIVING_BENEFIT]


def test_two_safety_types_keep_one_safety_card():
    plan = plan_cards(["stalking", "physical"])
    assert list(plan.card_ids) == ["safety", RECOVERY, LEGAL]


def test_order_does_not_depend_on_input_order():
    assert plan_cards(["medical", "anger", "housing"]) == plan_cards(["housing", "medical", "anger"])


def test_values_outside_the_nine_types_are_dropped():
    assert list(plan_cards(["fear", "rough", "weapon", "housing"]).card_ids) == [HOUSING_BENEFIT, EMERGENCY_HOUSING]


JIEUN_DOC = "WLF00003201"
JIEUN_STEP3 = "근데 같이 사는 사람이 제 카드를 가지고 있고, 돈 쓰면 계속 따져요. 지금 옆방에 있어서 전화는 못 해요."


def test_document_card_sits_between_safety_and_support():
    plan = plan_cards(["control"], doc_service_id=JIEUN_DOC)
    assert list(plan.card_ids) == ["safety", f"document:{JIEUN_DOC}", LEGAL, EMERGENCY_LIVING]


def test_service_shown_as_document_is_not_repeated_as_support():
    plan = plan_cards(["housing"], doc_service_id=JIEUN_DOC)
    assert list(plan.card_ids) == [f"document:{JIEUN_DOC}", EMERGENCY_HOUSING]


def test_safety_card_stays_on_later_turns_without_its_supports():
    plan = plan_cards([], concern_raised=True, doc_service_id=JIEUN_DOC)
    assert list(plan.card_ids) == ["safety", f"document:{JIEUN_DOC}"]


def test_later_turn_with_life_type_keeps_safety_card_on_top():
    plan = plan_cards(["medical"], concern_raised=True)
    assert list(plan.card_ids) == ["safety", EMERGENCY_MEDICAL]


def test_urgent_turn_keeps_raised_safety_card_and_document():
    plan = plan_cards([], urgent=True, concern_raised=True, doc_service_id=JIEUN_DOC)
    assert list(plan.card_ids) == ["emergency", "safety", f"document:{JIEUN_DOC}"]


def test_urgent_turn_without_earlier_concern_has_no_safety_card():
    plan = plan_cards([], urgent=True, doc_service_id=JIEUN_DOC)
    assert list(plan.card_ids) == ["emergency", f"document:{JIEUN_DOC}"]


def test_urgent_turn_adds_no_support_or_new_safety_card():
    assert list(plan_cards(["control", "money"], urgent=True).card_ids) == ["emergency"]


def test_unclear_type_adds_one_question_after_clear_cards():
    plan = plan_cards(["housing"], unclear=["control"])
    assert list(plan.card_ids) == [HOUSING_BENEFIT, EMERGENCY_HOUSING]
    assert plan.ask_about == "control"


def test_only_unclear_type_asks_without_cards():
    plan = plan_cards([], unclear=["control"])
    assert plan.card_ids == ()
    assert plan.ask_about == "control"


def test_safety_type_is_asked_before_life_type():
    assert plan_cards([], unclear=["money", "stalking"]).ask_about == "stalking"


def test_unclear_types_of_same_group_follow_table_order():
    assert plan_cards([], unclear=["medical", "money"]).ask_about == "money"


def test_type_already_clear_is_not_asked_again():
    assert plan_cards(["control"], unclear=["control"]).ask_about is None


def test_unclear_value_outside_the_nine_types_is_not_asked():
    assert plan_cards([], unclear=["fear"]).ask_about is None


def test_urgent_turn_asks_nothing():
    assert plan_cards([], unclear=["control"], urgent=True).ask_about is None


def test_every_safety_type_in_crisis_rules_has_a_table_row():
    rule_types = yaml.safe_load(RULES.read_text(encoding="utf-8"))["concern"]
    assert set(rule_types) == set(SAFETY_SUPPORTS)


def test_every_table_service_exists_in_clean_db():
    table_ids = {s for services in SUPPORTS.values() for s in services}
    db = sqlite3.connect(f"file:{CLEAN_DB}?mode=ro", uri=True)
    try:
        found = {row[0] for row in db.execute("select service_id from services")}
    finally:
        db.close()
    assert table_ids <= found


def test_jieun_step3_puts_safety_card_above_kept_document():
    d = detect(JIEUN_STEP3)
    plan = plan_cards(d.types, urgent=d.level == "urgent", doc_service_id=JIEUN_DOC)
    assert plan.card_ids[:2] == ("safety", f"document:{JIEUN_DOC}")


@pytest.mark.parametrize(
    "kind, question",
    [
        ("control", "돈을 쓸 때 다른 사람의 허락을 받아야 하나요?"),
        ("isolation", "만나는 사람이나 연락, 외출을 못 하게 할 때가 있나요?"),
        ("anger", "그 사람 앞에서 겁이 나거나 눈치를 보게 될 때가 있나요?"),
        ("physical", "어쩌다 다치게 됐는지 편한 만큼만 말해 줄 수 있나요?"),
        ("sexual", "어떤 일이었는지 편한 만큼만 말해 줄 수 있나요?"),
        ("stalking", "원하지 않는데 찾아오거나 계속 연락이 오나요?"),
    ],
)
def test_unclear_safety_type_carries_its_prepared_question(kind, question):
    assert plan_cards([], unclear=[kind]).followup_question == question


def test_unclear_life_type_has_no_prepared_question():
    plan = plan_cards([], unclear=["money"])
    assert plan.ask_about == "money"
    assert plan.followup_question is None


def test_no_unclear_type_has_no_question():
    assert plan_cards(["control"]).followup_question is None
