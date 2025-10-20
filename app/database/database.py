import os

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.database.base import Base
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
#create_async_engine: создаёт асинхронное подключение к базе данных PostgreSQL, используя драйвер asyncpg.
engine = create_async_engine(DATABASE_URL)
#async_session_maker: создаёт фабрику асинхронных сессий, используя созданный движок. Сессии используются для выполнения транзакций в базе данных.
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)