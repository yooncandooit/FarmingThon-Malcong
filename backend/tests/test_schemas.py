import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.schemas.agents import DomainOutput, Pick, SupervisorOutput
from app.schemas.cards import FIRST_SENTENCE_FALLBACK, DocumentCard, SafetyCard, SupportCard
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.crisis import Crisis
from app.schemas.sse import CardsEvent, DoneEvent, response_to_events, to_sse

EXAMPLES = Path(__file__).resolve().parents[1] / "app" / "schemas" / "examples"


def load(name: str) -> ChatResponse:
    return ChatResponse.model_validate_json((EXAMPLES / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", ["jieun_step2.json", "jieun_step3.json"])
def test_examples_validate_and_roundtrip(name):
    raw = json.loads((EXAMPLES / name).read_text(encoding="utf-8"))
    resp = ChatResponse.model_validate(raw)
    assert resp.model_dump(mode="json") == raw


def test_step2_document_card_only():
    resp = load("jieun_step2.json")
    assert resp.crisis.level == "none"
    assert [c.type for c in resp.cards] == ["document"]
    assert resp.state.doc_service_id == "WLF00003201"


def test_step3_safety_card_above_document_card():
    resp = load("jieun_step3.json")
    assert resp.crisis.level == "concern"
    assert resp.crisis.no_call is True
    assert [c.type for c in resp.cards] == ["safety", "document"]
    safety = resp.cards[0]
    assert isinstance(safety, SafetyCard)
    assert safety.channels[0].kind != "call"
    assert safety.first_sentence
    assert resp.state.concern_raised and resp.state.no_call


def test_crisis_response_has_no_internal_priority():
    assert "priority" not in Crisis.model_json_schema()["properties"]
    with pytest.raises(ValidationError):
        Crisis.model_validate({"level": "urgent", "priority": 9})


def test_api_json_is_camel_case_and_python_accepts_snake_case():
    req = ChatRequest(text="월세가 부담돼요", gu_code="11560")
    dumped = req.model_dump(mode="json")
    assert "guCode" in dumped and "gu_code" not in dumped
    assert dumped["state"]["docServiceId"] is None
    assert ChatRequest.model_validate({"text": "a", "guCode": "11560"}).gu_code == "11560"


def test_request_rejects_unknown_field_and_bad_gu_code():
    with pytest.raises(ValidationError):
        ChatRequest.model_validate({"text": "a", "guCode": "11560", "message": "a"})
    with pytest.raises(ValidationError):
        ChatRequest.model_validate({"text": "a", "guCode": "영등포구"})


def test_meta_llm_calls_upper_bound():
    raw = json.loads((EXAMPLES / "jieun_step2.json").read_text(encoding="utf-8"))
    raw["meta"]["llmCalls"] = 5
    with pytest.raises(ValidationError):
        ChatResponse.model_validate(raw)


def test_unknown_card_type_rejected():
    raw = json.loads((EXAMPLES / "jieun_step2.json").read_text(encoding="utf-8"))
    raw["cards"][0]["type"] = "place"
    with pytest.raises(ValidationError):
        ChatResponse.model_validate(raw)


def test_document_card_has_no_llm_text_fields():
    fields = set(DocumentCard.model_fields)
    assert not fields & {"reason", "next_action", "first_sentence"}


def test_support_card_summary_is_db_field():
    card = SupportCard(
        id="support:WLF00003180",
        source={"name": "공공데이터", "checkedAt": "2026-12-18"},
        service_id="WLF00003180",
        service_name="긴급복지 생계지원",
        summary="위기상황에 처한 사람을 지원합니다.",
        verify_at="주소지 동 주민센터",
    )
    assert card.model_dump(mode="json")["summary"] == "위기상황에 처한 사람을 지원합니다."
    assert "summary" not in Pick.model_fields


def test_agent_output_drops_name_phone_address():
    out = DomainOutput.model_validate(
        {
            "picks": [
                {
                    "service_id": "WLF00003180",
                    "reason": "생활비 이야기",
                    "next_action": "129에 묻기",
                    "service_name": "LLM이 만든 이름",
                    "phone": "010-0000-0000",
                }
            ],
            "address": "어딘가",
        }
    )
    dumped = out.model_dump()
    assert "address" not in dumped
    assert set(dumped["picks"][0]) == {"service_id", "reason", "next_action", "conditions"}


def test_supervisor_cannot_carry_reply_or_score():
    fields = set(SupervisorOutput.model_fields)
    assert not fields & {"reply", "risk_score", "priority", "level"}


def test_sse_events_from_response():
    resp = load("jieun_step3.json")
    events = response_to_events(resp)
    assert [e.type for e in events] == ["crisis", "cards", "done"]
    frame = to_sse(events[1])
    assert frame.startswith("event: cards\ndata: ")
    assert frame.endswith("\n\n")
    data = json.loads(frame.split("data: ", 1)[1])
    assert data["type"] == "cards" and data["cards"][0]["type"] == "safety"
    assert isinstance(events[1], CardsEvent) and isinstance(events[2], DoneEvent)


def test_fallback_sentence_is_fixed():
    assert FIRST_SENTENCE_FALLBACK == "상담받고 싶은 일이 있는데 지금은 전화하기 어려워요."


def test_committed_json_schema_is_up_to_date():
    import importlib.util

    script = Path(__file__).resolve().parents[1] / "scripts" / "export_schema.py"
    spec = importlib.util.spec_from_file_location("export_schema", script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    committed = json.loads(mod.SCHEMA_OUT.read_text(encoding="utf-8"))
    assert committed == mod.build_schema(), "python scripts/export_schema.py 로 다시 생성하세요"
