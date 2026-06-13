from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.ai_service import generate_text
from app.database import get_db
from app.logging_service import log_ai_request
from app.schemas import GenerateRequest, GenerateResponse
from app.tenant_service import get_tenant_by_api_key, increment_usage, validate_tenant_can_generate


router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/generate", response_model=GenerateResponse)
def generate(
    payload: GenerateRequest,
    x_tenant_api_key: str | None = Header(default=None, alias="X-Tenant-API-Key"),
    db: Session = Depends(get_db),
) -> GenerateResponse:
    tenant = get_tenant_by_api_key(db, x_tenant_api_key)
    validate_tenant_can_generate(tenant)

    try:
        ai_response = generate_text(payload.prompt, tenant.allowed_model)
    except HTTPException as exc:
        log_ai_request(
            db=db,
            tenant_id=tenant.id,
            prompt=payload.prompt,
            model_used=tenant.allowed_model,
            response_text=str(exc.detail),
            status="failed",
        )
        raise

    increment_usage(db, tenant)
    log_ai_request(
        db=db,
        tenant_id=tenant.id,
        prompt=payload.prompt,
        model_used=tenant.allowed_model,
        response_text=ai_response,
        status="success",
    )

    return GenerateResponse(
        tenant_id=tenant.id,
        tenant_name=tenant.name,
        model=tenant.allowed_model,
        response=ai_response,
        usage={
            "current_usage_count": tenant.current_usage_count,
            "monthly_request_limit": tenant.monthly_request_limit,
            "remaining_requests": max(tenant.monthly_request_limit - tenant.current_usage_count, 0),
        },
    )
