from typing import List, Optional
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.auth import User, UserSession
from app.utils.security import decode_access_token
from app.config import settings

security = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    token: Optional[str] = None,
    x_jml_api_key: Optional[str] = Header(None, alias="x-jml-api-key"),
    db: Session = Depends(get_db)
) -> User:
    # 1. Autenticación máquina-a-máquina segura para el motor de orquestación n8n
    if x_jml_api_key and (x_jml_api_key == settings.JML_WEBHOOK_SECRET or x_jml_api_key == settings.N8N_API_KEY):
        service_user = db.query(User).filter(User.username == "admin").first()
        if service_user:
            return service_user

    # 2. Autenticación basada en Bearer JWT o parámetro de query (?token=...)
    raw_token = credentials.credentials if credentials else token
    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales de autenticación no proporcionadas",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(raw_token)
    username = payload.get("sub")
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Usuario inactivo")
    
    return user

def require_permissions(required_permissions: List[str]):
    def permission_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.is_superuser:
            return current_user
        
        user_perms = set()
        for role in current_user.roles:
            for perm in role.permissions:
                user_perms.add(perm.code)
        
        for req in required_permissions:
            if req not in user_perms and "*" not in user_perms:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permiso insuficiente. Requiere: {req}"
                )
        return current_user
    return permission_checker

def require_roles(allowed_roles: List[str]):
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.is_superuser:
            return current_user
        user_role_names = [r.name for r in current_user.roles]
        if not any(r in allowed_roles for r in user_role_names):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acceso restringido. Requiere uno de los roles: {', '.join(allowed_roles)}"
            )
        return current_user
    return role_checker

