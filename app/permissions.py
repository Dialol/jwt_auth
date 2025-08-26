from fastapi import Depends, HTTPException, status
from app.models import User
from app.auth import get_current_user


def get_user_access(role: str, resource: str) -> bool:
    # пределяет доступ роли 
    # Админ имеет доступ ко всему
    if role == "admin":
        return True
    
    # Права менеджера
    if role == "manager":
        if resource in ["data", "posts"]:
            return True
    
    # Права пользователя
    if role == "user":
        if resource in ["data", "posts:read"]:
            return True
    
    return False


def require_role(allowed_roles: list):
    # Проверяет роль 
    def role_dependency(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для доступа"
            )
        return current_user
    return role_dependency


def require_access(resource: str):
    #Проверяет доступ к ресурсу

    def access_dependency(current_user: User = Depends(get_current_user)):
        if not get_user_access(current_user.role, resource):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав"
            )
        return current_user
    return access_dependency
