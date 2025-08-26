from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv


# Загружает переменные окружения
load_dotenv()

# Настройки подключения 
DATABASE_URL = os.getenv("DATABASE_URL")

# Создает движок 
engine = create_engine(DATABASE_URL)

# Создает сессии
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс моделей
Base = declarative_base()


# Функция для получения сессии 
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
