"""
Regression test: CORS previously allowed any origin together with
credentials (allow_origins=["*"], allow_credentials=True).
"""

from fastapi.testclient import TestClient

from main import app, CORS_ALLOW_ORIGINS

client = TestClient(app)
FRONTEND = "https://insureroute-frontend-758641920121.us-central1.run.app"


def _preflight(origin):
    return client.options(
        "/api/v1/shipments/create",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )


def test_wildcard_not_configured():
    assert "*" not in CORS_ALLOW_ORIGINS


def test_deployed_frontend_preflight_allowed():
    resp = _preflight(FRONTEND)
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == FRONTEND


def test_local_vite_dev_server_allowed():
    resp = _preflight("http://localhost:5173")
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_unlisted_origin_rejected():
    resp = _preflight("https://evil.example")
    assert resp.status_code == 400
    assert resp.headers.get("access-control-allow-origin") is None


def test_simple_request_from_unlisted_origin_is_not_readable():
    # Without Access-Control-Allow-Origin the browser blocks the response,
    # even though Starlette always adds Allow-Credentials when it is enabled.
    resp = client.get("/", headers={"Origin": "https://evil.example", "Cookie": "s=1"})
    assert resp.headers.get("access-control-allow-origin") is None


def test_simple_request_from_frontend_is_readable_with_credentials():
    resp = client.get("/", headers={"Origin": FRONTEND})
    assert resp.headers.get("access-control-allow-origin") == FRONTEND
    assert resp.headers.get("access-control-allow-credentials") == "true"
