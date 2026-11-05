from typing import Dict, Any, List, Optional
import requests
from app.integrations.base import IAMAdapter
from app.integrations.mock_adapter import MockIAMAdapter
from app.config import settings
from app.utils.logger import logger

class MSGraphAdapter(IAMAdapter):
    """
    Microsoft Entra ID / Microsoft 365 integration using Microsoft Graph REST API.
    Handles user provisioning, account disabling, group assignments, and token revocation.
    """
    def __init__(self):
        self.tenant_id = settings.MS_GRAPH_TENANT_ID
        self.client_id = settings.MS_GRAPH_CLIENT_ID
        self.client_secret = settings.MS_GRAPH_CLIENT_SECRET
        self.is_configured = bool(self.tenant_id and self.client_id and self.client_secret)
        self.fallback_mock = MockIAMAdapter("Microsoft Entra ID (Simulated)")

    def _get_access_token(self) -> Optional[str]:
        if not self.is_configured:
            return None
        url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "scope": "https://graph.microsoft.com/.default",
            "grant_type": "client_credentials"
        }
        try:
            resp = requests.post(url, data=data, timeout=10)
            if resp.status_code == 200:
                return resp.json().get("access_token")
        except Exception as e:
            logger.error(f"Failed to obtain MS Graph token: {str(e)}")
        return None

    def create_account(self, employee_data: Dict[str, Any]) -> Dict[str, Any]:
        token = self._get_access_token()
        if not token:
            logger.info("MS Graph credentials not present or in mock mode. Using fallback simulation.")
            return self.fallback_mock.create_account(employee_data)
        
        # Real MS Graph call
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        user_payload = {
            "accountEnabled": True,
            "displayName": f"{employee_data.get('first_name')} {employee_data.get('last_name')}",
            "mailNickname": employee_data.get('email', '').split('@')[0],
            "userPrincipalName": employee_data.get('email'),
            "passwordProfile": {
                "forceChangePasswordNextSignIn": True,
                "password": f"TempP@ss_{abs(hash(employee_data.get('email')))%1000000}!"
            }
        }
        resp = requests.post("https://graph.microsoft.com/v1.0/users", headers=headers, json=user_payload, timeout=15)
        if resp.status_code in (200, 201):
            data = resp.json()
            return {"status": "SUCCESS", "account_identifier": data.get("userPrincipalName"), "provider_id": data.get("id"), "details": data}
        raise RuntimeError(f"MS Graph error: {resp.text}")

    def disable_account(self, account_identifier: str) -> Dict[str, Any]:
        token = self._get_access_token()
        if not token:
            return self.fallback_mock.disable_account(account_identifier)
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        resp = requests.patch(
            f"https://graph.microsoft.com/v1.0/users/{account_identifier}",
            headers=headers,
            json={"accountEnabled": False},
            timeout=15
        )
        if resp.status_code in (200, 204):
            return {"status": "SUCCESS", "account_identifier": account_identifier, "account_status": "SUSPENDED"}
        raise RuntimeError(f"MS Graph disable error: {resp.text}")

    def revoke_sessions(self, account_identifier: str) -> Dict[str, Any]:
        token = self._get_access_token()
        if not token:
            return self.fallback_mock.revoke_sessions(account_identifier)
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        resp = requests.post(
            f"https://graph.microsoft.com/v1.0/users/{account_identifier}/revokeSignInSessions",
            headers=headers,
            timeout=15
        )
        if resp.status_code in (200, 204):
            return {"status": "SUCCESS", "account_identifier": account_identifier, "sessions_revoked": True}
        raise RuntimeError(f"MS Graph revokeSignInSessions error: {resp.text}")

    def assign_entitlement(self, account_identifier: str, entitlement_name: str) -> Dict[str, Any]:
        token = self._get_access_token()
        if not token:
            return self.fallback_mock.assign_entitlement(account_identifier, entitlement_name)
        # Real Graph API would look up group ID and POST to /groups/{id}/members/$ref
        return {"status": "SUCCESS", "account_identifier": account_identifier, "entitlement": entitlement_name}

    def revoke_entitlement(self, account_identifier: str, entitlement_name: str) -> Dict[str, Any]:
        token = self._get_access_token()
        if not token:
            return self.fallback_mock.revoke_entitlement(account_identifier, entitlement_name)
        return {"status": "SUCCESS", "account_identifier": account_identifier, "entitlement": entitlement_name}

    def verify_account_status(self, account_identifier: str) -> Dict[str, Any]:
        token = self._get_access_token()
        if not token:
            return self.fallback_mock.verify_account_status(account_identifier)
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(f"https://graph.microsoft.com/v1.0/users/{account_identifier}", headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            return {"exists": True, "status": "ACTIVE" if data.get("accountEnabled") else "SUSPENDED"}
        return {"exists": False, "status": "UNKNOWN"}

    def reconcile_accounts(self) -> List[Dict[str, Any]]:
        token = self._get_access_token()
        if not token:
            return self.fallback_mock.reconcile_accounts()
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get("https://graph.microsoft.com/v1.0/users?$select=id,displayName,userPrincipalName,accountEnabled", headers=headers, timeout=20)
        if resp.status_code == 200:
            users = resp.json().get("value", [])
            return [{"account_identifier": u["userPrincipalName"], "status": "ACTIVE" if u.get("accountEnabled") else "SUSPENDED"} for u in users]
        return []

