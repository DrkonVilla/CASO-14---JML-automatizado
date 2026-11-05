import re
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, field_validator, model_validator

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

class DepartmentBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentResponse(DepartmentBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True

class PositionBase(BaseModel):
    code: str
    title: str
    department_id: Optional[str] = None
    description: Optional[str] = None

class PositionCreate(PositionBase):
    pass

class PositionResponse(PositionBase):
    id: str
    created_at: datetime
    department: Optional[DepartmentResponse] = None

    class Config:
        from_attributes = True

class EmployeeBase(BaseModel):
    employee_number: str
    first_name: str
    last_name: str
    email: str
    personal_email: Optional[str] = None
    phone: Optional[str] = None
    national_id: str
    status: str = "ACTIVE"
    hire_date: date
    termination_date: Optional[date] = None
    department_id: Optional[str] = None
    position_id: Optional[str] = None
    manager_id: Optional[str] = None
    location: str = "Sede Central"

    @model_validator(mode="before")
    @classmethod
    def populate_dates_and_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            # Normalizar start_date o fecha_ingreso -> hire_date
            if not data.get("hire_date"):
                if data.get("start_date"):
                    data["hire_date"] = data["start_date"]
                elif data.get("fecha_ingreso"):
                    data["hire_date"] = data["fecha_ingreso"]
        return data

    @field_validator("email", mode="before")
    @classmethod
    def validate_corporate_email(cls, v: Any) -> str:
        if not isinstance(v, str):
            raise ValueError("El correo corporativo debe ser una cadena de texto")
        v = v.strip().lower()
        if not EMAIL_REGEX.match(v):
            raise ValueError("Formato de correo electrónico corporativo inválido (ejemplo: usuario@empresa.com)")
        return v

    @field_validator("personal_email", mode="before")
    @classmethod
    def validate_personal_email(cls, v: Any) -> Optional[str]:
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        v = v.strip().lower()
        if not EMAIL_REGEX.match(v):
            raise ValueError("Formato de correo personal inválido")
        return v

    @field_validator("hire_date", "termination_date", mode="before")
    @classmethod
    def parse_flexible_dates(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        if isinstance(v, date):
            return v
        if isinstance(v, str):
            v = v.strip()
            for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
                try:
                    return datetime.strptime(v, fmt).date()
                except ValueError:
                    pass
            raise ValueError("Formato de fecha inválido. Utilice AAAA-MM-DD o DD/MM/AAAA")
        return v

    @field_validator("department_id", "position_id", "manager_id", "phone", mode="before")
    @classmethod
    def empty_str_to_none(cls, v: Any) -> Optional[str]:
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        return v

class EmployeeCreate(EmployeeBase):
    pass

class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    personal_email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None
    department_id: Optional[str] = None
    position_id: Optional[str] = None
    manager_id: Optional[str] = None
    location: Optional[str] = None
    termination_date: Optional[date] = None

    @field_validator("email", mode="before")
    @classmethod
    def validate_opt_email(cls, v: Any) -> Optional[str]:
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        v = v.strip().lower()
        if not EMAIL_REGEX.match(v):
            raise ValueError("Formato de correo electrónico corporativo inválido")
        return v

    @field_validator("personal_email", mode="before")
    @classmethod
    def validate_opt_personal_email(cls, v: Any) -> Optional[str]:
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        v = v.strip().lower()
        if not EMAIL_REGEX.match(v):
            raise ValueError("Formato de correo personal inválido")
        return v

    @field_validator("termination_date", mode="before")
    @classmethod
    def parse_opt_term_date(cls, v: Any) -> Any:
        if v is None or v == "":
            return None
        if isinstance(v, date):
            return v
        if isinstance(v, str):
            v = v.strip()
            for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
                try:
                    return datetime.strptime(v, fmt).date()
                except ValueError:
                    pass
            raise ValueError("Formato de fecha inválido. Utilice AAAA-MM-DD o DD/MM/AAAA")
        return v

    @field_validator("department_id", "position_id", "manager_id", "phone", mode="before")
    @classmethod
    def empty_str_to_none(cls, v: Any) -> Optional[str]:
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        return v

class EmployeeResponse(EmployeeBase):
    id: str
    created_at: datetime
    updated_at: datetime
    department: Optional[DepartmentResponse] = None
    position: Optional[PositionResponse] = None

    class Config:
        from_attributes = True

class HREventCreate(BaseModel):
    event_type: str  # JOINER, MOVER, LEAVER
    employee_id: str
    effective_date: date
    source: str = "HR_PORTAL"
    payload: Optional[Dict[str, Any]] = None

class HREventResponse(BaseModel):
    id: str
    event_type: str
    employee_id: str
    effective_date: date
    status: str
    idempotency_key: str
    correlation_id: str
    source: str
    payload: Optional[Dict[str, Any]] = None
    result_summary: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None
    employee: Optional[EmployeeResponse] = None

    class Config:
        from_attributes = True

