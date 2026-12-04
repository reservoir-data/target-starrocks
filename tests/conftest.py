"""Pytest configuration file.

Copyright (c) 2026 Edgar-Ramírez Mondragón
"""

from __future__ import annotations

import typing as t

import pytest
from testcontainers.core.container import DockerContainer
from testcontainers.core.wait_strategies import ExecWaitStrategy

if t.TYPE_CHECKING:
    from collections.abc import Generator

STARROCKS_IMAGE = "starrocks/allin1-ubuntu:4.1.7"
STARROCKS_PORT = 9030
STARROCKS_DATABASE = "pytest"
MYSQL = f"mysql -P {STARROCKS_PORT} -h 127.0.0.1 -u root"
# Creates the test database and a throwaway table. Ready means this succeeds.
READY_PROBE = (
    f"{MYSQL} -e '"
    f"create database if not exists {STARROCKS_DATABASE}; "
    f"create table if not exists {STARROCKS_DATABASE}.ready (id int); "
    f"drop table {STARROCKS_DATABASE}.ready'"
)


def pytest_runtest_setup(item: pytest.Item) -> None:
    """Skip tests that require a live API key."""
    test_name = item.name.split("::")[-1]

    if test_name == "test_target_schema_no_properties":
        item.add_marker(
            pytest.mark.xfail(
                reason="Data type of first column cannot be JSON",
            ),
        )


@pytest.fixture(scope="session")
def starrocks() -> Generator[DockerContainer]:
    """Run a StarRocks container for the whole test session."""
    container = (
        DockerContainer(STARROCKS_IMAGE)
        .with_exposed_ports(STARROCKS_PORT)
        .waiting_for(
            # The frontend answers queries well before the backend node can host
            # tables, so `show databases` isn't enough. Wait until a table with the
            # default replication can actually be created.
            ExecWaitStrategy(["sh", "-c", READY_PROBE]).with_startup_timeout(300),
        )
    )
    with container:
        yield container


@pytest.fixture(scope="session")
def starrocks_config(starrocks: DockerContainer) -> dict[str, t.Any]:
    """Target config pointing at the running StarRocks container."""
    return {
        "user": "root",
        "host": starrocks.get_container_host_ip(),
        "port": int(starrocks.get_exposed_port(STARROCKS_PORT)),
        "database": STARROCKS_DATABASE,
    }
