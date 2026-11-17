import re
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, field_validator

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str
    username: str
    full_name: str
    roles: List[str]
    permissions: List[str]

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None
    username: Optional[str] = None
    roles: List[str] = []
    permissions: List[str] = []

class LoginRequest(BaseModel):
    username: str
    password: str

class PermissionResponse(BaseModel):
    id: str
    code: str
    module: str
    action: str
    description: Optional[str] = None

    class Config:
        from_attributes = True

class RoleResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    is_system_role: bool
    permissions: List[PermissionResponse] = []

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    email: str
    full_name: str
    password: str
    department: Optional[str] = None
    role_ids: List[str] = []

    @field_validator("email", mode="before")
    @classmethod
    def validate_user_email(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("El correo electrónico debe ser una cadena de texto")
        v = v.strip().lower()
        if not EMAIL_REGEX.match(v):
            raise ValueError("Formato de correo electrónico inválido")
        return v

class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None
    department: Optional[str] = None
    role_ids: Optional[List[str]] = None

    @field_validator("email", mode="before")
    @classmethod
    def validate_opt_user_email(cls, v: Optional[str]) -> Optional[str]:
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        v = v.strip().lower()
        if not EMAIL_REGEX.match(v):
            raise ValueError("Formato de correo electrónico inválido")
        return v

class UserProfileResponse(BaseModel):
    phone: Optional[str] = None
    job_title: Optional[str] = None
    theme_preference: str = "dark"
    notifications_enabled: bool = True
    mfa_enabled: bool = False

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: str
    is_active: bool
    is_superuser: bool
    department: Optional[str] = None
    created_at: datetime
    last_login: Optional[datetime] = None
    roles: List[RoleResponse] = []
    profile: Optional[UserProfileResponse] = None
    permissions: List[str] = []

    class Config:
        from_attributes = True

class UserSessionResponse(BaseModel):
    id: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    is_active: bool
    created_at: datetime
    expires_at: datetime

    class Config:
        from_attributes = True

