import json
import random
from uuid import uuid4

import pytest

from lab_auto_pulumi import AwsAccountInfo
from lab_auto_pulumi import AwsLogicalWorkload
from lab_auto_pulumi import WorkloadLifecycle


def _random_account_id() -> str:
    return str(random.randint(10**11, 10**12 - 1))


def _random_accounts() -> list[AwsAccountInfo]:
    account_count = random.randint(1, 3)  # 3 is an arbitrary upper bound
    return [AwsAccountInfo(id=_random_account_id(), name=str(uuid4())) for _ in range(account_count)]


def _random_account_json_without_lifecycle() -> str:
    return json.dumps(
        {"version": str(uuid4()), "id": _random_account_id(), "name": str(uuid4())},
        separators=(",", ":"),  # as pydantic writes it
    )


class TestAwsAccountInfoLifecycle:
    def test_When_json_without_a_lifecycle_parsed__Then_active(self):
        actual = AwsAccountInfo.model_validate_json(_random_account_json_without_lifecycle())

        assert actual.lifecycle == WorkloadLifecycle.ACTIVE

    def test_Given_account_parsed_from_json_without_a_lifecycle__When_dumped__Then_same_json(self):
        stored_json = _random_account_json_without_lifecycle()
        account = AwsAccountInfo.model_validate_json(stored_json)

        actual = account.model_dump_json()

        assert actual == stored_json

    def test_Given_account_that_is_not_active__When_workload_dumped_and_parsed__Then_lifecycle_kept(self):
        lifecycle = random.choice([member for member in WorkloadLifecycle if member != WorkloadLifecycle.ACTIVE])
        account = AwsAccountInfo(id=_random_account_id(), name=str(uuid4()), lifecycle=lifecycle)
        workload = AwsLogicalWorkload(name=str(uuid4()), prod_accounts=[account])

        actual = AwsLogicalWorkload.model_validate_json(workload.model_dump_json())

        assert actual.prod_accounts == [account]


class TestWorkloadLifecycleProtectsAccounts:
    def test_When_closing_is_allowed__Then_false(self):
        assert WorkloadLifecycle.CLOSING_ALLOWED.protects_accounts is False

    @pytest.mark.parametrize(
        "lifecycle",
        [
            pytest.param(WorkloadLifecycle.ACTIVE, id="in-normal-use"),
            pytest.param(WorkloadLifecycle.DECOMMISSIONING, id="resources-still-being-deleted"),
        ],
    )
    def test_When_closing_is_not_allowed_yet__Then_true(self, lifecycle: WorkloadLifecycle):
        assert lifecycle.protects_accounts is True


class TestAwsLogicalWorkloadAllAccounts:
    def test_Given_accounts_in_every_tier__When_read__Then_every_account_listed_once(self):
        prod_accounts = _random_accounts()
        staging_accounts = _random_accounts()
        dev_accounts = _random_accounts()
        workload = AwsLogicalWorkload(
            name=str(uuid4()),
            prod_accounts=prod_accounts,
            staging_accounts=staging_accounts,
            dev_accounts=dev_accounts,
        )

        actual = workload.all_accounts

        assert sorted(account.id for account in actual) == sorted(
            account.id for account in [*prod_accounts, *staging_accounts, *dev_accounts]
        )
