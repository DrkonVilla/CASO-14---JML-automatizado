import csv
import io
from typing import List, Optional
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.hr import EmployeeCreate, EmployeeUpdate, EmployeeResponse, DepartmentResponse, PositionResponse
from app.models.hr import Employee, Department, Position
from app.api.deps import get_current_user, require_permissions
from app.services.audit_service import AuditService
from app.models.auth import User

router = APIRouter()

@router.get("/", response_model=List[EmployeeResponse])
def list_employees(
    skip: int = 0,
    limit: int = 100,
    department_id: Optional[str] = None,
    status_filter: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Employee)
    if department_id:
        query = query.filter(Employee.department_id == department_id)
    if status_filter:
        query = query.filter(Employee.status == status_filter)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Employee.first_name.ilike(search_pattern)) |
            (Employee.last_name.ilike(search_pattern)) |
            (Employee.email.ilike(search_pattern)) |
            (Employee.employee_number.ilike(search_pattern))
        )
    return query.offset(skip).limit(limit).all()

@router.get("/meta/departments", response_model=List[DepartmentResponse])
def get_departments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Department).order_by(Department.name).all()

@router.get("/meta/positions", response_model=List[PositionResponse])
def get_positions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Position).order_by(Position.title).all()

@router.post("/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(
    emp_in: EmployeeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verificación específica de unicidad (409 Conflict)
    if db.query(Employee).filter(Employee.email == emp_in.email).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un colaborador registrado con el correo: {emp_in.email}"
        )
    if db.query(Employee).filter(Employee.employee_number == emp_in.employee_number).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un colaborador con el número de empleado: {emp_in.employee_number}"
        )
    if db.query(Employee).filter(Employee.national_id == emp_in.national_id).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un colaborador con el documento de identidad / DNI: {emp_in.national_id}"
        )

    # Validar existencia de departamento si se suministra (400 Bad Request)
    if emp_in.department_id:
        dept = db.query(Department).filter(Department.id == emp_in.department_id).first()
        if not dept:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El departamento especificado ({emp_in.department_id}) no existe en el sistema"
            )

    # Validar existencia de posición/cargo si se suministra (400 Bad Request)
    if emp_in.position_id:
        pos = db.query(Position).filter(Position.id == emp_in.position_id).first()
        if not pos:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El cargo / posición especificada ({emp_in.position_id}) no existe en el sistema"
            )

    emp_data = emp_in.model_dump()
    emp = Employee(**emp_data)
    
    try:
        db.add(emp)
        db.commit()
        db.refresh(emp)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno al persistir el colaborador en la base de datos: {str(e)}"
        )

    AuditService.log_action(
        db=db,
        action="CREATE_EMPLOYEE",
        resource="EMPLOYEES",
        user=current_user,
        resource_id=emp.id,
        details={"name": f"{emp.first_name} {emp.last_name}", "email": emp.email}
    )
    return emp

@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado")
    return emp

@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: str,
    emp_update: EmployeeUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado")

    update_data = emp_update.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(emp, field, val)
    emp.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(emp)

    AuditService.log_action(
        db=db,
        action="UPDATE_EMPLOYEE",
        resource="EMPLOYEES",
        user=current_user,
        resource_id=emp.id,
        details=update_data
    )
    return emp

@router.post("/import-csv")
def import_employees_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    content = file.file.read().decode('utf-8')
    csv_reader = csv.DictReader(io.StringIO(content))
    imported_count = 0
    errors = []

    for row_idx, row in enumerate(csv_reader, start=1):
        try:
            emp_number = row.get("employee_number", f"EMP-{row_idx:04d}")
            email = row.get("email")
            if not email:
                continue

            existing = db.query(Employee).filter(Employee.email == email).first()
            if existing:
                continue

            # Look up or create department if provided
            dept_id = None
            dept_name = row.get("department")
            if dept_name:
                dept = db.query(Department).filter(Department.name == dept_name).first()
                if not dept:
                    dept = Department(code=dept_name[:4].upper(), name=dept_name)
                    db.add(dept)
                    db.flush()
                dept_id = dept.id

            emp = Employee(
                employee_number=emp_number,
                first_name=row.get("first_name", "Nombre"),
                last_name=row.get("last_name", "Apellido"),
                email=email,
                national_id=row.get("national_id", f"ID-{row_idx:05d}"),
                phone=row.get("phone"),
                status=row.get("status", "ACTIVE"),
                hire_date=date.today(),
                department_id=dept_id,
                location=row.get("location", "Sede Central")
            )
            db.add(emp)
            imported_count += 1
        except Exception as e:
            errors.append(f"Fila {row_idx}: {str(e)}")

    db.commit()
    AuditService.log_action(
        db=db,
        action="CSV_IMPORT_EMPLOYEES",
        resource="EMPLOYEES",
        user=current_user,
        details={"imported": imported_count, "errors": errors}
    )
    return {"imported_count": imported_count, "errors": errors}

