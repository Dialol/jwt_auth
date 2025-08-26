from app.database import SessionLocal
from app.models import User
from app.auth import get_password_hash


def init_test_data():
    #Создает тестовых пользователей
    db = SessionLocal()
    
    # Список тестовых пользователей
    test_users = [
        ("admin@example.com", "Admin", "User", "admin123", "admin"),
        ("manager@example.com", "Manager", "User", "manager123", "manager"),
        ("user@example.com", "Regular", "User", "user123", "user")
    ]
    
    for email, first_name, last_name, password, role in test_users:
        # Проверяем, существует ли пользователь
        existing_user = db.query(User).filter(User.email == email).first()
        if not existing_user:
            user = User(
                first_name=first_name,
                last_name=last_name,
                email=email,
                hashed_password=get_password_hash(password),
                role=role
            )
            db.add(user)
            print(f"Создан пользователь: {email}")
    
    db.commit()
    db.close()
