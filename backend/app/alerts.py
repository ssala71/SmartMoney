import httpx

from .config import settings
from .models import Service, ServiceStatus
from .monitoring import CheckResult


def alert_payload(service: Service, result: CheckResult) -> dict[str, str]:
    if result.status == ServiceStatus.DOWN:
        return {"content": f"🔴 {service.name} is down ({service.url}). {result.error_message or 'Health check failed.'}"}
    return {"content": f"🟢 {service.name} recovered ({service.url})."}


async def send_webhook(webhook_url: str, payload: dict[str, str]) -> None:
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(webhook_url, json=payload)
        response.raise_for_status()


async def notify_status_change(
    service: Service,
    result: CheckResult,
    previous_status: ServiceStatus,
) -> bool:
    is_down_transition = result.status == ServiceStatus.DOWN and previous_status != ServiceStatus.DOWN
    is_recovery = previous_status == ServiceStatus.DOWN and result.status != ServiceStatus.DOWN
    if not settings.discord_webhook_url or not (is_down_transition or is_recovery):
        return False
    await send_webhook(settings.discord_webhook_url, alert_payload(service, result))
    return True
