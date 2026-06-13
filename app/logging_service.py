from sqlalchemy.orm import Session

from app.models import AIRequestLog


def log_ai_request(
    db: Session,
    tenant_id: int,
    prompt: str,
    model_used: str,
    status: str,
    response_text: str | None = None,
) -> AIRequestLog:
    log = AIRequestLog(
        tenant_id=tenant_id,
        prompt=prompt,
        model_used=model_used,
        response_text=response_text[:2000] if response_text else None,
        status=status,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
