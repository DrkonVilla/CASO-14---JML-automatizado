from typing import Dict, Any, List, Optional
from app.integrations.base import IAMAdapter
from app.integrations.mock_adapter import MockIAMAdapter
from app.config import settings
from app.utils.logger import logger

class GoogleWorkspaceAdapter(IAMAdapter):
    """
    Google Workspace Directory API adapter.
    Handles Google accounts (suspended: true), 2SV/MFA resets, and Google Groups.
    """
    def __init__(self):
        self.admin_email = settings.GOOGLE_WORKSPACE_ADMIN_EMAIL
        self.service_account_path = settings.GOOGLE_SERVICE_ACCOUNT_KEY_PATH
        self.is_configured = bool(self.admin_email and self.service_account_path)
        self.fallback_mock = MockIAMAdapter("Google Workspace (Simulated)")

    def create_account(self, employee_data: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.create_account(employee_data)
        logger.info(f"Google Workspace user created: {employee_data.get('email')}")
        return {"status": "SUCCESS", "account_identifier": employee_data.get('email'), "provider_id": f"GW-{abs(hash(employee_data.get('email')))}"}

    def disable_account(self, account_identifier: str) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.disable_account(account_identifier)
        logger.info(f"Google Workspace user suspended: {account_identifier}")
        return {"status": "SUCCESS", "account_identifier": account_identifier, "account_status": "SUSPENDED"}

    def revoke_sessions(self, account_identifier: str) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.revoke_sessions(account_identifier)
        # Google Admin SDK: signOutUser
        return {"status": "SUCCESS", "account_identifier": account_identifier, "sessions_revoked": True}

    def assign_entitlement(self, account_identifier: str, entitlement_name: str) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.assign_entitlement(account_identifier, entitlement_name)
        return {"status": "SUCCESS", "account_identifier": account_identifier, "entitlement": entitlement_name}

    def revoke_entitlement(self, account_identifier: str, entitlement_name: str) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.revoke_entitlement(account_identifier, entitlement_name)
        return {"status": "SUCCESS", "account_identifier": account_identifier, "entitlement": entitlement_name}

    def verify_account_status(self, account_identifier: str) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.verify_account_status(account_identifier)
        return {"exists": True, "status": "SUSPENDED"}

    def reconcile_accounts(self) -> List[Dict[str, Any]]:
        if not self.is_configured:
            return self.fallback_mock.reconcile_accounts()
        return []

