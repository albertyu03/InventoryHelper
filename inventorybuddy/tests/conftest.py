import os
import asyncio
import pytest

from inventorybuddy.core import db

@pytest.fixture(scope="session", autouse=True)
def _set_test_env():
    # use a temp sqlite file or memory
    os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
    os.environ.setdefault("SECRET_KEY", "test-secret")

@pytest.fixture(scope="session", autouse=True)
def _init_schema(_set_test_env):
    asyncio.run(db.init_db())