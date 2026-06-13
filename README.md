# Multi-Tenant AI SaaS Starter

A small FastAPI portfolio project that demonstrates how a multi-tenant AI SaaS backend can structure tenant-based API access, tenant-specific AI configuration, usage tracking, request logging, and simple admin controls.

This is intentionally not a production system. It uses API key headers, SQLite, and a compact service structure so the core architecture is easy to inspect and run locally.

## Why Multi-Tenant AI SaaS Architecture Matters

AI SaaS platforms often serve many customers from one backend while each customer needs separate configuration, limits, observability, and access controls. Even a simple implementation should clearly answer:

- Which tenant is making this request?
- Which model is that tenant allowed to use?
- Has the tenant exceeded its plan limits?
- How much usage has the tenant consumed?
- What happened during each AI request?

This starter demonstrates those ideas without adding full authentication, billing, frontend code, or infrastructure complexity.

## Features

- Tenant API key validation using `X-Tenant-API-Key`
- Per-tenant model configuration
- Per-tenant monthly request limits
- Active and inactive tenant status
- `POST /ai/generate` endpoint backed by the OpenAI API
- Usage count tracking after successful AI requests
- Request logging with prompt, model, response text, status, and timestamp
- Simple admin API key protection using `X-Admin-API-Key`
- Admin endpoints for tenants, usage, and logs
- SQLite by default

## Architecture

```mermaid
flowchart LR
    Client[Client] --> ApiKey[Tenant API Key Validation]
    ApiKey --> Config[Tenant Config]
    Config --> Limit[Usage Limit Check]
    Limit --> OpenAI[OpenAI API]
    OpenAI --> Logging[Request Logging]
    Logging --> Response[Response]
```

## Folder Structure

```text
app/
  main.py
  config.py
  database.py
  models.py
  schemas.py
  tenant_service.py
  ai_service.py
  logging_service.py
  routes/
    ai.py
    admin.py
    health.py
seed.py
requirements.txt
.env.example
.gitignore
Dockerfile
README.md
```

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create an environment file:

```bash
copy .env.example .env
```

Set your values:

```env
OPENAI_API_KEY=your_openai_api_key
ADMIN_API_KEY=dev-admin-key
DATABASE_URL=sqlite:///./app.db
```

The project uses SQLite by default. PostgreSQL is a natural future improvement for production deployments.

## Seed Sample Tenants

Run:

```bash
python seed.py
```

Seeded demo tenant keys:

```text
Startup Tenant: startup-demo-key
Enterprise Tenant: enterprise-demo-key
Suspended Tenant: suspended-demo-key
```

## Run Locally

```bash
uvicorn app.main:app --reload
```

Optional Docker run:

```bash
docker build -t multi-tenant-ai-saas-starter .
docker run --env-file .env -p 8000:8000 multi-tenant-ai-saas-starter
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Response:

```json
{
  "status": "ok"
}
```

## AI Generate Example

Request:

```bash
curl -X POST http://127.0.0.1:8000/ai/generate \
  -H "Content-Type: application/json" \
  -H "X-Tenant-API-Key: startup-demo-key" \
  -d "{\"prompt\":\"Write a short welcome email for a SaaS dashboard.\"}"
```

Example response:

```json
{
  "tenant_id": 1,
  "tenant_name": "Startup Tenant",
  "model": "gpt-4.1-mini",
  "response": "Welcome to your new SaaS dashboard...",
  "usage": {
    "current_usage_count": 1,
    "monthly_request_limit": 20,
    "remaining_requests": 19
  }
}
```

If a tenant is inactive:

```json
{
  "detail": "Tenant is inactive."
}
```

If a tenant exceeds its request limit:

```json
{
  "detail": "Monthly request limit exceeded."
}
```

## Admin Examples

All admin endpoints require `X-Admin-API-Key`.

List tenants:

```bash
curl http://127.0.0.1:8000/admin/tenants \
  -H "X-Admin-API-Key: dev-admin-key"
```

Get one tenant:

```bash
curl http://127.0.0.1:8000/admin/tenants/1 \
  -H "X-Admin-API-Key: dev-admin-key"
```

View usage:

```bash
curl http://127.0.0.1:8000/admin/usage \
  -H "X-Admin-API-Key: dev-admin-key"
```

View logs:

```bash
curl http://127.0.0.1:8000/admin/logs \
  -H "X-Admin-API-Key: dev-admin-key"
```

## Production Improvements

- JWT/OAuth authentication
- PostgreSQL migration
- Redis-based rate limiting
- Per-tenant billing integration
- Better observability and tracing
- Role-based access control
- Tenant-specific vector stores
- Deployment with Docker/Kubernetes

## Notes

- Demo tenant API keys are intentionally simple and should not be used in production.
- Do not commit real API keys or customer data.
- This project is designed as a clean portfolio starter, not a full SaaS platform.
