import jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from typing import Optional  


# переменные окружения
load_dotenv()

security = HTTPBearer()

# настройки из .env
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

# объект для хеширования паролей
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    # Принимает обычный пароль, возвращает хешированный
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Сравнивает обычный пароль с хешированным
    # Возвращает True если пароли совпадают
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    # data - данные для токена{"sub": "user_id"}
    # expires_delta - время жизни токена 
    
    # Копирует, чтобы не изменять оригинал
    to_encode = data.copy()
    
    # Если время жизни не указано, использует дефолтное
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Добавляет время истечения в данные токена
    to_encode.update({"exp": expire})
    
    # Создает токен: данные,ключ,алгоритм
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:  
    # Принимает токен, возвращает данные из токена или None
    
    try:
        # Декодирует токен
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        # payload содержит: {"sub": "user_id", "exp": timestamp}
        return payload
        
    except jwt.ExpiredSignatureError:
        # Токен истек
        return None
        
    except jwt.PyJWTError:
        # Токен невалидный 
        return None


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials  
    payload = verify_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Невалидный или истекший токен")

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Токен не содержит ID")

    user: User = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Пользователь не найден")

    if not user.is_active:
        raise HTTPException(status_code=401, detail="Пользователь деактивирован")

    return user


