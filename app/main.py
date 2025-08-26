from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.database import get_db, engine
from app.models import Base, User, UserSession
from app.schemas import UserCreate, UserLogin, UserResponse, UserUpdate, Token
from app.auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_user,
)
from app.permissions import require_role, require_access
from app.init_db import init_test_data


# Создает таблицы в базе
Base.metadata.create_all(bind=engine)

app = FastAPI(title="JWTAuth")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Создает тестовые данные
init_test_data()



@app.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):  
    if user_data.password != user_data.password_confirm:
        raise HTTPException(  
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пароли не совпали",
        )
    
    existing_user = (
        db.query(User)
        .filter(User.email == user_data.email)
        .first()
    )
    
    # Проверяет, существует ли пользователь
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email уже зарегистрирован",
        )
    
    # создает пользователя
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        email=user_data.email,
        hashed_password=hashed_password,
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


# 
@app.post("/login", response_model=Token)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = (
        db.query(User)
        .filter(User.email == user_data.email)
        .first()
    )
    
    if not user or not verify_password(
        user_data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Аккаунт деактивирован",
        )

    # Создает токен
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return {"access_token": access_token, "token_type": "bearer"}



@app.get("/profile", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user


# Тестовый endpoint для проверки
@app.get("/test")
def test_auth(current_user: User = Depends(get_current_user)):
    return {
        "message": f"Привет, {current_user.first_name}",  
        "user_id": current_user.id,
    }


# обновление данных
@app.put("/profile", response_model=UserResponse)
def update_profile(
        user_data: UserUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        ):
    if user_data.first_name is not None:
        current_user.first_name = user_data.first_name

    if user_data.last_name is not None:
        current_user.last_name = user_data.last_name

    if user_data.email is not None:
        existing_user = (
                db.query(User)
                .filter(
                    User.email == user_data.email,
                    User.id != current_user.id)
                .first()
                )
        if existing_user:
            raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="email уже использован"
                    )
        current_user.email = user_data.email

    current_user.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(current_user)

    return current_user


# Удаления пользователя
@app.delete("/profile")
def delete_profile(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        ):
    # мягкое удаление как в задаче
    current_user.is_active = False
    current_user.updated_at = datetime.now(timezone.utc)

    db.query(UserSession).filter(
            UserSession.user_id == current_user.id).delete()
    db.commit() 

    return {"message": "Аккаунт успешно удален"}


# логаут - удаляет сессию, можно создать новую 
@app.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    """
    Токен остается валидным до истечения времени
    Клиент должен удалить токен на своей стороне
   
    Я бы реализовал тут посложнее и понадежнее
    Создал таблицу blacklist_tokens
    Проверял каждый на blacklist
    """
    return {"message": "Успешный выход из системы"}


@app.get("/data")
def get_data(current_user: User = Depends(require_access("data"))):
    #Получить данные в зависимости от роли
    if current_user.role == "admin":
        return {"columns": ["c1", "c2", "c3", "c4", "c5"]}
    elif current_user.role == "manager":
        return {"columns": ["c1", "c2", "c3"]}
    else:
        return {"columns": ["col1", "c2"]}


@app.get("/posts")
def get_posts(
        current_user: User = Depends(require_access("posts:read"))):
    #Список постов

    return [{"id": 1, "title": "Пост 1"}, {"id": 2, "title": "Пост 2"}]


@app.post("/posts")
def create_post(post_data: dict,
                current_user: User = Depends(require_access("posts"))):
    #Создание поста - только менеджер/админ
    return {"id": 3, "title": post_data.get("title")}


@app.get("/admin")
def admin_panel(current_user: User = Depends(require_role(["admin"]))):
    # админ-панель - только админ
    return {"message": "админ-панель"}


@app.get("/users")
def get_users(
        current_user: User = Depends(require_role(["admin", "manager"]))):
    #список пользователей - админ и менеджер
    return [{"id": 1, "name": "User 1"}, {"id": 2, "name": "User 2"}]
