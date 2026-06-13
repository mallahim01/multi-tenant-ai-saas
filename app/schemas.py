from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)


class GenerateResponse(BaseModel):
    tenant_id: int
    tenant_name: str
    model: str
    response: str
    usage: dict[str, int]


class TenantRead(BaseModel):
    id: int
    name: str
    allowed_model: str
    monthly_request_limit: int
    current_usage_count: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TenantUsage(BaseModel):
    tenant_id: int
    tenant_name: str
    monthly_request_limit: int
    current_usage_count: int
    remaining_requests: int
    is_active: bool


class RequestLogRead(BaseModel):
    id: int
    tenant_id: int
    prompt: str
    model_used: str
    response_text: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
