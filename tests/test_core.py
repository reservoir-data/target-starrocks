"""Tests standard target features using the built-in SDK tests library.

Copyright (c) 2026 Edgar-Ramírez Mondragón
"""

from __future__ import annotations

import typing as t

import pytest
from singer_sdk.testing import TargetTestRunner, get_target_test_class

from target_starrocks.target import TargetStarRocks

# Run standard built-in target tests from the SDK:
StandardTargetTests = get_target_test_class(target_class=TargetStarRocks, config={})


class TestTargetStarRocks(StandardTargetTests):  # type: ignore[misc, valid-type]  # ty:ignore[unsupported-base]
    """Standard Target Tests."""

    @pytest.fixture
    def runner(self, starrocks_config: dict[str, t.Any]) -> TargetTestRunner:
        """Run the target against the StarRocks container.

        The SDK builds its runner from the static `config` given to
        `get_target_test_class`, which can't hold a container's mapped port.
        """
        return TargetTestRunner(
            target_class=TargetStarRocks,
            config=starrocks_config,
            parse_env_config=False,
        )

    @pytest.fixture(scope="class")
    @classmethod
    def resource(cls) -> str:
        """Generic external resource.

        This fixture is useful for setup and teardown of external resources,
        such output folders, tables, buckets etc. for use during testing.

        Example usage can be found in the SDK samples test suite:
        https://github.com/meltano/sdk/tree/main/tests/samples
        """
        return "resource"
