from app.integrations.base import IAMAdapter
from app.integrations.mock_adapter import MockIAMAdapter
from app.integrations.ms_graph_adapter import MSGraphAdapter
from app.integrations.active_directory_adapter import ActiveDirectoryAdapter
from app.integrations.google_workspace_adapter import GoogleWorkspaceAdapter
from app.config import settings

_adapter_cache = {}

def get_iam_adapter(system_name: str, force_mock: bool = False) -> IAMAdapter:
    if settings.USE_MOCK_IAM or force_mock:
        if system_name not in _adapter_cache:
            _adapter_cache[system_name] = MockIAMAdapter(system_name)
        return _adapter_cache[system_name]
    
    clean_name = system_name.lower()
    if "entra" in clean_name or "azure" in clean_name or "microsoft 365" in clean_name or "m365" in clean_name:
        return MSGraphAdapter()
    elif "active directory" in clean_name or "ldap" in clean_name:
        return ActiveDirectoryAdapter()
    elif "google" in clean_name or "workspace" in clean_name:
        return GoogleWorkspaceAdapter()
    else:
        if system_name not in _adapter_cache:
            _adapter_cache[system_name] = MockIAMAdapter(system_name)
        return _adapter_cache[system_name]

__all__ = [
    "IAMAdapter", "MockIAMAdapter", "MSGraphAdapter",
    "ActiveDirectoryAdapter", "GoogleWorkspaceAdapter", "get_iam_adapter"
]

