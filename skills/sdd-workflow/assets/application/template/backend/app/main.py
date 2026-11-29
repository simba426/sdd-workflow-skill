import logging
import sys

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException

from .common import AppError, ErrorCode, problem_response
from .config import get_settings
from .request_logging import RequestLogMiddleware

logger = logging.getLogger("app.requests")
HTTP_CODES = {400: ErrorCode.BAD_REQUEST, 401: ErrorCode.UNAUTHORIZED, 403: ErrorCode.FORBIDDEN,
              404: ErrorCode.NOT_FOUND, 409: ErrorCode.CONFLICT, 422: ErrorCode.VALIDATION_FAILED}


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level, stream=sys.stdout,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    app = FastAPI(title=settings.app_name)

    @app.exception_handler(AppError)
    async def app_error(request: Request, exc: AppError):
        request_id = request.state.request_id
        if exc.cause is not None or exc.status >= 500:
            cause = exc.cause if exc.cause is not None else exc
            logger.error("Internal operation failed request_id=%s code=%s", request_id, exc.code,
                         exc_info=(type(cause), cause, cause.__traceback__))
            # Internal details stay in server logs.
            return problem_response(exc.code, request_id=request_id, instance=request.url.path,
                                    status=max(500, exc.status))
        logger.info("Request rejected request_id=%s code=%s", request_id, exc.code)
        return problem_response(exc.code, request_id=request_id, instance=request.url.path,
                                detail=exc.detail, status=exc.status)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        request_id = request.state.request_id
        logger.info("Validation rejected request_id=%s code=%s", request_id, ErrorCode.VALIDATION_FAILED)
        # Omit submitted input values from the response.
        errors = [{"loc": list(item["loc"]), "msg": item["msg"], "type": item["type"]} for item in exc.errors()]
        return problem_response(ErrorCode.VALIDATION_FAILED, request_id=request_id,
                                instance=request.url.path, errors=errors)

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        request_id = request.state.request_id
        internal = exc.status_code >= 500
        code = ErrorCode.INTERNAL_ERROR if internal else HTTP_CODES.get(exc.status_code, ErrorCode.BAD_REQUEST)
        if internal:
            logger.error("HTTP internal failure request_id=%s code=%s", request_id, code,
                         exc_info=(type(exc), exc, exc.__traceback__))
        else:
            logger.info("HTTP rejection request_id=%s code=%s", request_id, code)
        detail = exc.detail if isinstance(exc.detail, str) and not internal else None
        return problem_response(code, request_id=request_id, instance=request.url.path, detail=detail,
                                status=exc.status_code, headers=exc.headers)

    app.add_middleware(RequestLogMiddleware)

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    # CORS wraps failures as well as successful responses.
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                       allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
                       allow_headers=["Content-Type", "X-Request-ID"], expose_headers=["X-Request-ID"])
    return app


app = create_app()
