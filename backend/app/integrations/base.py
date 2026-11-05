from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional

class IAMAdapter(ABC):
    @abstractmethod
    def create_account(self, employee_data: Dict[str, Any]) -> Dict[str, Any]:
        """Creates an account in the target identity provider."""
        pass

    @abstractmethod
    def disable_account(self, account_identifier: str) -> Dict[str, Any]:
        """Disables/suspends the account in the target provider."""
        pass

    @abstractmethod
    def revoke_sessions(self, account_identifier: str) -> Dict[str, Any]:
        """Revokes all active sessions, refresh tokens and sign-ins."""
        pass

    @abstractmethod
    def assign_entitlement(self, account_identifier: str, entitlement_name: str) -> Dict[str, Any]:
        """Adds a group, license or role to the account."""
        pass

    @abstractmethod
    def revoke_entitlement(self, account_identifier: str, entitlement_name: str) -> Dict[str, Any]:
        """Removes a group, license or role from the account."""
        pass

    @abstractmethod
    def verify_account_status(self, account_identifier: str) -> Dict[str, Any]:
        """Queries the identity provider to verify the actual state (auditable verification)."""
        pass

    @abstractmethod
    def reconcile_accounts(self) -> List[Dict[str, Any]]:
        """Pulls inventory of all existing accounts in provider for drift detection."""
        pass

