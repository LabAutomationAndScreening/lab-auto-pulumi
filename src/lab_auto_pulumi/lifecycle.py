from enum import StrEnum


class WorkloadLifecycle(StrEnum):
    ACTIVE = "active"
    DECOMMISSIONING = "decommissioning"
    CLOSING_ALLOWED = "closing_allowed"

    @property
    def protects_accounts(self) -> bool:
        if self is WorkloadLifecycle.CLOSING_ALLOWED:
            return False
        return True
