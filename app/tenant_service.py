from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Tenant


def get_tenant_by_api_key(db: Session, api_key: str | None) -> Tenant:
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Tenant-API-Key header.",
        )

    tenant = db.query(Tenant).filter(Tenant.api_key == api_key).first()
    if tenant is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid tenant API key.",
        )

    return tenant


def validate_tenant_can_generate(tenant: Tenant) -> None:
    if not tenant.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant is inactive.",
        )

    if tenant.current_usage_count >= tenant.monthly_request_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Monthly request limit exceeded.",
        )


def increment_usage(db: Session, tenant: Tenant) -> None:
    tenant.current_usage_count += 1
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
