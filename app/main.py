import os
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, Optional
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, Query, HTTPException
import uvicorn
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.staticfiles import StaticFiles
from app.database.database import init_db, async_session_maker
from app.database.models import User
from app.users.schemas import UserCreate, UserRead, UserLogin
from fastapi.responses import JSONResponse, FileResponse
from fastapi import Request

from app.utils.security import hash_password, verify_password

load_dotenv()

# Хранилище "активных" пользователей
active_sessions = {}

# ✅ Добавляем недостающую зависимость
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Создаёт асинхронную сессию SQLAlchemy и отдает её в endpoint.
    """
    async with async_session_maker() as session:
        yield session

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Запуск приложения — создаём таблицы и подключаем БД
    await init_db()
    print("✅ База данных инициализирована")
    yield  # ← здесь работает приложение
    # Завершение работы — можно закрыть соединения, очистить ресурсы
    print("🛑 Приложение остановлено")

app = FastAPI(lifespan=lifespan)

# Указываем путь к папке static
static_dir = os.path.join(os.path.dirname(__file__), "static")

# Проверяем, что папка существует
if not os.path.exists(static_dir):
    print(f"⚠️ Папка static не найдена по пути: {static_dir}")
else:
    print(f"✅ Папка static подключена: {static_dir}")

# Подключаем статику
app.mount("/static", StaticFiles(directory=static_dir), name="static")
@app.get("/", summary="Страница входа")
async def login_page():
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "login.html"))

# 📄 Страница регистрации (HTML)
@app.get("/register", summary="Страница регистрации")
async def register_page():
    file_path = os.path.join(os.path.dirname(__file__), "static", "register.html")
    return FileResponse(file_path)

# 📄 1. Отображение страницы логина (GET)
@app.get("/login", summary="Страница авторизации")
async def login_page():
    file_path = os.path.join(os.path.dirname(__file__), "static", "login.html")
    return FileResponse(file_path)

@app.post("/register", summary="Регистрация пользователя")
async def user_register(user: UserCreate, session: AsyncSession = Depends(get_session)):
    try:
        hashed_pw = hash_password(user.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    new_user = User(
        firstname=user.firstname,
        lastname=user.lastname,
        email=user.email,
        password=hashed_pw,
    )
    session.add(new_user)
    await session.commit()
    return {"ok": True, "message": "Пользователь успешно зарегистрирован"}


@app.post("/login", summary="Авторизация на сервере")
async def user_login(credentials: UserLogin, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(User).where(User.email == credentials.email))
    user = result.scalars().first()

    # 🔹 Проверяем, что пользователь найден и пароль подходит
    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=401, detail="Неверные данные для входа")

    return {"message": "Успешный вход", "user_id": user.id}

# 📄 HTML-страница профиля
@app.get("/me", summary="Страница профиля")
async def user_profile_page():
    """Отображает HTML-страницу профиля пользователя"""
    file_path = os.path.join(os.path.dirname(__file__), "static", "profile.html")
    return FileResponse(file_path)

# 📦 API-эндпоинт для получения данных пользователя
@app.get("/api/me", summary="Информация о пользователе", response_model=UserRead)
async def get_user_info(
    user_id: int = Query(..., description="ID пользователя"),
    session: AsyncSession = Depends(get_session),
):
    """
    Возвращает информацию о пользователе в JSON-формате.
    Используется на странице профиля.
    """
    user = await session.scalar(select(User).filter(User.id == user_id))

    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return JSONResponse({
        "id": user.id,
        "firstname": user.firstname,
        "lastname": user.lastname,
        "is_admin": user.is_admin,
        "created_at": str(user.created_at),
        "updated_at": str(user.updated_at)
    })
@app.get("/logout", summary="Выход из учетной записи")
@app.post("/logout", summary="Выход из учетной записи")
async def user_logout(request: Request, email: Optional[str] = None):
    """
    Простой выход — удаляем пользователя из активных сессий и открываем страницу выхода
    """
    # Проверяем, передан ли email
    if email:
        if email in active_sessions:
            active_sessions.pop(email)
            print(f"👋 Пользователь {email} успешно вышел из системы")
        else:
            print(f"⚠️ Пользователь {email} не найден в активных сессиях")

    # Возвращаем HTML-страницу выхода
    file_path = os.path.join(os.path.dirname(__file__), "static", "logout.html")
    return FileResponse(file_path)



if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) #запуск ASGI-сервера