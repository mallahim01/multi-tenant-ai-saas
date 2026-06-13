from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import AIRequestLog, Tenant
from app.schemas import RequestLogRead, TenantRead, TenantUsage


router = APIRouter(prefix="/admin", tags=["admin"])


def require_admin_key(
    x_admin_api_key: str | None = Header(default=None, alias="X-Admin-API-Key"),
) -> None:
    if not x_admin_api_key or x_admin_api_key != settings.admin_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin API key.",
        )


@router.get("/tenants", response_model=list[TenantRead], dependencies=[Depends(require_admin_key)])
def list_tenants(db: Session = Depends(get_db)) -> list[Tenant]:
    return db.query(Tenant).order_by(Tenant.id).all()


@router.get("/tenants/{tenant_id}", response_model=TenantRead, dependencies=[Depends(require_admin_key)])
def get_tenant(tenant_id: int, db: Session = Depends(get_db)) -> Tenant:
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if tenant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found.")
    return tenant


@router.get("/usage", response_model=list[TenantUsage], dependencies=[Depends(require_admin_key)])
def get_usage(db: Session = Depends(get_db)) -> list[TenantUsage]:
    tenants = db.query(Tenant).order_by(Tenant.id).all()
    return [
        TenantUsage(
            tenant_id=tenant.id,
            tenant_name=tenant.name,
            monthly_request_limit=tenant.monthly_request_limit,
            current_usage_count=tenant.current_usage_count,
            remaining_requests=max(tenant.monthly_request_limit - tenant.current_usage_count, 0),
            is_active=tenant.is_active,
        )
        for tenant in tenants
    ]


@router.get("/logs", response_model=list[RequestLogRead], dependencies=[Depends(require_admin_key)])
def get_logs(db: Session = Depends(get_db), limit: int = 50) -> list[AIRequestLog]:
    limit = min(max(limit, 1), 200)
    return db.query(AIRequestLog).order_by(AIRequestLog.created_at.desc()).limit(limit).all()
