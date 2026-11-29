from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field

from .models import ServiceStatus


class ServiceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    url: AnyHttpUrl
    interval_seconds: int = Field(default=60, ge=5)
    timeout_seconds: int = Field(default=10, ge=1)
    slow_response_ms: int = Field(default=1000, ge=1)
    enabled: bool = True


class ServiceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    url: AnyHttpUrl | None = None
    interval_seconds: int | None = Field(default=None, ge=5)
    timeout_seconds: int | None = Field(default=None, ge=1)
    slow_response_ms: int | None = Field(default=None, ge=1)
    enabled: bool | None = None


class ServiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url: str
    interval_seconds: int
    timeout_seconds: int
    slow_response_ms: int
    enabled: bool
    status: ServiceStatus
    consecutive_failures: int
    created_at: datetime


class HealthCheckRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_id: int
    checked_at: datetime
    status: ServiceStatus
    response_time_ms: float | None
    http_status_code: int | None
    error_message: str | None


class IncidentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_id: int
    started_at: datetime
    resolved_at: datetime | None
    duration_seconds: float | None
    reason: str | None
