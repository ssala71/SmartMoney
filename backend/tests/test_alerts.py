import pytest

from app import alerts
from app.models import Service, ServiceStatus
from app.monitoring import CheckResult


@pytest.mark.anyio
async def test_down_alert_is_sent_once_for_a_down_transition(monkeypatch):
    sent = []

    async def fake_send(url, payload):
        sent.append((url, payload))

    monkeypatch.setattr(alerts.settings, "discord_webhook_url", "https://discord.test/webhook")
    monkeypatch.setattr(alerts, "send_webhook", fake_send)
    service = Service(name="Example", url="https://example.com")
    down = CheckResult(ServiceStatus.DOWN, None, None, "timeout")

    assert await alerts.notify_status_change(service, down, ServiceStatus.UNKNOWN) is True
    assert await alerts.notify_status_change(service, down, ServiceStatus.DOWN) is False
    assert len(sent) == 1
    assert "down" in sent[0][1]["content"]


@pytest.mark.anyio
async def test_recovery_alert_is_sent_after_down(monkeypatch):
    sent = []

    async def fake_send(url, payload):
        sent.append(payload)

    monkeypatch.setattr(alerts.settings, "discord_webhook_url", "https://discord.test/webhook")
    monkeypatch.setattr(alerts, "send_webhook", fake_send)
    service = Service(name="Example", url="https://example.com")
    healthy = CheckResult(ServiceStatus.HEALTHY, 20, 200)

    assert await alerts.notify_status_change(service, healthy, ServiceStatus.DOWN) is True
    assert "recovered" in sent[0]["content"]
