import logging
import sys

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from .common import BusinessError, Result, StatusCode
from .config import get_settings
from .request_logging import RequestLogMiddleware

logger = logging.getLogger("app.requests")


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level, stream=sys.stdout,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    app = FastAPI(title=settings.app_name)

    def error(request: Request, status: int, code: int, message: str) -> JSONResponse:
        body = Result(code=code, message=message, requestId=request.state.request_id)
        return JSONResponse(status_code=status, content=body.model_dump())

    @app.exception_handler(BusinessError)
    async def business_error(request: Request, exc: BusinessError):
        if exc.cause is not None:
            logger.error("Internal operation failed request_id=%s code=%s", request.state.request_id,
                         exc.code, exc_info=(type(exc.cause), exc.cause, exc.cause.__traceback__))
        elif exc.status >= 500:
            logger.error("Internal operation failed request_id=%s code=%s", request.state.request_id,
                         exc.code, exc_info=(type(exc), exc, exc.__traceback__))
        else:
            logger.info("Business rejection request_id=%s code=%s", request.state.request_id, exc.code)
        return error(request, exc.status, exc.code, "Internal service error" if exc.status >= 500 or exc.cause else exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        return error(request, 422, StatusCode.PARAM_INVALID, "Invalid request parameters")

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        code = {401: StatusCode.UNAUTHORIZED, 403: StatusCode.FORBIDDEN, 404: StatusCode.NOT_FOUND}.get(
            exc.status_code, StatusCode.SERVER_ERROR if exc.status_code >= 500 else StatusCode.PARAM_INVALID)
        if exc.status_code >= 500:
            logger.error("HTTP internal failure request_id=%s", request.state.request_id,
                         exc_info=(type(exc), exc, exc.__traceback__))
        response = error(request, exc.status_code, code, "Internal service error" if exc.status_code >= 500 else "Request rejected")
        if exc.headers:
            response.headers.update(exc.headers)
        return response

    app.add_middleware(RequestLogMiddleware)

    @app.get("/api/health")
    async def health(request: Request) -> Result[dict[str, str]]:
        return Result(data={"status": "ok"}, requestId=request.state.request_id)

    # CORS wraps failures as well as successful responses.
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                       allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
                       allow_headers=["Content-Type", "X-Request-ID"], expose_headers=["X-Request-ID"])
    return app


app = create_app()
