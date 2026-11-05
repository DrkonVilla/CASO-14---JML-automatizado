from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import UserCreate, UserUpdate, UserResponse, RoleResponse
from app.models.auth import User, Role
from app.services.auth_service import AuthService
from app.services.audit_service import AuditService
from app.api.deps import get_current_user, require_roles

router = APIRouter()

@router.get("/", response_model=List[UserResponse])
def list_users(
    skip: int = 0,
    limit: int = 50,
    department: Optional[str] = None,
    current_user: User = Depends(require_roles(["Superadministrador", "Administrador IAM", "Auditor", "Consulta"])),
    db: Session = Depends(get_db)
):
    query = db.query(User)
    if department:
        query = query.filter(User.department == department)
    return query.offset(skip).limit(limit).all()

@router.post("/", response_model=UserResponse)
def create_user(
    user_in: UserCreate,
    current_user: User = Depends(require_roles(["Superadministrador", "Administrador IAM"])),
    db: Session = Depends(get_db)
):
    user = AuthService.create_user(db, user_in)
    AuditService.log_action(
        db=db,
        action="CREATE_USER",
        resource="USERS",
        user=current_user,
        resource_id=user.id,
        details={"username": user.username, "roles": [r.name for r in user.roles]}
    )
    return user

@router.get("/roles/all", response_model=List[RoleResponse])
def get_all_roles(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Role).all()

@router.get("/{user_id}", response_model=UserResponse)
def get_user_by_id(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    return user

