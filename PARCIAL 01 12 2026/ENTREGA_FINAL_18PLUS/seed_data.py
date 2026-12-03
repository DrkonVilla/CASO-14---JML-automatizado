import uuid
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
from app.database import SessionLocal, Base, engine
from app.models import (
    User, Role, Permission, UserProfile, Department, Position, Employee,
    ConnectedSystem, Entitlement, RoleEntitlementPolicy, Playbook,
    HREvent, Account, AccountEntitlement, SecurityIncident
)
from app.utils.security import get_password_hash

# Precomputed bcrypt hash for 'Admin123!' (cost 12) for ultra-fast deterministic seeding
DEFAULT_HASHED_PASSWORD = "$2b$12$LRhd8yojbppB4yLfUANM9OpN9CIIFdksgnN4E6W8PlsDZENLB829W"

def seed_database(db: Session):
    print("Iniciando creación de datos sintéticos y parametrización inicial...")

    # 1. Permisos
    modules = ["users", "employees", "hr_events", "provisioning", "approvals", "audit", "incidents", "reports", "ai"]
    actions = ["read", "write", "execute", "approve", "delete"]
    
    permissions_map = {}
    for mod in modules:
        for act in actions:
            code = f"{mod}:{act}"
            p = db.query(Permission).filter(Permission.code == code).first()
            if not p:
                p = Permission(
                    code=code,
                    module=mod,
                    action=act,
                    description=f"Permite {act} en módulo {mod}"
                )
                db.add(p)
                db.flush()
            permissions_map[code] = p

    # 2. Roles del Sistema
    roles_def = {
        "Superadministrador": ["*"],
        "Administrador IAM": [
            "users:read", "users:write", "employees:read", "employees:write",
            "hr_events:read", "hr_events:write", "provisioning:read", "provisioning:execute",
            "approvals:read", "approvals:approve", "audit:read", "incidents:read", "incidents:write",
            "reports:read", "reports:write", "ai:read", "ai:execute"
        ],
        "Operador TI": [
            "employees:read", "hr_events:read", "provisioning:read", "provisioning:execute",
            "incidents:read", "incidents:write", "reports:read", "ai:read"
        ],
        "Analista RR. HH.": [
            "employees:read", "employees:write", "hr_events:read", "hr_events:write",
            "reports:read"
        ],
        "Aprobador": [
            "approvals:read", "approvals:approve", "employees:read", "hr_events:read"
        ],
        "Auditor": [
            "audit:read", "reports:read", "reports:write", "employees:read", "users:read",
            "provisioning:read", "incidents:read", "ai:read"
        ],
        "Consulta": [
            "employees:read", "hr_events:read", "provisioning:read", "reports:read"
        ]
    }

    roles_map = {}
    for role_name, perms in roles_def.items():
        r = db.query(Role).filter(Role.name == role_name).first()
        if not r:
            r = Role(name=role_name, description=f"Rol de {role_name}", is_system_role=True)
            db.add(r)
            db.flush()
        
        # Assign permissions
        assigned_perms = []
        for pcode in perms:
            if pcode in permissions_map:
                assigned_perms.append(permissions_map[pcode])
        r.permissions = assigned_perms
        roles_map[role_name] = r

    # 3. Usuarios Iniciales
    initial_users = [
        {
            "username": "admin",
            "email": "admin@jml-platform.local",
            "full_name": "Administrador Principal de Seguridad",
            "role": "Superadministrador",
            "department": "Ciberseguridad y Riesgos"
        },
        {
            "username": "iam_admin",
            "email": "iam.admin@jml-platform.local",
            "full_name": "Carlos Mendoza (Admin IAM)",
            "role": "Administrador IAM",
            "department": "Tecnología e Información"
        },
        {
            "username": "operador_ti",
            "email": "operador.ti@jml-platform.local",
            "full_name": "Valeria Rios (Operador TI)",
            "role": "Operador TI",
            "department": "Tecnología e Información"
        },
        {
            "username": "rrhh_user",
            "email": "rrhh.user@jml-platform.local",
            "full_name": "Lucia Fernandez (Analista RRHH)",
            "role": "Analista RR. HH.",
            "department": "Recursos Humanos"
        },
        {
            "username": "aprobador_user",
            "email": "aprobador@jml-platform.local",
            "full_name": "Roberto Gomez (Gerente Aprobador)",
            "role": "Aprobador",
            "department": "Dirección General"
        },
        {
            "username": "auditor_user",
            "email": "auditor@jml-platform.local",
            "full_name": "Sofia Morales (Auditora ISO 27001)",
            "role": "Auditor",
            "department": "Cumplimiento y Auditoría"
        }
    ]

    for u_info in initial_users:
        u = db.query(User).filter(User.username == u_info["username"]).first()
        if not u:
            u = User(
                username=u_info["username"],
                email=u_info["email"],
                full_name=u_info["full_name"],
                hashed_password=DEFAULT_HASHED_PASSWORD,
                is_active=True,
                is_superuser=(u_info["role"] == "Superadministrador"),
                department=u_info["department"]
            )
            u.roles = [roles_map[u_info["role"]]]
            db.add(u)
            db.flush()
            prof = UserProfile(user_id=u.id, job_title=u_info["role"])
            db.add(prof)

    # 4. Departamentos
    depts = [
        {"code": "TI", "name": "Tecnología e Información", "description": "Sistemas, Redes e Infraestructura"},
        {"code": "RRHH", "name": "Recursos Humanos", "description": "Gestión del Talento y Cultura"},
        {"code": "CIBER", "name": "Ciberseguridad y Riesgos", "description": "SOC, IAM y Gobierno de Seguridad"},
        {"code": "FIN", "name": "Finanzas y Contabilidad", "description": "Tesorería, Costos y Finanzas"},
        {"code": "OPS", "name": "Operaciones Comerciales", "description": "Ventas, Soporte y Logística"}
    ]
    dept_map = {}
    for d_data in depts:
        d = db.query(Department).filter(Department.code == d_data["code"]).first()
        if not d:
            d = Department(**d_data)
            db.add(d)
            db.flush()
        dept_map[d_data["code"]] = d

    # 5. Cargos / Posiciones
    positions = [
        {"code": "DEV-SR", "title": "Ingeniero de Software Senior", "dept": "TI"},
        {"code": "SYS-ADMIN", "title": "Administrador de Sistemas Cloud", "dept": "TI"},
        {"code": "SEC-ANALYST", "title": "Analista de Ciberseguridad", "dept": "CIBER"},
        {"code": "HR-ANALYST", "title": "Analista de Nómina y Selección", "dept": "RRHH"},
        {"code": "FIN-ACCOUNTANT", "title": "Contador General", "dept": "FIN"},
        {"code": "OPS-LEAD", "title": "Líder de Operaciones Comerciales", "dept": "OPS"}
    ]
    pos_map = {}
    for p_data in positions:
        pos = db.query(Position).filter(Position.code == p_data["code"]).first()
        if not pos:
            pos = Position(
                code=p_data["code"],
                title=p_data["title"],
                department_id=dept_map[p_data["dept"]].id
            )
            db.add(pos)
            db.flush()
        pos_map[p_data["code"]] = pos

    # 6. Sistemas Conectados IAM
    systems = [
        {"name": "Microsoft Entra ID / M365", "system_type": "ENTRA_ID", "description": "Directorio en la nube y correo corporativo", "is_simulated": True},
        {"name": "Active Directory On-Premises", "system_type": "ACTIVE_DIRECTORY", "description": "Directorio LDAP y autenticación Kerberos de red local", "is_simulated": True},
        {"name": "Google Workspace Enterprise", "system_type": "GOOGLE_WORKSPACE", "description": "Suite colaborativa y Google Drive corporativo", "is_simulated": True}
    ]
    sys_map = {}
    for s_data in systems:
        sys = db.query(ConnectedSystem).filter(ConnectedSystem.name == s_data["name"]).first()
        if not sys:
            sys = ConnectedSystem(**s_data)
            db.add(sys)
            db.flush()
        sys_map[s_data["name"]] = sys

    # 7. Entitlements / Grupos y Licencias
    entitlements_def = [
        {"sys": "Microsoft Entra ID / M365", "name": "Licencia M365 E5", "type": "LICENSE", "risk": "LOW"},
        {"sys": "Microsoft Entra ID / M365", "name": "Grupo SG-Developers-All", "type": "GROUP", "risk": "LOW"},
        {"sys": "Microsoft Entra ID / M365", "name": "Rol Global Administrator (Privilegiado)", "type": "DIRECTORY_ROLE", "risk": "CRITICAL", "req_app": True},
        {"sys": "Active Directory On-Premises", "name": "AD-VPN-Users", "type": "GROUP", "risk": "LOW"},
        {"sys": "Active Directory On-Premises", "name": "AD-Domain-Admins (Privilegiado)", "type": "GROUP", "risk": "CRITICAL", "req_app": True},
        {"sys": "Active Directory On-Premises", "name": "AD-Finance-Sensitive-Share", "type": "GROUP", "risk": "HIGH", "req_app": True},
        {"sys": "Google Workspace Enterprise", "name": "GW-All-Employees", "type": "GROUP", "risk": "LOW"},
        {"sys": "Google Workspace Enterprise", "name": "GW-Security-Team-Auditors", "type": "GROUP", "risk": "MEDIUM"}
    ]
    ent_map = {}
    for ed in entitlements_def:
        e = db.query(Entitlement).filter(Entitlement.name == ed["name"]).first()
        if not e:
            e = Entitlement(
                system_id=sys_map[ed["sys"]].id,
                name=ed["name"],
                entitlement_type=ed["type"],
                risk_level=ed["risk"],
                requires_approval=ed.get("req_app", False)
            )
            db.add(e)
            db.flush()
        ent_map[ed["name"]] = e

    # 8. Políticas RBAC (RoleEntitlementPolicy)
    policies_def = [
        {"pos": "DEV-SR", "ent": "Licencia M365 E5"},
        {"pos": "DEV-SR", "ent": "Grupo SG-Developers-All"},
        {"pos": "DEV-SR", "ent": "AD-VPN-Users"},
        {"pos": "DEV-SR", "ent": "GW-All-Employees"},
        {"pos": "SEC-ANALYST", "ent": "Licencia M365 E5"},
        {"pos": "SEC-ANALYST", "ent": "AD-VPN-Users"},
        {"pos": "SEC-ANALYST", "ent": "GW-Security-Team-Auditors"},
        {"pos": "FIN-ACCOUNTANT", "ent": "Licencia M365 E5"},
        {"pos": "FIN-ACCOUNTANT", "ent": "AD-Finance-Sensitive-Share"},
        {"pos": "HR-ANALYST", "ent": "Licencia M365 E5"},
        {"pos": "HR-ANALYST", "ent": "GW-All-Employees"}
    ]
    for pdef in policies_def:
        existing = db.query(RoleEntitlementPolicy).filter(
            RoleEntitlementPolicy.position_id == pos_map[pdef["pos"]].id,
            RoleEntitlementPolicy.entitlement_id == ent_map[pdef["ent"]].id
        ).first()
        if not existing:
            rep = RoleEntitlementPolicy(
                position_id=pos_map[pdef["pos"]].id,
                entitlement_id=ent_map[pdef["ent"]].id,
                is_mandatory=True
            )
            db.add(rep)

    # 9. Playbooks de Automatización JML
    playbooks = [
        {
            "code": "PB-JOINER-STD",
            "name": "Playbook Estándar de Alta (Joiner)",
            "event_type": "JOINER",
            "version": "1.0.0",
            "description": "Aprovisionamiento coordinado en Entra ID, AD y Google Workspace aplicando RBAC.",
            "requires_approval": False,
            "workflow_definition": {"steps": ["validate_date", "query_rbac", "create_entra", "create_ad", "create_gw", "verify", "notify"]}
        },
        {
            "code": "PB-MOVER-DIFF",
            "name": "Playbook Cambio de Puesto Diferencial (Mover)",
            "event_type": "MOVER",
            "version": "1.0.0",
            "description": "Cálculo delta de privilegios para evitar acumulación de accesos (Principio Mínimo Privilegio).",
            "requires_approval": True,
            "workflow_definition": {"steps": ["get_current", "calc_target", "revoke_obsolete", "grant_new", "verify", "audit"]}
        },
        {
            "code": "PB-LEAVER-FAST",
            "name": "Playbook Baja Rápida y Revocación Total (Leaver)",
            "event_type": "LEAVER",
            "version": "1.0.0",
            "description": "Revocación inmediata de tokens de sesión, suspensión de cuentas y retención de información.",
            "requires_approval": False,
            "workflow_definition": {"steps": ["revoke_sessions", "disable_accounts", "verify_status", "archive_flag", "notify_security"]}
        },
        {
            "code": "PB-RETRY-EXP",
            "name": "Playbook de Resiliencia y Reintentos (Exponential Backoff)",
            "event_type": "RETRY",
            "version": "1.0.0",
            "description": "Aplica políticas de reintento automático con retroceso exponencial ante caídas temporales de APIs de proveedores IAM.",
            "requires_approval": False,
            "workflow_definition": {"steps": ["eval_failure", "calc_backoff", "wait_delay", "retry_fastapi", "escalate_incident_if_exhausted"]}
        },
        {
            "code": "PB-RECON-CRON",
            "name": "Playbook de Conciliación Periódica (Detección de Huérfanas)",
            "event_type": "RECONCILIATION",
            "version": "1.0.0",
            "description": "Auditorías programadas para cotejar identidades activas vs. directorio autoritativo y detectar cuentas zombi o huérfanas.",
            "requires_approval": False,
            "workflow_definition": {"steps": ["cron_trigger", "scan_target_systems", "compare_authoritative_hr", "flag_orphans", "alert_compliance", "audit_log"]}
        },
        {
            "code": "PB-ALERT-SOC",
            "name": "Playbook de Enrutamiento y Notificación de Alertas",
            "event_type": "SECURITY_ALERT",
            "version": "1.0.0",
            "description": "Clasificación de incidentes por severidad (Crítica, Alta, Media, Baja) y despacho multicanal a CISO, SOC y equipos TI.",
            "requires_approval": False,
            "workflow_definition": {"steps": ["ingest_alert", "classify_severity", "route_switch", "notify_slack", "email_ciso", "log_audit_db"]}
        }
    ]
    for pb in playbooks:
        existing = db.query(Playbook).filter(Playbook.code == pb["code"]).first()
        if not existing:
            p_obj = Playbook(**pb)
            db.add(p_obj)

    # 10. Empleados Sintéticos de Demostración
    demo_employees = [
        {
            "number": "EMP-0101",
            "first_name": "Mateo",
            "last_name": "Navarro",
            "email": "mateo.navarro@corp.local",
            "national_id": "DNI-74892101",
            "dept": "TI",
            "pos": "DEV-SR",
            "status": "ACTIVE"
        },
        {
            "number": "EMP-0102",
            "first_name": "Camila",
            "last_name": "Soto",
            "email": "camila.soto@corp.local",
            "national_id": "DNI-74892102",
            "dept": "CIBER",
            "pos": "SEC-ANALYST",
            "status": "ACTIVE"
        },
        {
            "number": "EMP-0103",
            "first_name": "Andres",
            "last_name": "Paredes",
            "email": "andres.paredes@corp.local",
            "national_id": "DNI-74892103",
            "dept": "FIN",
            "pos": "FIN-ACCOUNTANT",
            "status": "ACTIVE"
        },
        {
            "number": "EMP-0104",
            "first_name": "Elena",
            "last_name": "Vargas",
            "email": "elena.vargas@corp.local",
            "national_id": "DNI-74892104",
            "dept": "TI",
            "pos": "DEV-SR",
            "status": "TERMINATED",  # Para demostrar detección de cuentas zombi / offboarding
            "termination_date": date.today() - timedelta(days=10)
        }
    ]

    for edata in demo_employees:
        emp = db.query(Employee).filter(Employee.email == edata["email"]).first()
        if not emp:
            emp = Employee(
                employee_number=edata["number"],
                first_name=edata["first_name"],
                last_name=edata["last_name"],
                email=edata["email"],
                national_id=edata["national_id"],
                department_id=dept_map[edata["dept"]].id,
                position_id=pos_map[edata["pos"]].id,
                status=edata["status"],
                hire_date=date.today() - timedelta(days=120),
                termination_date=edata.get("termination_date")
            )
            db.add(emp)
            db.flush()

            # Provision initial accounts for active ones
            for s_name, s_obj in sys_map.items():
                acc = Account(
                    employee_id=emp.id,
                    system_id=s_obj.id,
                    account_identifier=emp.email,
                    status="ACTIVE" if emp.status == "ACTIVE" else "SUSPENDED"
                )
                db.add(acc)
                db.flush()

                # Assign standard entitlement
                if s_name == "Microsoft Entra ID / M365":
                    ae = AccountEntitlement(
                        account_id=acc.id,
                        entitlement_id=ent_map["Licencia M365 E5"].id,
                        status="ACTIVE"
                    )
                    db.add(ae)

    # 11. Crear cuenta huérfana sintética para comprobación de auditoría
    orphan_acc = db.query(Account).filter(Account.account_identifier == "consultor.externo.antiguo@corp.local").first()
    if not orphan_acc:
        orphan_acc = Account(
            employee_id=None,  # Orphan!
            system_id=sys_map["Active Directory On-Premises"].id,
            account_identifier="consultor.externo.antiguo@corp.local",
            status="ACTIVE"
        )
        db.add(orphan_acc)

    # 12. Incidente de seguridad inicial para demostración
    inc = db.query(SecurityIncident).filter(SecurityIncident.incident_number == "INC-DEMO-001").first()
    if not inc:
        inc = SecurityIncident(
            incident_number="INC-DEMO-001",
            title="Detección de Cuenta Huérfana en Directorio Local",
            description="La conciliación periódica detectó la cuenta consultor.externo.antiguo@corp.local sin empleado registrado.",
            severity="MEDIUM",
            status="OPEN",
            affected_system="Active Directory On-Premises"
        )
        db.add(inc)

    db.commit()
    print("Datos sintéticos y parametrización inicial completados con éxito.")

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database(db)
    db.close()

