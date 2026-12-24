from pydantic import BaseModel
from pydantic import Field

from ._permissions import AwsAccountInfo


class AwsLogicalWorkload(BaseModel):
    version: str = "0.0.1"
    name: str
    prod_accounts: list[AwsAccountInfo] = Field(
        default_factory=list
    )  # TODO: convert to a set with deterministic ordering to avoid false positive diffs
    staging_accounts: list[AwsAccountInfo] = Field(
        default_factory=list
    )  # TODO: convert to a set with deterministic ordering to avoid false positive diffs
    dev_accounts: list[AwsAccountInfo] = Field(
        default_factory=list
    )  # TODO: convert to a set with deterministic ordering to avoid false positive diffs

    @property
    def all_accounts(self) -> list[AwsAccountInfo]:
        return [*self.prod_accounts, *self.staging_accounts, *self.dev_accounts]
