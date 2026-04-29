from sqlalchemy import text

from app.db.session import engine


async def check_database_connection() -> bool:
    async with engine.begin() as connection:
        await connection.execute(text("SELECT 1"))
    return True
