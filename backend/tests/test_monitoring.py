import httpx
import pytest

from app import monitoring
from app.models import Service, ServiceStatus


class FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code


class FakeClient:
    def __init__(self, response=None, error=None, **_kwargs):
        self.response = response
        self.error = error

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_args):
        return None

    async def get(self, _url):
        if self.error:
            raise self.error
        return self.response


def service():
    return Service(name="Example", url="https://example.com", timeout_seconds=2, slow_response_ms=1000)


@pytest.mark.anyio
async def test_successful_response(monkeypatch):
    monkeypatch.setattr(monitoring.httpx, "AsyncClient", lambda **kwargs: FakeClient(FakeResponse(200)))
    monkeypatch.setattr(monitoring, "perf_counter", iter([0.0, 0.1]).__next__)
    result = await monitoring.perform_http_check(service())
    assert result.status == ServiceStatus.HEALTHY
    assert result.http_status_code == 200


@pytest.mark.anyio
async def test_slow_response_is_degraded(monkeypatch):
    monkeypatch.setattr(monitoring.httpx, "AsyncClient", lambda **kwargs: FakeClient(FakeResponse(200)))
    monkeypatch.setattr(monitoring, "perf_counter", iter([0.0, 1.2]).__next__)
    result = await monitoring.perform_http_check(service())
    assert result.status == ServiceStatus.DEGRADED


@pytest.mark.anyio
async def test_timeout_is_down(monkeypatch):
    monkeypatch.setattr(monitoring.httpx, "AsyncClient", lambda **kwargs: FakeClient(error=httpx.TimeoutException("timeout")))
    result = await monitoring.perform_http_check(service())
    assert result.status == ServiceStatus.DOWN
    assert result.error_message == "Request timed out"


@pytest.mark.anyio
async def test_connection_error_is_down(monkeypatch):
    monkeypatch.setattr(monitoring.httpx, "AsyncClient", lambda **kwargs: FakeClient(error=httpx.RequestError("failed")))
    result = await monitoring.perform_http_check(service())
    assert result.status == ServiceStatus.DOWN
    assert result.error_message == "failed"
