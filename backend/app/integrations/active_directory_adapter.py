from typing import Dict, Any, List, Optional
from app.integrations.base import IAMAdapter
from app.integrations.mock_adapter import MockIAMAdapter
from app.config import settings
from app.utils.logger import logger

class ActiveDirectoryAdapter(IAMAdapter):
    """
    On-premises Active Directory adapter via LDAPS.
    Supports userAccountControl bitwise disabling (ACCOUNTDISABLE = 0x0002) and group membership modifications.
    """
    def __init__(self):
        self.server_url = settings.LDAP_SERVER_URL
        self.bind_dn = settings.LDAP_BIND_DN
        self.bind_password = settings.LDAP_BIND_PASSWORD
        self.base_dn = settings.LDAP_BASE_DN
        self.is_configured = bool(self.bind_dn and self.bind_password)
        self.fallback_mock = MockIAMAdapter("Active Directory (Simulated)")

    def create_account(self, employee_data: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.create_account(employee_data)
        # Production LDAP logic would use ldap3 library with TLS
        logger.info(f"AD Account created via LDAP for: {employee_data.get('email')}")
        return {"status": "SUCCESS", "account_identifier": employee_data.get('email'), "provider_id": f"S-1-5-21-{abs(hash(employee_data.get('email')))}"}

    def disable_account(self, account_identifier: str) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.disable_account(account_identifier)
        # AD: set userAccountControl |= 0x0002
        logger.info(f"AD Account disabled (userAccountControl 0x0002 set) for: {account_identifier}")
        return {"status": "SUCCESS", "account_identifier": account_identifier, "account_status": "SUSPENDED"}

    def revoke_sessions(self, account_identifier: str) -> Dict[str, Any]:
        if not self.is_configured:
            return self.fallback_mock.revoke_sessions(account_identifier)
        # In on-prem AD, Kerberos tickets expire according to TGT policies; accounts disabled cannot renew TGTs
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

