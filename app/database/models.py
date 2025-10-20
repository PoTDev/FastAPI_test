from sqlalchemy import Column, BigInteger, String, Integer, Date, Enum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
import enum
import datetime as dt

from app.database.base import Base

# Mapped — это современный способ аннотировать типы данных для колонок в моделях SQLAlchemy. Он позволяет более четко
# указать, что переменная представляет собой колонку таблицы в базе данных, делая код более читаемым и понятным.
# mapped_column — это функция, которая используется для создания колонок в моделях SQLAlchemy. Она принимает в
# качестве аргументов тип данных колонки и дополнительные параметры, такие как primary_key, nullable, default и так
# далее

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    firstname: Mapped[str | None] = mapped_column(String(128), nullable=True)
    lastname: Mapped[str | None] = mapped_column(String(128), nullable=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_admin: Mapped[bool] = mapped_column(Integer, default=0)  # 1 - admin, 0 - user
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
