import logging
from collections.abc import AsyncIterator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from app.chat_pipeline import ChatMetrics, chat_events
from app.schemas.chat import ChatRequest
from app.schemas.sse import ErrorEvent, to_sse

router = APIRouter(prefix="/api")
log = logging.getLogger("malcong.chat")
ERROR_MESSAGE = "잠시 후 다시 시도해 주세요. 위험하면 `지금 위험해요`를 눌러 주세요."


async def safe_stream(req: ChatRequest, metrics: ChatMetrics) -> AsyncIterator[str]:
    try:
        async for event in chat_events(req, metrics):
            yield to_sse(event)
    except Exception:
        metrics.error_code = "internal"
        yield to_sse(ErrorEvent(code="internal", message=ERROR_MESSAGE))
    finally:
        meta = metrics.meta()
        log.info(
            "request_id=%s stage_ms=%s llm_calls=%d error_code=%s",
            metrics.request_id, {**metrics.stages, "total": meta.ms}, meta.llm_calls, metrics.error_code,
        )


@router.post("/chat")
async def chat(req: ChatRequest, request: Request) -> StreamingResponse:
    return StreamingResponse(
        safe_stream(req, ChatMetrics(request.state.request_id)),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )
