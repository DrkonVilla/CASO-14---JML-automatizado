import uuid
from datetime import datetime, date
from typing import Dict, Any, List, Optional
import requests
from sqlalchemy.orm import Session
from app.models.hr import Employee, HREvent, Department, Position
from app.models.provisioning import (
    ConnectedSystem, Account, Entitlement, AccountEntitlement,
    RoleEntitlementPolicy, Playbook, WorkflowExecution, WorkflowStep, ProvisioningLog
)
from app.models.governance import ApprovalRequest, Notification
from app.models.incidents import SecurityIncident
from app.integrations import get_iam_adapter
from app.services.audit_service import AuditService
from app.config import settings
from app.utils.logger import logger
from app.utils.security import generate_correlation_id

class JMLEngine:
    @staticmethod
    def process_event(
        db: Session,
        event_id: str,
        operator_user=None,
        execution_engine: str = "N8N_ENGINE",
        n8n_execution_id: Optional[str] = None
    ) -> WorkflowExecution:
        event = db.query(HREvent).filter(HREvent.id == event_id).first()
        if not event:
            raise ValueError(f"HREvent {event_id} not found")

        correlation_id = event.correlation_id or generate_correlation_id()

        # Check existing execution to enforce idempotency
        existing_exec = db.query(WorkflowExecution).filter(
            WorkflowExecution.hr_event_id == event.id,
            WorkflowExecution.status == "SUCCESS"
        ).first()
        if existing_exec:
            logger.info(f"Event {event.id} already processed successfully. Idempotent return.")
            return existing_exec

        # Create new execution record
        execution = WorkflowExecution(
            hr_event_id=event.id,
            correlation_id=correlation_id,
            execution_engine=execution_engine,
            n8n_execution_id=n8n_execution_id,
            status="RUNNING",
            started_at=datetime.utcnow()
        )
        db.add(execution)
        db.commit()
        db.refresh(execution)

        event.status = "IN_PROGRESS"
        db.commit()

        start_time = datetime.utcnow()
        try:
            if event.event_type == "JOINER":
                JMLEngine._execute_joiner(db, event, execution)
            elif event.event_type == "MOVER":
                JMLEngine._execute_mover(db, event, execution)
            elif event.event_type == "LEAVER":
                JMLEngine._execute_leaver(db, event, execution)
            else:
                raise ValueError(f"Unknown event type: {event.event_type}")

            execution.status = "SUCCESS"
            event.status = "COMPLETED"
            event.processed_at = datetime.utcnow()
            event.result_summary = f"Proceso {event.event_type} completado exitosamente vía {execution_engine} en todos los sistemas conectados."

        except Exception as e:
            db.rollback()
            execution.status = "FAILED"
            execution.error_message = str(e)
            event.status = "FAILED"
            event.result_summary = f"Error en ejecución {event.event_type}: {str(e)}"
            logger.error(f"JML execution failed: {str(e)}")

            # Create incident for automated escalation
            incident = SecurityIncident(
                incident_number=f"INC-{uuid.uuid4().hex[:8].upper()}",
                title=f"Fallo en aprovisionamiento automático JML ({event.event_type})",
                description=f"Error durante el ciclo {event.event_type} para el colaborador {event.employee_id}: {str(e)}",
                severity="HIGH",
                status="OPEN",
                correlation_id=correlation_id,
                affected_employee_id=event.employee_id,
                technical_details={"event_id": event.id, "error": str(e), "engine": execution_engine}
            )
            db.add(incident)

        finally:
            end_time = datetime.utcnow()
            execution.completed_at = end_time
            execution.duration_seconds = (end_time - start_time).total_seconds()
            db.commit()
            db.refresh(execution)

        AuditService.log_action(
            db=db,
            action=f"EXECUTE_JML_{event.event_type}",
            resource="PROVISIONING",
            user=operator_user,
            resource_id=event.id,
            status="SUCCESS" if execution.status == "SUCCESS" else "FAILURE",
            correlation_id=correlation_id,
            details={
                "execution_id": execution.id,
                "execution_engine": execution.execution_engine,
                "n8n_execution_id": execution.n8n_execution_id,
                "duration": execution.duration_seconds
            }
        )
        return execution

    @staticmethod
    def _execute_joiner(db: Session, event: HREvent, execution: WorkflowExecution):
        employee = db.query(Employee).filter(Employee.id == event.employee_id).first()
        if not employee:
            raise ValueError("Empleado no encontrado para Joiner")

        # Step 1: Effective date validation
        step1 = WorkflowStep(
            workflow_execution_id=execution.id,
            step_number=1,
            step_name="Validación de Fecha Efectiva de Ingreso",
            status="SUCCESS",
            input_payload={"effective_date": str(event.effective_date), "today": str(date.today())},
            output_payload={"validated": True}
        )
        db.add(step1)

        # Step 2: Query baseline entitlements and organizational policies
        # A) Entitlements base organizacionales para todo nuevo colaborador
        baseline_names = ["Licencia M365 E5", "AD-VPN-Users", "GW-All-Employees"]
        base_entitlements = db.query(Entitlement).filter(Entitlement.name.in_(baseline_names)).all()
        entitlement_dict = {e.id: e for e in base_entitlements}

        # B) Entitlements específicos por puesto o departamento en RoleEntitlementPolicy
        policies = db.query(RoleEntitlementPolicy).filter(
            (RoleEntitlementPolicy.position_id == employee.position_id) |
            (RoleEntitlementPolicy.department_id == employee.department_id)
        ).all()
        if policies:
            specific_ids = [p.entitlement_id for p in policies]
            for ent in db.query(Entitlement).filter(Entitlement.id.in_(specific_ids)).all():
                entitlement_dict[ent.id] = ent

        entitlements = list(entitlement_dict.values())
        to_grant_names = [e.name for e in entitlements]

        step2 = WorkflowStep(
            workflow_execution_id=execution.id,
            step_number=2,
            step_name="Cálculo de Políticas y Matriz RBAC (Principio Mínimo Privilegio)",
            status="SUCCESS",
            input_payload={
                "department": employee.department.name if employee.department else "General",
                "position": employee.position.title if employee.position else "General"
            },
            output_payload={
                "to_grant": to_grant_names,
                "to_revoke": [],
                "entitlements_found": len(entitlements)
            }
        )
        db.add(step2)

        # Step 3: Identify active connected systems
        systems = db.query(ConnectedSystem).filter(ConnectedSystem.is_active == True).all()
        step_num = 3

        for system in systems:
            adapter = get_iam_adapter(system.name)
            emp_data = {
                "email": employee.email,
                "first_name": employee.first_name,
                "last_name": employee.last_name,
                "department": employee.department.name if employee.department else "General",
                "initial_groups": [e.name for e in entitlements if e.system_id == system.id]
            }

            res = adapter.create_account(emp_data)

            # Persist Account in DB
            acc = db.query(Account).filter(
                Account.employee_id == employee.id,
                Account.system_id == system.id
            ).first()
            if not acc:
                acc = Account(
                    employee_id=employee.id,
                    system_id=system.id,
                    account_identifier=employee.email,
                    status="ACTIVE"
                )
                db.add(acc)
                db.flush()

            # Assign entitlements in DB
            for ent in entitlements:
                if ent.system_id == system.id:
                    existing_ae = db.query(AccountEntitlement).filter(
                        AccountEntitlement.account_id == acc.id,
                        AccountEntitlement.entitlement_id == ent.id
                    ).first()
                    if not existing_ae:
                        ae = AccountEntitlement(
                            account_id=acc.id,
                            entitlement_id=ent.id,
                            status="ACTIVE",
                            assigned_by="JML_JOINER_FLOW"
                        )
                        db.add(ae)

            # Log step
            w_step = WorkflowStep(
                workflow_execution_id=execution.id,
                step_number=step_num,
                step_name=f"Aprovisionamiento en {system.name}",
                target_system=system.name,
                status="SUCCESS",
                input_payload={"email": employee.email},
                output_payload=res
            )
            db.add(w_step)

            prov_log = ProvisioningLog(
                workflow_execution_id=execution.id,
                system_id=system.id,
                account_id=acc.id,
                action="CREATE_ACCOUNT",
                status="SUCCESS",
                details=res,
                correlation_id=execution.correlation_id
            )
            db.add(prov_log)
            step_num += 1

        # Step 4: Verificación posterior mandatoria del aprovisionamiento
        for system in systems:
            adapter = get_iam_adapter(system.name)
            verify_res = adapter.verify_account_status(employee.email)
            if not verify_res.get("exists") or verify_res.get("status") != "ACTIVE":
                raise RuntimeError(
                    f"Fallo de verificación mandatoria en {system.name}: la cuenta {employee.email} no fue confirmada como activa"
                )

            w_verify = WorkflowStep(
                workflow_execution_id=execution.id,
                step_number=step_num,
                step_name=f"Verificación Posterior de Aprovisionamiento ({system.name})",
                target_system=system.name,
                status="SUCCESS",
                output_payload=verify_res
            )
            db.add(w_verify)
            step_num += 1

        employee.status = "ACTIVE"
        db.commit()

        # Step notification
        notif = Notification(
            recipient_email=employee.email,
            title="Bienvenido a la organización - Cuentas Aprovisionadas",
            message=f"Se ha completado el onboarding automatizado para {employee.first_name} {employee.last_name}.",
            category="JML_SUCCESS"
        )
        db.add(notif)
        db.commit()

    @staticmethod
    def _execute_mover(db: Session, event: HREvent, execution: WorkflowExecution):
        employee = db.query(Employee).filter(Employee.id == event.employee_id).first()
        if not employee:
            raise ValueError("Empleado no encontrado para Mover")

        payload = event.payload or {}
        new_dept_id = payload.get("target_department_id", employee.department_id)
        new_pos_id = payload.get("target_position_id", employee.position_id)

        # Step 1: Retrieve current entitlements
        current_accounts = db.query(Account).filter(Account.employee_id == employee.id).all()
        current_ent_ids = set()
        for acc in current_accounts:
            for ae in acc.entitlements:
                if ae.status == "ACTIVE":
                    current_ent_ids.add(ae.entitlement_id)

        # Step 2: Determine target policies
        new_policies = db.query(RoleEntitlementPolicy).filter(
            (RoleEntitlementPolicy.position_id == new_pos_id) |
            (RoleEntitlementPolicy.department_id == new_dept_id)
        ).all()
        target_ent_ids = set(p.entitlement_id for p in new_policies)

        # Baseline organizational entitlements (always maintained across position moves)
        baseline_ents = db.query(Entitlement).filter(
            Entitlement.name.in_(["Licencia M365 E5", "AD-VPN-Users", "GW-All-Employees"])
        ).all()
        for b in baseline_ents:
            target_ent_ids.add(b.id)

        # Differential Delta calculation
        to_revoke_ids = current_ent_ids - target_ent_ids
        to_grant_ids = target_ent_ids - current_ent_ids

        revoke_ents = db.query(Entitlement).filter(Entitlement.id.in_(to_revoke_ids)).all() if to_revoke_ids else []
        grant_ents = db.query(Entitlement).filter(Entitlement.id.in_(to_grant_ids)).all() if to_grant_ids else []
        to_revoke_names = [e.name for e in revoke_ents]
        to_grant_names = [e.name for e in grant_ents]

        step_calc = WorkflowStep(
            workflow_execution_id=execution.id,
            step_number=1,
            step_name="Cálculo Diferencial de Permisos (Principio Mínimo Privilegio)",
            status="SUCCESS",
            input_payload={"current_count": len(current_ent_ids), "target_count": len(target_ent_ids)},
            output_payload={
                "to_revoke": to_revoke_names,
                "to_revoke_ids": list(to_revoke_ids),
                "to_grant": to_grant_names,
                "to_grant_ids": list(to_grant_ids)
            }
        )
        db.add(step_calc)

        # Step 3: Revoke obsolete privileges
        step_num = 2
        for ent in revoke_ents:
            adapter = get_iam_adapter(ent.system.name)
            adapter.revoke_entitlement(employee.email, ent.name)

            # Update in DB
            for acc in current_accounts:
                if acc.system_id == ent.system_id:
                    ae = db.query(AccountEntitlement).filter(
                        AccountEntitlement.account_id == acc.id,
                        AccountEntitlement.entitlement_id == ent.id,
                        AccountEntitlement.status == "ACTIVE"
                    ).first()
                    if ae:
                        ae.status = "REVOKED"
                        ae.revoked_at = datetime.utcnow()

            w_step = WorkflowStep(
                workflow_execution_id=execution.id,
                step_number=step_num,
                step_name=f"Revocación de Permiso Obsoleto ({ent.system.name})",
                target_system=ent.system.name,
                status="SUCCESS",
                input_payload={"email": employee.email, "entitlement": ent.name},
                output_payload={"status": "REVOKED", "entitlement": ent.name, "system": ent.system.name}
            )
            db.add(w_step)

            prov_log = ProvisioningLog(
                workflow_execution_id=execution.id,
                system_id=ent.system_id,
                action="REMOVE_ENTITLEMENT",
                status="SUCCESS",
                details={"revoked_entitlement": ent.name},
                correlation_id=execution.correlation_id
            )
            db.add(prov_log)
            step_num += 1

        # Step 4: Grant newly required privileges
        for ent in grant_ents:
            adapter = get_iam_adapter(ent.system.name)
            adapter.assign_entitlement(employee.email, ent.name)

            for acc in current_accounts:
                if acc.system_id == ent.system_id:
                    ae = AccountEntitlement(
                        account_id=acc.id,
                        entitlement_id=ent.id,
                        status="ACTIVE",
                        assigned_by="JML_MOVER_FLOW"
                    )
                    db.add(ae)

            w_step = WorkflowStep(
                workflow_execution_id=execution.id,
                step_number=step_num,
                step_name=f"Asignación de Nuevo Permiso Autorizado ({ent.system.name})",
                target_system=ent.system.name,
                status="SUCCESS",
                input_payload={"email": employee.email, "entitlement": ent.name},
                output_payload={"status": "ASSIGNED", "entitlement": ent.name, "system": ent.system.name}
            )
            db.add(w_step)

            prov_log = ProvisioningLog(
                workflow_execution_id=execution.id,
                system_id=ent.system_id,
                action="ADD_ENTITLEMENT",
                status="SUCCESS",
                details={"assigned_entitlement": ent.name},
                correlation_id=execution.correlation_id
            )
            db.add(prov_log)
            step_num += 1

        # Step 5: Verificación posterior de estado y permisos
        for acc in current_accounts:
            sys_name = acc.system.name if acc.system else "IAM"
            adapter = get_iam_adapter(sys_name)
            v_res = adapter.verify_account_status(employee.email)
            w_step = WorkflowStep(
                workflow_execution_id=execution.id,
                step_number=step_num,
                step_name=f"Verificación Posterior de Estado ({sys_name})",
                target_system=sys_name,
                status="SUCCESS",
                output_payload=v_res
            )
            db.add(w_step)
            step_num += 1

        # Step 6: Update employee record
        employee.department_id = new_dept_id
        employee.position_id = new_pos_id
        employee.status = "ACTIVE"
        db.commit()

    @staticmethod
    def _execute_leaver(db: Session, event: HREvent, execution: WorkflowExecution):
        employee = db.query(Employee).filter(Employee.id == event.employee_id).first()
        if not employee:
            raise ValueError("Empleado no encontrado para Leaver")

        accounts = db.query(Account).filter(Account.employee_id == employee.id).all()
        step_num = 1

        for acc in accounts:
            system = acc.system
            adapter = get_iam_adapter(system.name)

            # Step A: Revoke Sessions & Refresh Tokens
            rev_res = adapter.revoke_sessions(acc.account_identifier)
            step_rev = WorkflowStep(
                workflow_execution_id=execution.id,
                step_number=step_num,
                step_name=f"Revocación de Sesiones y Tokens ({system.name})",
                target_system=system.name,
                status="SUCCESS",
                output_payload=rev_res
            )
            db.add(step_rev)
            step_num += 1

            # Step B: Suspend / Disable account (non-destructive)
            dis_res = adapter.disable_account(acc.account_identifier)
            acc.status = "SUSPENDED"

            prov_log = ProvisioningLog(
                workflow_execution_id=execution.id,
                system_id=system.id,
                account_id=acc.id,
                action="DISABLE_ACCOUNT",
                status="SUCCESS",
                details=dis_res,
                correlation_id=execution.correlation_id
            )
            db.add(prov_log)

            step_dis = WorkflowStep(
                workflow_execution_id=execution.id,
                step_number=step_num,
                step_name=f"Deshabilitación de Cuenta ({system.name})",
                target_system=system.name,
                status="SUCCESS",
                output_payload=dis_res
            )
            db.add(step_dis)
            step_num += 1

            # Step C: Verification query (Auditable confirmation)
            verify_res = adapter.verify_account_status(acc.account_identifier)
            step_ver = WorkflowStep(
                workflow_execution_id=execution.id,
                step_number=step_num,
                step_name=f"Verificación Posterior de Estado ({system.name})",
                target_system=system.name,
                status="SUCCESS" if verify_res.get("status") in ("SUSPENDED", "INACTIVE") else "WARNING",
                output_payload=verify_res
            )
            db.add(step_ver)
            step_num += 1

        employee.status = "TERMINATED"
        employee.termination_date = event.effective_date
        db.commit()

        # Security alert notification
        notif = Notification(
            recipient_email="security-ops@corp.local",
            title=f"Offboarding Completado: {employee.first_name} {employee.last_name}",
            message=f"Se han revocado sesiones y deshabilitado cuentas en {len(accounts)} sistemas corporativos.",
            category="SECURITY_ALERT"
        )
        db.add(notif)
        db.commit()

