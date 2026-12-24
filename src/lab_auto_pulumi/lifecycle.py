from enum import StrEnum


class WorkloadLifecycle(StrEnum):
    ACTIVE = "active"
    DECOMMISSIONING = "decommissioning"
    CLOSING_ALLOWED = "closing_allowed"

    @property
    def protects_accounts(self) -> bool:
        return False
