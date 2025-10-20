from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password) -> str:
    """Безопасное хэширование пароля (с защитой от неправильных типов)"""
    if password is None:
        raise ValueError("Пароль не может быть пустым")
    if not isinstance(password, str):
        password = str(password)

    password = password.strip()
    encoded = password.encode("utf-8")

    if len(encoded) > 72:
        raise ValueError("Пароль не может быть длиннее 72 байт (ограничение bcrypt)")

    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not isinstance(plain_password, str):
        plain_password = str(plain_password)
    return pwd_context.verify(plain_password.strip(), hashed_password)