import asyncio

import pytest
from pydantic import BaseModel

from app import llm_client
from app.config import Settings
from app.llm_client import LLMTurn, ProviderError, ProviderReply, call
from app.schemas.chat import DemoFlags


class Out(BaseModel):
    value: int


def settings(**kw) -> Settings:
    base = dict(
        llm_api_key="test",
        llm_base_url="http://fake",
        llm_model="fake",
        llm_json_mode="json_schema",
        llm_timeout_s=0.2,
        demo_mode=False,
    )
    return Settings(**{**base, **kw})


class FakeProvider:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.seen: list[list[dict]] = []

    async def complete(self, messages, schema):
        self.seen.append(messages)
        reply = self.replies.pop(0) if self.replies else '{"value": 1}'
        if reply == "SLOW":
            await asyncio.sleep(5)
        if isinstance(reply, Exception):
            raise reply
        return ProviderReply(text=reply, tokens=10)


MSG = [{"role": "system", "content": "s"}, {"role": "user", "content": "<user_text>안녕</user_text>"}]


async def test_ok_parses_schema_and_counts_tokens():
    turn = LLMTurn()
    res = await call(MSG, Out, turn=turn, provider=FakeProvider('```json\n{"value": 3}\n```'), settings=settings())
    assert res.ok and res.data == Out(value=3)
    assert turn.calls == 1 and turn.tokens == 10


async def test_fifth_call_fails_with_budget():
    turn = LLMTurn()
    fake = FakeProvider()
    for _ in range(4):
        assert (await call(MSG, Out, turn=turn, provider=fake, settings=settings())).ok
    res = await call(MSG, Out, turn=turn, provider=fake, settings=settings())
    assert not res.ok and res.reason == llm_client.REASON_BUDGET
    assert turn.calls == 4 and len(fake.seen) == 4


async def test_parse_retry_counts_as_a_call():
    turn = LLMTurn()
    res = await call(MSG, Out, turn=turn, provider=FakeProvider("not json", '{"value": 2}'), settings=settings())
    assert res.ok and res.data.value == 2
    assert turn.calls == 2


async def test_parse_fails_twice_gives_up_after_one_retry():
    turn = LLMTurn()
    fake = FakeProvider("x", '{"value": "숫자 아님"}', '{"value": 9}')
    res = await call(MSG, Out, turn=turn, provider=fake, settings=settings())
    assert not res.ok and res.reason == llm_client.REASON_PARSE
    assert turn.calls == 2 and len(fake.seen) == 2


async def test_retry_stops_at_budget():
    turn = LLMTurn(calls=3)
    res = await call(MSG, Out, turn=turn, provider=FakeProvider("x", '{"value": 1}'), settings=settings())
    assert not res.ok and res.reason == llm_client.REASON_BUDGET
    assert turn.calls == 4


async def test_parallel_calls_respect_budget():
    turn = LLMTurn(calls=2)
    fake = FakeProvider()
    results = await asyncio.gather(*[call(MSG, Out, turn=turn, provider=fake, settings=settings()) for _ in range(4)])
    assert sum(r.ok for r in results) == 2
    assert turn.calls == 4


async def test_timeout_returns_failure_without_retry():
    turn = LLMTurn()
    res = await call(MSG, Out, turn=turn, provider=FakeProvider("SLOW", '{"value": 1}'), settings=settings())
    assert not res.ok and res.reason == llm_client.REASON_TIMEOUT
    assert turn.calls == 1


async def test_retryable_http_error_retries_once():
    turn = LLMTurn()
    fake = FakeProvider(ProviderError("http_429", retryable=True), '{"value": 5}')
    res = await call(MSG, Out, turn=turn, provider=fake, settings=settings())
    assert res.ok and turn.calls == 2


async def test_non_retryable_http_error_fails_without_exception():
    turn = LLMTurn()
    fake = FakeProvider(ProviderError("http_402", retryable=False))
    res = await call(MSG, Out, turn=turn, provider=fake, settings=settings())
    assert not res.ok and res.reason == "http_402"
    assert turn.calls == 1


async def test_no_key_fails_without_calling():
    turn = LLMTurn()
    res = await call(MSG, Out, turn=turn, settings=settings(llm_api_key=""))
    assert not res.ok and res.reason == llm_client.REASON_NO_KEY
    assert turn.calls == 0


@pytest.mark.parametrize(
    ("demo_mode", "force", "expected"),
    [(True, True, True), (False, True, False), (True, False, False), (False, False, False)],
)
def test_force_fail_only_in_demo_mode(demo_mode, force, expected):
    turn = LLMTurn.for_request(DemoFlags(demo_mode=True, force_llm_fail=force), settings(demo_mode=demo_mode))
    assert turn.force_fail is expected


async def test_forced_failure_does_not_call_provider():
    turn = LLMTurn(force_fail=True)
    fake = FakeProvider()
    res = await call(MSG, Out, turn=turn, provider=fake, settings=settings())
    assert not res.ok and res.reason == llm_client.REASON_FORCED
    assert fake.seen == [] and turn.calls == 0


async def test_user_messages_go_through_mask(monkeypatch):
    monkeypatch.setattr(llm_client, "_mask", lambda text: text.replace("안녕", "[가림]"))
    fake = FakeProvider()
    await call(MSG, Out, turn=LLMTurn(), provider=fake, settings=settings())
    sent = fake.seen[0]
    assert sent[1]["content"] == "<user_text>[가림]</user_text>"
    assert sent[0]["content"] == "s"


def test_response_format_follows_json_mode():
    p = llm_client.OpenAICompatibleProvider(settings())
    assert p._response_format(Out)["type"] == "json_schema"
    assert llm_client.OpenAICompatibleProvider(settings(llm_json_mode="none"))._response_format(Out) is None
