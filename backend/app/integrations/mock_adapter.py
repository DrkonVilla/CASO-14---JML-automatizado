from typing import Dict, Any, List, Optional
from datetime import datetime
from app.integrations.base import IAMAdapter
from app.utils.logger import logger

class MockIAMAdapter(IAMAdapter):
    """
    Deterministic simulated IAM provider supporting Entra ID, AD, and Google Workspace semantics.
    Enables zero-dependency, automated end-to-end testing with state tracking.
    """
    def __init__(self, system_name: str = "Mock System"):
        self.system_name = system_name
        self.accounts: Dict[str, Dict[str, Any]] = {}
        self.should_fail: bool = False
        self.failure_reason: str = "Simulated connection timeout"

    def _sync_from_db(self, account_identifier: str) -> Optional[Dict[str, Any]]:
        """Recupera el estado persistido de la cuenta desde PostgreSQL si la memoria del mock está vacía."""
        try:
            from app.database import SessionLocal
            from app.models.provisioning import Account, ConnectedSystem
            db = SessionLocal()
            try:
                system = db.query(ConnectedSystem).filter(ConnectedSystem.name == self.system_name).first()
                query = db.query(Account).filter(Account.account_identifier == account_identifier)
                if system:
                    query = query.filter(Account.system_id == system.id)
                acc = query.first()
                if acc:
                    active_groups = [
                        ae.entitlement.name for ae in acc.entitlements 
                        if ae.status == "ACTIVE" and ae.entitlement
                    ]
                    record = {
                        "account_identifier": account_identifier,
                        "status": acc.status,
                        "first_name": acc.employee.first_name if acc.employee else "",
                        "last_name": acc.employee.last_name if acc.employee else "",
                        "department": acc.employee.department.name if (acc.employee and acc.employee.department) else "",
                        "groups": active_groups,
                        "created_at": acc.created_at.isoformat() if acc.created_at else datetime.utcnow().isoformat(),
                        "sessions_active": (acc.status == "ACTIVE")
                    }
                    self.accounts[account_identifier] = record
                    return record
            finally:
                db.close()
        except Exception as e:
            logger.warning(f"[{self.system_name}] No se pudo sincronizar mock desde DB para {account_identifier}: {e}")
        return None

    def create_account(self, employee_data: Dict[str, Any]) -> Dict[str, Any]:
        if self.should_fail:
            raise RuntimeError(f"[{self.system_name}] Provisioning error: {self.failure_reason}")
        
        email = employee_data.get("email")
        if not email:
            raise ValueError("Email is mandatory for account creation")
            
        account_record = {
            "account_identifier": email,
            "status": "ACTIVE",
            "first_name": employee_data.get("first_name", ""),
            "last_name": employee_data.get("last_name", ""),
            "department": employee_data.get("department", ""),
            "groups": list(employee_data.get("initial_groups", [])),
            "created_at": datetime.utcnow().isoformat(),
            "sessions_active": True
        }
        self.accounts[email] = account_record
        logger.info(f"[{self.system_name}] Account created successfully: {email}")
        return {
            "status": "SUCCESS",
            "account_identifier": email,
            "provider_id": f"EXT-{abs(hash(email)) % 10000000}",
            "details": account_record
        }

    def disable_account(self, account_identifier: str) -> Dict[str, Any]:
        if self.should_fail:
            raise RuntimeError(f"[{self.system_name}] De-provisioning error: {self.failure_reason}")
            
        account = self.accounts.get(account_identifier) or self._sync_from_db(account_identifier)
        if not account:
            # If account wasn't in mock memory or DB, register it as disabled to simulate existing cloud account
            account = {
                "account_identifier": account_identifier,
                "status": "SUSPENDED",
                "groups": [],
                "created_at": datetime.utcnow().isoformat(),
                "sessions_active": False
            }
            self.accounts[account_identifier] = account
        else:
            account["status"] = "SUSPENDED"
            account["sessions_active"] = False

        logger.info(f"[{self.system_name}] Account disabled successfully: {account_identifier}")
        return {
            "status": "SUCCESS",
            "account_identifier": account_identifier,
            "account_status": "SUSPENDED",
            "message": "Account has been suspended and login blocked"
        }

    def revoke_sessions(self, account_identifier: str) -> Dict[str, Any]:
        account = self.accounts.get(account_identifier) or self._sync_from_db(account_identifier)
        if account:
            account["sessions_active"] = False
        logger.info(f"[{self.system_name}] Refresh tokens and sessions revoked: {account_identifier}")
        return {
            "status": "SUCCESS",
            "account_identifier": account_identifier,
            "sessions_revoked": True,
            "timestamp": datetime.utcnow().isoformat()
        }

    def assign_entitlement(self, account_identifier: str, entitlement_name: str) -> Dict[str, Any]:
        account = self.accounts.get(account_identifier) or self._sync_from_db(account_identifier)
        if not account:
            self.create_account({"email": account_identifier})
            account = self.accounts[account_identifier]
            
        if entitlement_name not in account["groups"]:
            account["groups"].append(entitlement_name)
            
        logger.info(f"[{self.system_name}] Entitlement '{entitlement_name}' assigned to {account_identifier}")
        return {
            "status": "SUCCESS",
            "account_identifier": account_identifier,
            "entitlement": entitlement_name,
            "current_entitlements": account["groups"]
        }

    def revoke_entitlement(self, account_identifier: str, entitlement_name: str) -> Dict[str, Any]:
        account = self.accounts.get(account_identifier) or self._sync_from_db(account_identifier)
        if account and entitlement_name in account["groups"]:
            account["groups"].remove(entitlement_name)
            
        logger.info(f"[{self.system_name}] Entitlement '{entitlement_name}' revoked from {account_identifier}")
        return {
            "status": "SUCCESS",
            "account_identifier": account_identifier,
            "entitlement": entitlement_name,
            "current_entitlements": account.get("groups", []) if account else []
        }

    def verify_account_status(self, account_identifier: str) -> Dict[str, Any]:
        account = self.accounts.get(account_identifier) or self._sync_from_db(account_identifier)
        if not account:
            return {"exists": False, "status": "UNKNOWN"}
        return {
            "exists": True,
            "status": account["status"],
            "groups": account.get("groups", []),
            "sessions_active": account.get("sessions_active", False)
        }

    def reconcile_accounts(self) -> List[Dict[str, Any]]:
        return list(self.accounts.values())

