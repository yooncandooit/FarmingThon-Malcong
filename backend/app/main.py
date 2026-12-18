import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routers import chat, places, safety_net

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("malcong.http")

app = FastAPI(title="말콩 API", docs_url="/api/docs", openapi_url="/api/openapi.json")


@app.middleware("http")
async def no_store_and_access_log(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    request.state.request_id = request_id
    is_chat = request.url.path == "/api/chat"
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        if not is_chat:
            log.error("req=%s %s %s 500 error=internal", request_id, request.method, request.url.path)
        response = JSONResponse({"code": "internal", "message": "잠시 후 다시 시도해 주세요."}, status_code=500)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Request-Id"] = request_id
    ms = (time.perf_counter() - started) * 1000
    if not is_chat:
        log.info("req=%s %s %s %d ms=%d", request_id, request.method, request.url.path, response.status_code, ms)
    elif response.status_code >= 400:
        code = "bad_request" if response.status_code == 422 else "internal"
        log.info("request_id=%s stage_ms=%d llm_calls=0 error_code=%s", request_id, ms, code)
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        loc = list(err.get("loc", ()))
        if err["type"] == "extra_forbidden":
            loc = loc[:-1]
        errors.append({"loc": loc, "type": err["type"]})
    return JSONResponse({"code": "bad_request", "errors": errors}, status_code=422)


@app.get("/api/health")
async def health():
    return {"ok": True}


app.include_router(chat.router)
app.include_router(places.router)
app.include_router(safety_net.router)
