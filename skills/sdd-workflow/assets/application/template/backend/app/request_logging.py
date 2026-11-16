import logging
import re
import time
from uuid import uuid4

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse

from .common import Result, StatusCode

logger = logging.getLogger("app.requests")


class RequestLogMiddleware:
    """Retain stacks even for streaming or after-response background failures."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        incoming = Headers(scope=scope).get("X-Request-ID", "")
        request_id = incoming if re.fullmatch(r"[A-Za-z0-9._-]{1,64}", incoming) else uuid4().hex
        scope.setdefault("state", {})["request_id"] = request_id
        started = time.perf_counter()
        status, response_started, outcome = 500, False, "completed"

        async def correlated_send(message):
            nonlocal status, response_started
            if message["type"] == "http.response.start":
                status, response_started = message["status"], True
                MutableHeaders(scope=message)["X-Request-ID"] = request_id
            await send(message)

        try:
            await self.app(scope, receive, correlated_send)
        except Exception:
            outcome = "failed"
            logger.exception("Unhandled internal failure request_id=%s method=%s path=%s",
                             request_id, scope["method"], scope["path"])
            if response_started:
                # HTTP headers cannot be replaced after streaming/background work starts.
                raise
            body = Result(code=StatusCode.SERVER_ERROR, message="Internal service error", requestId=request_id)
            await JSONResponse(status_code=500, content=body.model_dump())(scope, receive, correlated_send)
        finally:
            logger.info("Request %s request_id=%s method=%s path=%s status=%s duration_ms=%.1f",
                        outcome, request_id, scope["method"], scope["path"], status,
                        (time.perf_counter() - started) * 1000)
