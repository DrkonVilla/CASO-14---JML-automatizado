from datetime import datetime
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.provisioning import Account, ConnectedSystem, AccountEntitlement, RoleEntitlementPolicy
from app.models.hr import Employee
from app.models.incidents import SecurityIncident
from app.services.audit_service import AuditService
from app.integrations import get_iam_adapter
from app.utils.logger import logger
import uuid

class ReconciliationService:
    @staticmethod
    def run_reconciliation(db: Session, operator_user=None) -> Dict[str, Any]:
        """
        Runs account reconciliation across all connected systems and internal database.
        Identifies orphan accounts, zombie accounts (terminated employees with active accounts),
        and residual access entitlements.
        """
        orphans = []
        zombies = []
        residual_access = []

        all_accounts = db.query(Account).all()
        for acc in all_accounts:
            # 1. Orphan Check: Account without associated employee
            if not acc.employee_id:
                orphans.append({
                    "account_id": acc.id,
                    "account_identifier": acc.account_identifier,
                    "system_name": acc.system.name if acc.system else "Unknown",
                    "reason": "Cuenta sin colaborador asignado en base de datos"
                })
                continue

            # 2. Zombie Check: Active account linked to terminated employee
            if acc.employee and acc.employee.status == "TERMINATED" and acc.status == "ACTIVE":
                zombies.append({
                    "account_id": acc.id,
                    "account_identifier": acc.account_identifier,
                    "employee_name": f"{acc.employee.first_name} {acc.employee.last_name}",
                    "termination_date": str(acc.employee.termination_date),
                    "system_name": acc.system.name,
                    "reason": "Colaborador desvinculado pero la cuenta continúa activa"
                })

            # 3. Residual Access Check: Active entitlements not in role policy
            if acc.employee and acc.employee.status == "ACTIVE":
                authorized_policies = db.query(RoleEntitlementPolicy).filter(
                    (RoleEntitlementPolicy.position_id == acc.employee.position_id) |
                    (RoleEntitlementPolicy.department_id == acc.employee.department_id)
                ).all()
                authorized_ent_ids = {p.entitlement_id for p in authorized_policies}

                for ae in acc.entitlements:
                    if ae.status == "ACTIVE" and ae.entitlement_id not in authorized_ent_ids:
                        residual_access.append({
                            "account_id": acc.id,
                            "account_identifier": acc.account_identifier,
                            "employee_name": f"{acc.employee.first_name} {acc.employee.last_name}",
                            "entitlement_name": ae.entitlement.name if ae.entitlement else "Unknown",
                            "risk_level": ae.entitlement.risk_level if ae.entitlement else "MEDIUM",
                            "reason": "Permiso no contemplado en el perfil de puesto actual (privilegio residual)"
                        })

            # Update reconciliation timestamp
            acc.last_reconciliation_date = datetime.utcnow()

        db.commit()

        # If any zombie accounts found, create high-severity security incidents
        for z in zombies:
            existing_inc = db.query(SecurityIncident).filter(
                SecurityIncident.title.like(f"%Cuenta zombi: {z['account_identifier']}%"),
                SecurityIncident.status.in_(["OPEN", "IN_TRIAGE"])
            ).first()
            if not existing_inc:
                inc = SecurityIncident(
                    incident_number=f"INC-{uuid.uuid4().hex[:8].upper()}",
                    title=f"Alerta Crítica - Cuenta zombi: {z['account_identifier']}",
                    description=f"Se detectó cuenta activa en {z['system_name']} para colaborador desvinculado ({z['employee_name']}).",
                    severity="CRITICAL",
                    status="OPEN",
                    technical_details=z
                )
                db.add(inc)
        db.commit()

        summary = {
            "timestamp": datetime.utcnow().isoformat(),
            "total_accounts_audited": len(all_accounts),
            "orphan_accounts_count": len(orphans),
            "zombie_accounts_count": len(zombies),
            "residual_access_count": len(residual_access),
            "orphans": orphans,
            "zombies": zombies,
            "residual_access": residual_access
        }

        AuditService.log_action(
            db=db,
            action="RUN_RECONCILIATION",
            resource="GOVERNANCE",
            user=operator_user,
            status="SUCCESS",
            details={
                "orphans": len(orphans),
                "zombies": len(zombies),
                "residual_access": len(residual_access)
            }
        )

        return summary

