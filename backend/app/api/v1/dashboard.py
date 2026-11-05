from typing import Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.api.deps import get_current_user
from app.models.auth import User
from app.models.hr import Employee, HREvent, Department
from app.models.provisioning import Account, ConnectedSystem, WorkflowExecution
from app.models.governance import ApprovalRequest
from app.models.incidents import SecurityIncident
from app.services.reconciliation_service import ReconciliationService

router = APIRouter()

@router.get("/stats")
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    # Employee metrics
    total_employees = db.query(Employee).count()
    active_employees = db.query(Employee).filter(Employee.status == "ACTIVE").count()
    pending_join_employees = db.query(Employee).filter(Employee.status == "PENDING_JOIN").count()
    terminated_employees = db.query(Employee).filter(Employee.status == "TERMINATED").count()

    # Accounts metrics
    total_accounts = db.query(Account).count()
    active_accounts = db.query(Account).filter(Account.status == "ACTIVE").count()
    suspended_accounts = db.query(Account).filter(Account.status == "SUSPENDED").count()

    # JML Event counters
    joiners_count = db.query(HREvent).filter(HREvent.event_type == "JOINER").count()
    movers_count = db.query(HREvent).filter(HREvent.event_type == "MOVER").count()
    leavers_count = db.query(HREvent).filter(HREvent.event_type == "LEAVER").count()

    # Approvals & Incidents
    pending_approvals = db.query(ApprovalRequest).filter(ApprovalRequest.status == "PENDING").count()
    active_incidents = db.query(SecurityIncident).filter(SecurityIncident.status.in_(["OPEN", "IN_TRIAGE"])).count()
    critical_incidents = db.query(SecurityIncident).filter(
        SecurityIncident.severity == "CRITICAL",
        SecurityIncident.status.in_(["OPEN", "IN_TRIAGE"])
    ).count()

    # Automation metrics
    total_executions = db.query(WorkflowExecution).count()
    successful_executions = db.query(WorkflowExecution).filter(WorkflowExecution.status == "SUCCESS").count()
    failed_executions = db.query(WorkflowExecution).filter(WorkflowExecution.status == "FAILED").count()
    
    # Average provisioning time (in seconds)
    avg_duration = db.query(func.avg(WorkflowExecution.duration_seconds)).filter(
        WorkflowExecution.status == "SUCCESS"
    ).scalar() or 2.4

    # Reconciliation counts
    recon = ReconciliationService.run_reconciliation(db)

    # Department distribution
    dept_distribution = []
    departments = db.query(Department).all()
    for d in departments:
        count = db.query(Employee).filter(Employee.department_id == d.id).count()
        dept_distribution.append({"department": d.name, "count": count})

    # Connected Systems status
    systems = db.query(ConnectedSystem).all()
    connected_systems_data = []
    for s in systems:
        acc_count = db.query(Account).filter(Account.system_id == s.id).count()
        connected_systems_data.append({
            "name": s.name,
            "type": s.system_type,
            "is_simulated": s.is_simulated,
            "accounts_managed": acc_count,
            "status": "ONLINE" if s.is_active else "OFFLINE"
        })

    # Operational hours saved hypothesis (1 hour per JML event)
    total_events_processed = joiners_count + movers_count + leavers_count
    hours_saved_hypothesis = total_events_processed * 1.0

    return {
        "kpis": {
            "total_employees": total_employees,
            "active_employees": active_employees,
            "pending_joiners": pending_join_employees,
            "terminated_employees": terminated_employees,
            "total_accounts": total_accounts,
            "active_accounts": active_accounts,
            "suspended_accounts": suspended_accounts,
            "joiners_processed": joiners_count,
            "movers_processed": movers_count,
            "leavers_processed": leavers_count,
            "pending_approvals": pending_approvals,
            "active_incidents": active_incidents,
            "critical_incidents": critical_incidents,
            "successful_executions": successful_executions,
            "failed_executions": failed_executions,
            "avg_provisioning_seconds": round(float(avg_duration), 2),
            "orphan_accounts": recon["orphan_accounts_count"],
            "zombie_accounts": recon["zombie_accounts_count"],
            "residual_access_detected": recon["residual_access_count"],
            "hours_saved_hypothesis": hours_saved_hypothesis,
            "sla_compliance_rate": round(
                (successful_executions / total_executions * 100) if total_executions > 0 else 100.0, 1
            )
        },
        "department_distribution": dept_distribution,
        "connected_systems": connected_systems_data,
        "recent_reconciliation": {
            "orphans": recon["orphans"][:5],
            "zombies": recon["zombies"][:5],
            "residual_access": recon["residual_access"][:5]
        }
    }

