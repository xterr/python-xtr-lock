"""Shared test fixtures."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from fakeredis import FakeAsyncRedis, FakeServer
from xtr_clock import Clock

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Generator

    from redis.asyncio import Redis


def pytest_configure(config: pytest.Config) -> None:
    # tmp_path directories stay in the package's own .tmp/, never in the system temp
    # directory, wherever pytest is started from. An explicit --basetemp still wins.
    chosen: object = config.getoption("basetemp")
    if chosen is None:
        scratch = Path(__file__).resolve().parents[1] / ".tmp"
        scratch.mkdir(exist_ok=True)
        config.option.basetemp = str(scratch / "pytest")


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(autouse=True)
def _isolate_clock() -> Generator[None]:
    """Keep a test that installs a clock from reaching the next one."""
    with Clock.using(Clock.get()):
        yield


@pytest.fixture
def resource() -> str:
    """Name a resource no other test uses."""
    return f"xtr-lock-test:{uuid4().hex}"


@pytest.fixture
async def redis_client() -> AsyncIterator[Redis]:
    """Yield a client on a Redis server of its own, in this process, running the store's scripts."""
    client = FakeAsyncRedis(server=FakeServer())
    try:
        yield client
    finally:
        await client.aclose()
