from app.database import Base, SessionLocal, engine
from app.models import Tenant


TENANTS = [
    {
        "name": "Startup Tenant",
        "api_key": "startup-demo-key",
        "allowed_model": "gpt-4.1-mini",
        "monthly_request_limit": 20,
        "current_usage_count": 0,
        "is_active": True,
    },
    {
        "name": "Enterprise Tenant",
        "api_key": "enterprise-demo-key",
        "allowed_model": "gpt-4.1-mini",
        "monthly_request_limit": 100,
        "current_usage_count": 0,
        "is_active": True,
    },
    {
        "name": "Suspended Tenant",
        "api_key": "suspended-demo-key",
        "allowed_model": "gpt-4.1-mini",
        "monthly_request_limit": 10,
        "current_usage_count": 0,
        "is_active": False,
    },
]


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for tenant_data in TENANTS:
            tenant = db.query(Tenant).filter(Tenant.api_key == tenant_data["api_key"]).first()
            if tenant is None:
                db.add(Tenant(**tenant_data))
            else:
                for key, value in tenant_data.items():
                    setattr(tenant, key, value)
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
    print("Seeded demo tenants.")
