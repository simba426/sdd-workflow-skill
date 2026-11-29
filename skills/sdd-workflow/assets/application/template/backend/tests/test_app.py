import logging

from fastapi import BackgroundTasks
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException

from app.common import AppError, ErrorCode, Page
from app.config import Settings
from app.main import create_app

PROBLEM = "application/problem+json"


def test_health_and_settings(monkeypatch):
    monkeypatch.setenv("APP_NAME", "test-service")
    assert Settings().app_name == "test-service"
    response = TestClient(create_app()).get("/api/health", headers={"X-Request-ID": "test-request"})
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["X-Request-ID"] == "test-request"


def test_internal_failure_has_stack_and_safe_problem(caplog):
    app = create_app()

    @app.get("/broken")
    async def broken():
        raise RuntimeError("private diagnostic")

    with caplog.at_level(logging.INFO):
        response = TestClient(app).get("/broken", headers={"X-Request-ID": "failure-1", "Origin": "http://localhost:5173"})
    assert response.status_code == 500
    assert response.headers["content-type"] == PROBLEM
    assert response.json() == {"type": "about:blank", "title": "Internal server error", "status": 500,
                               "instance": "/broken", "code": "internal_error", "requestId": "failure-1"}
    assert response.headers["X-Request-ID"] == "failure-1"
    assert "private diagnostic" not in response.text
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    stacks = [record for record in caplog.records if record.exc_info]
    assert len(stacks) == 1
    assert isinstance(stacks[0].exc_info[1], RuntimeError)
    assert "failure-1" in stacks[0].getMessage()
    assert "status=500" in caplog.text


def test_expected_and_translated_errors(caplog):
    app = create_app()

    @app.get("/missing")
    async def missing():
        raise AppError(ErrorCode.NOT_FOUND, "Project 7 does not exist")

    @app.get("/dependency")
    async def dependency():
        try:
            raise OSError("private upstream failure")
        except OSError as exc:
            raise AppError(ErrorCode.UPSTREAM_ERROR, cause=exc) from exc

    @app.get("/validate")
    async def validate(count: int):
        return count

    @app.get("/authorize")
    async def authorize():
        raise HTTPException(401, headers={"WWW-Authenticate": "Bearer"})

    client = TestClient(app)
    with caplog.at_level(logging.INFO):
        rejected = client.get("/missing", headers={"X-Request-ID": "req-404"})
        invalid = client.get("/validate?count=secret-input")
        unauthorized = client.get("/authorize")
    assert rejected.status_code == 404
    assert rejected.headers["content-type"] == PROBLEM
    assert rejected.json() == {"type": "about:blank", "title": "Resource not found", "status": 404,
                               "detail": "Project 7 does not exist", "instance": "/missing",
                               "code": "not_found", "requestId": "req-404"}
    assert (invalid.status_code, invalid.json()["code"]) == (422, "validation_failed")
    assert invalid.json()["errors"][0]["loc"] == ["query", "count"]
    assert "secret-input" not in invalid.text
    assert (unauthorized.status_code, unauthorized.json()["code"]) == (401, "unauthorized")
    assert unauthorized.headers["WWW-Authenticate"] == "Bearer"
    assert not any(record.exc_info for record in caplog.records)
    caplog.clear()
    with caplog.at_level(logging.INFO):
        response = client.get("/dependency")
    assert response.status_code == 502
    assert response.json()["code"] == "upstream_error"
    assert "private upstream failure" not in response.text
    assert any(record.exc_info and isinstance(record.exc_info[1], OSError) for record in caplog.records)


def test_request_ids_and_pagination():
    client = TestClient(create_app())
    first = client.get("/api/health", headers={"X-Request-ID": "invalid id"}).headers["X-Request-ID"]
    second = client.get("/api/health").headers["X-Request-ID"]
    assert len(first) == 32 and first != second
    page = Page[str].of(["last"], page=3, page_size=5, total=11)
    assert page.model_dump() == {"items": ["last"], "total": 11, "page": 3, "pageSize": 5, "totalPages": 3}


def test_background_failure_preserves_stack_and_request_id(caplog):
    app = create_app()

    def task():
        raise RuntimeError("background crash")

    @app.get("/background")
    async def background(tasks: BackgroundTasks):
        tasks.add_task(task)
        return {"queued": True}

    with caplog.at_level(logging.INFO):
        response = TestClient(app, raise_server_exceptions=False).get("/background", headers={"X-Request-ID": "job-1"})
    assert response.status_code == 200  # The HTTP response was already sent.
    assert any(record.exc_info and "job-1" in record.getMessage() for record in caplog.records)
    assert "Request failed" in caplog.text
