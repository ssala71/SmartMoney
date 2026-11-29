from dataclasses import dataclass
from time import perf_counter

import httpx

from .models import Service, ServiceStatus


@dataclass
class CheckResult:
    status: ServiceStatus
    response_time_ms: float | None
    http_status_code: int | None
    error_message: str | None = None


def classify_response(status_code: int, response_time_ms: float, slow_response_ms: int) -> ServiceStatus:
    if status_code >= 500:
        return ServiceStatus.DOWN
    if status_code >= 400 or response_time_ms > slow_response_ms:
        return ServiceStatus.DEGRADED
    return ServiceStatus.HEALTHY


async def perform_http_check(service: Service) -> CheckResult:
    started = perf_counter()
    try:
        async with httpx.AsyncClient(timeout=service.timeout_seconds) as client:
            response = await client.get(service.url)
        elapsed_ms = (perf_counter() - started) * 1000
        return CheckResult(
            status=classify_response(response.status_code, elapsed_ms, service.slow_response_ms),
            response_time_ms=elapsed_ms,
            http_status_code=response.status_code,
        )
    except httpx.TimeoutException:
        return CheckResult(ServiceStatus.DOWN, None, None, "Request timed out")
    except httpx.RequestError as exc:
        return CheckResult(ServiceStatus.DOWN, None, None, str(exc))
