from enum import StrEnum


class WorkloadLifecycle(StrEnum):
    """The steps an AWS account in a workload goes through, in order, from normal use to being closed.

    Closing an account can't be undone after AWS's 90-day post-closure period, and its email address can never be used
    again. Each step is its own deploy of the project that creates the accounts, and only the last allows the next
    deploy that removes an account to close it.

    A project that creates resources in the accounts must do so only while an account is ACTIVE. DECOMMISSIONING gives
    it the chance to delete them while the account and the roles it uses there still exist. If it created them again at
    CLOSING_ALLOWED, they would be left behind in the closed account.
    """

    ACTIVE = "active"
    DECOMMISSIONING = "decommissioning"
    CLOSING_ALLOWED = "closing_allowed"

    @property
    def protects_accounts(self) -> bool:
        if self is WorkloadLifecycle.CLOSING_ALLOWED:
            return False
        return True
