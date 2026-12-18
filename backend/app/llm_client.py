import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from typing import Generic, Protocol, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from app.config import Settings, get_settings
from app.schemas.chat import MAX_LLM_CALLS, DemoFlags

log = logging.getLogger("malcong.llm")

T = TypeVar("T", bound=BaseModel)

REASON_BUDGET = "budget"
REASON_FORCED = "forced"
REASON_NO_KEY = "no_key"
REASON_TIMEOUT = "timeout"
REASON_PARSE = "parse"
REASON_NETWORK = "network"


@dataclass
class LLMResult(Generic[T]):
    ok: bool
    data: T | None = None
    reason: str | None = None


@dataclass
class LLMTurn:
    force_fail: bool = False
    max_calls: int = MAX_LLM_CALLS
    calls: int = 0
    tokens: int = 0
    failures: list[str] = field(default_factory=list)

    @classmethod
    def for_request(cls, demo: DemoFlags, settings: Settings | None = None) -> "LLMTurn":
        settings = settings or get_settings()
        return cls(force_fail=settings.demo_mode and demo.force_llm_fail)


@dataclass
class ProviderReply:
    text: str
    tokens: int | None = None


class ProviderError(Exception):
    def __init__(self, reason: str, retryable: bool):
        super().__init__(reason)
        self.reason = reason
        self.retryable = retryable


class Provider(Protocol):
    async def complete(self, messages: list[dict], schema: type[BaseModel]) -> ProviderReply: ...


class OpenAICompatibleProvider:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = httpx.AsyncClient(
            base_url=settings.llm_base_url,
            headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            timeout=settings.llm_timeout_s,
        )

    def _response_format(self, schema: type[BaseModel]) -> dict | None:
        mode = self.settings.llm_json_mode
        if mode == "json_schema":
            return {
                "type": "json_schema",
                "json_schema": {"name": schema.__name__, "schema": schema.model_json_schema()},
            }
        if mode == "json_object":
            return {"type": "json_object"}
        return None

    async def complete(self, messages: list[dict], schema: type[BaseModel]) -> ProviderReply:
        body: dict = {"model": self.settings.llm_model, "messages": messages, "temperature": 0}
        if fmt := self._response_format(schema):
            body["response_format"] = fmt
        try:
            res = await self._client.post("/chat/completions", json=body)
        except httpx.TimeoutException as e:
            raise TimeoutError from e
        except httpx.HTTPError as e:
            raise ProviderError(REASON_NETWORK, retryable=True) from None
        if res.status_code != 200:
            code = res.status_code
            raise ProviderError(f"http_{code}", retryable=code == 429 or code >= 500)
        payload = res.json()
        text = payload["choices"][0]["message"].get("content") or ""
        tokens = (payload.get("usage") or {}).get("total_tokens")
        return ProviderReply(text=text, tokens=tokens)


_provider: Provider | None = None


def get_provider() -> Provider:
    global _provider
    if _provider is None:
        _provider = OpenAICompatibleProvider(get_settings())
    return _provider


def _mask(text: str) -> str:
    try:
        from app.guard import mask  # type: ignore[attr-defined]
    except ImportError:
        return text
    return mask(text)


def _mask_messages(messages: list[dict]) -> list[dict]:
    return [{**m, "content": _mask(m["content"])} if m.get("role") == "user" else m for m in messages]


def _extract_json(text: str) -> str:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("no json object")
    return text[start : end + 1]


async def call(
    messages: list[dict],
    schema: type[T],
    *,
    turn: LLMTurn,
    provider: Provider | None = None,
    settings: Settings | None = None,
) -> LLMResult[T]:
    settings = settings or get_settings()
    started = time.perf_counter()

    def fail(reason: str) -> LLMResult[T]:
        turn.failures.append(reason)
        log.info("llm_fail reason=%s calls=%d ms=%d", reason, turn.calls, (time.perf_counter() - started) * 1000)
        return LLMResult(ok=False, reason=reason)

    if turn.force_fail:
        return fail(REASON_FORCED)
    if provider is None:
        if not settings.llm_api_key:
            return fail(REASON_NO_KEY)
        provider = get_provider()

    masked = _mask_messages(messages)
    last_reason = REASON_PARSE
    for attempt in range(2):
        if turn.calls >= turn.max_calls:
            return fail(REASON_BUDGET)
        turn.calls += 1
        try:
            reply = await asyncio.wait_for(provider.complete(masked, schema), timeout=settings.llm_timeout_s)
        except TimeoutError:
            return fail(REASON_TIMEOUT)
        except ProviderError as e:
            last_reason = e.reason
            if e.retryable and attempt == 0:
                continue
            return fail(e.reason)
        turn.tokens += reply.tokens or 0
        try:
            data = schema.model_validate_json(_extract_json(reply.text))
        except (ValidationError, ValueError, json.JSONDecodeError):
            last_reason = REASON_PARSE
            continue
        log.info("llm_ok calls=%d ms=%d", turn.calls, (time.perf_counter() - started) * 1000)
        return LLMResult(ok=True, data=data)
    return fail(last_reason)
