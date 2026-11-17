from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import LoginRequest, Token, UserResponse
from app.services.auth_service import AuthService
from app.services.audit_service import AuditService
from app.utils.security import create_access_token
from app.api.deps import get_current_user
from app.models.auth import User

router = APIRouter()

@router.post("/login", response_model=Token)
def login(login_req: LoginRequest, request: Request, db: Session = Depends(get_db)) -> Any:
    user = AuthService.authenticate_user(db, login_req.username, login_req.password)
    if not user:
        AuditService.log_action(
            db=db,
            action="LOGIN_FAILED",
            resource="AUTH",
            username=login_req.username,
            status="FAILURE",
            ip_address=request.client.host if request.client else None,
            details={"reason": "Credenciales inválidas"}
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nombre de usuario o contraseña incorrectos"
        )
    
    session = AuthService.create_session(
        db=db,
        user=user,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
    )

    roles = [r.name for r in user.roles]
    permissions = AuthService.get_user_permissions(user)

    token_data = {
        "sub": user.username,
        "user_id": user.id,
        "session_id": session.session_token,
        "roles": roles,
        "permissions": permissions
    }
    access_token = create_access_token(token_data)

    AuditService.log_action(
        db=db,
        action="LOGIN_SUCCESS",
        resource="AUTH",
        user=user,
        status="SUCCESS",
        session_id=session.session_token,
        ip_address=request.client.host if request.client else None
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 3600 * 8,
        "user_id": user.id,
        "username": user.username,
        "full_name": user.full_name,
        "roles": roles,
        "permissions": permissions
    }

@router.post("/logout")
def logout(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    auth_header = request.headers.get("authorization", "")
    session_id = request.headers.get("x-session-id")
    if session_id:
        AuthService.revoke_session(db, session_id)
        
    AuditService.log_action(
        db=db,
        action="LOGOUT",
        resource="AUTH",
        user=current_user,
        session_id=session_id,
        ip_address=request.client.host if request.client else None
    )
    return {"message": "Sesión cerrada correctamente"}

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    user_data = UserResponse.model_validate(current_user)
    if current_user.is_superuser:
        user_data.permissions = ["*"]
    else:
        perms = set()
        for role in current_user.roles:
            for p in role.permissions:
                perms.add(p.code)
        user_data.permissions = sorted(list(perms))
    return user_data

