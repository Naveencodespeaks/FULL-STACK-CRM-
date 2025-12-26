# Mahavir Ops Portal Backend

FastAPI backend for the operations portal.

## Setup

1. Copy `.env.example` to `.env` and configure
2. Install dependencies: `pip install -e .`
3. Run migrations: `alembic upgrade head`
4. Start server: `uvicorn src.main:app --reload`