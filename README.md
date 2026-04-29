# FastAPI LLM Boilerplate

Production-ready FastAPI backend boilerplate for AI and LLM applications with:

- FastAPI + async SQLAlchemy
- PostgreSQL + Alembic
- JWT authentication
- Multi-provider LLM abstraction
- Usage and cost tracking
- Typed configuration via Pydantic Settings

## Project Structure

```text
app/
  main.py
  core/
  db/
  models/
  schemas/
  api/
  services/
  repositories/
migrations/
tests/
.env.example
pyproject.toml
alembic.ini
requirements.txt
req.txt
```

## Requirements

- Python 3.11+
- PostgreSQL 14+

## Setup

### 1. Create a virtual environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

You can also use:

```bash
pip install -r req.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Update:

- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `LLM_PROVIDER`
- The API key and model for your selected provider

Supported providers:

- `openai`
- `xai`
- `grok` (normalized to `xai`)
- `gemini`
- `anthropic`

## PostgreSQL Setup

Run this inside `psql`:

```bash
psql -U postgres -h localhost
```

Then:

```sql
CREATE DATABASE llm_boilerplate;
```

Example connection string:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/llm_boilerplate
```

Important:

- Do not use `postgresql://...`.
- Do not use `postgresql+psycopg2://...`.
- This project uses SQLAlchemy async mode, so PostgreSQL must use `postgresql+asyncpg://...`.

## Run Migrations

```bash
alembic upgrade head
```

Create a new migration later with:

```bash
alembic revision --autogenerate -m "describe change"
```

## Start the API

```bash
uvicorn app.main:app --reload
```

Docs:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Health

- `GET /api/v1/health`
- `GET /api/v1/health/db`

### Auth

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

### LLM

- `POST /api/v1/llm/chat`
- `GET /api/v1/llm/usage`
- `GET /api/v1/llm/usage/{id}`
- `GET /api/v1/llm/usage/summary`
- `GET /api/v1/llm/usage/provider/{provider}`

## Sample cURL Commands

Register:

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"Password123","full_name":"Example User"}'
```

Login:

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"Password123"}'
```

LLM chat:

```bash
curl -X POST http://localhost:8000/api/v1/llm/chat \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a short summary of FastAPI.",
    "messages": [{"role":"system","content":"You are concise and helpful."}],
    "endpoint": "/api/v1/llm/chat"
  }'
```

## LLM Provider Selection

Set the provider in `.env`:

```env
LLM_PROVIDER=openai
```

Each provider adapter returns a normalized response with:

- provider
- model
- prompt
- output text
- token counts
- cost estimate
- latency
- created timestamp

If token or pricing data is unavailable, the app stores `null` instead of guessing.

## Usage and Cost Tracking

Every LLM request is persisted to `llm_usage`, including:

- success/failure status
- prompt and response text
- token counts
- estimated cost
- latency
- error message when applicable

Repository helpers support:

- get by id
- recent usage
- usage by provider
- usage by model
- usage by date range
- total cost
- total tokens
- grouped summary by provider/model/date

## Adding a New LLM Provider

1. Add new config fields in `app/core/config.py`.
2. Create a new adapter in `app/services/llm/`.
3. Register the adapter in `app/services/llm/factory.py`.
4. Add pricing in `app/services/llm/cost_calculator.py`.
5. Extend tests for provider selection and normalized responses.

## Authentication Notes

- Passwords are hashed with bcrypt via Passlib.
- JWT access tokens are signed with `JWT_SECRET_KEY`.
- `GET /api/v1/auth/me` shows the current authenticated user.
- The `role` field is included to support future authorization expansion.

## Testing

Run tests with:

```bash
pytest
```

Recommended focus:

- provider selection
- auth flows
- repository aggregation
- health endpoints
- mocked LLM chat behavior

## Troubleshooting

### Selected provider key missing

Example:

```text
Selected provider 'gemini' requires GEMINI_API_KEY but it is missing.
```

Add the correct API key to `.env` or switch `LLM_PROVIDER`.

### Database connection issues

- Verify PostgreSQL is running
- Verify `DATABASE_URL`
- Re-run `alembic upgrade head`

### JWT errors

- Ensure `JWT_SECRET_KEY` is set
- Use the bearer token returned by `/api/v1/auth/login`

### Provider API failures

- Validate the API key
- Validate the configured model name
- Check provider availability and quotas

## Production Notes

- Replace development secrets before deployment
- Restrict `CORS_ORIGINS`
- Run behind a production ASGI server
- Add request IDs and structured log shipping if needed
- Consider background jobs for heavy LLM workflows
- Rotate secrets through your deployment platform instead of committing them
