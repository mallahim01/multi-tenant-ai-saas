from fastapi import FastAPI

from app.database import Base, engine
from app.routes import admin, ai, health


app = FastAPI(
    title="Multi-Tenant AI SaaS Starter",
    description="A small FastAPI starter for tenant-scoped AI API access.",
    version="0.1.0",
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


app.include_router(health.router)
app.include_router(ai.router)
app.include_router(admin.router)
