from fastapi import APIRouter

from app.db.init_db import check_database_connection


router = APIRouter()


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/db")
async def db_health_check() -> dict[str, str]:
    await check_database_connection()
    return {"status": "ok"}
