from datetime import datetime, timedelta
from typing import Optional, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.auth import User, Role, Permission, UserSession, UserProfile, user_roles
from app.schemas.auth import UserCreate, UserUpdate
from app.utils.security import get_password_hash, verify_password, create_access_token

class AuthService:
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
        user = db.query(User).filter(User.username == username).first()
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuario deshabilitado por políticas de seguridad"
            )
        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()
        return user

    @staticmethod
    def create_session(db: Session, user: User, ip_address: Optional[str] = None, user_agent: Optional[str] = None) -> UserSession:
        session = UserSession(
            user_id=user.id,
            session_token=f"sess_{user.id[:8]}_{int(datetime.utcnow().timestamp())}",
            ip_address=ip_address,
            user_agent=user_agent,
            is_active=True,
            expires_at=datetime.utcnow() + timedelta(hours=8)
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def revoke_session(db: Session, session_token: str) -> bool:
        session = db.query(UserSession).filter(UserSession.session_token == session_token).first()
        if session:
            session.is_active = False
            session.revoked_at = datetime.utcnow()
            db.commit()
            return True
        return False

    @staticmethod
    def get_user_permissions(user: User) -> List[str]:
        perms = set()
        for role in user.roles:
            for p in role.permissions:
                perms.add(p.code)
        if user.is_superuser:
            perms.add("*")
        return list(perms)

    @staticmethod
    def create_user(db: Session, user_in: UserCreate) -> User:
        existing_user = db.query(User).filter(
            (User.username == user_in.username) | (User.email == user_in.email)
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nombre de usuario o correo electrónico ya registrado"
            )
        
        user = User(
            username=user_in.username,
            email=user_in.email,
            full_name=user_in.full_name,
            hashed_password=get_password_hash(user_in.password),
            department=user_in.department,
            is_active=True,
            is_superuser=False
        )
        db.add(user)
        db.flush()

        # Add profile
        profile = UserProfile(user_id=user.id)
        db.add(profile)

        # Assign roles
        if user_in.role_ids:
            roles = db.query(Role).filter(Role.id.in_(user_in.role_ids)).all()
            user.roles = roles

        db.commit()
        db.refresh(user)
        return user

