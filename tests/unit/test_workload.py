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
    return [AwsAccountInfo(id=_random_account_id(), name=str(uuid4())) for _ in range(random.randint(1, 3))]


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

    @pytest.mark.parametrize(
        "lifecycle",
        [
            pytest.param(lifecycle, id=lifecycle.name)
            for lifecycle in WorkloadLifecycle
            if lifecycle != WorkloadLifecycle.ACTIVE
        ],
    )
    def test_Given_account_that_is_not_active__When_workload_dumped_and_parsed__Then_lifecycle_kept(
        self, lifecycle: WorkloadLifecycle
    ):
        workload = AwsLogicalWorkload(
            name=str(uuid4()),
            staging_accounts=[AwsAccountInfo(id=_random_account_id(), name=str(uuid4()), lifecycle=lifecycle)],
        )

        actual = AwsLogicalWorkload.model_validate_json(workload.model_dump_json())

        assert actual.staging_accounts[0].lifecycle == lifecycle


class TestWorkloadLifecycleProtectsAccounts:
    @pytest.mark.parametrize(
        ("lifecycle", "expected"),
        [
            pytest.param(WorkloadLifecycle.ACTIVE, True, id="in-normal-use"),
            pytest.param(WorkloadLifecycle.DECOMMISSIONING, True, id="resources-still-being-deleted"),
            pytest.param(WorkloadLifecycle.CLOSING_ALLOWED, False, id="ready-to-close"),
        ],
    )
    def test_When_read__Then_false_only_once_closing_is_allowed(
        self,
        lifecycle: WorkloadLifecycle,
        expected: bool,
    ):
        assert lifecycle.protects_accounts is expected


class TestAwsLogicalWorkloadAllAccounts:
    def test_Given_accounts_in_every_tier__When_read__Then_prod_then_staging_then_dev(self):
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

        assert actual == [*prod_accounts, *staging_accounts, *dev_accounts]

    def test_When_workload_dumped__Then_accounts_not_repeated_under_all_accounts(self):
        workload = AwsLogicalWorkload(name=str(uuid4()), prod_accounts=_random_accounts())

        actual = json.loads(workload.model_dump_json())

        assert set(actual) == {"version", "name", "prod_accounts", "staging_accounts", "dev_accounts"}
