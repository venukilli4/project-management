# Setup shared by all tests. pytest reads this file automatically.
import os
import tempfile

# Use a temporary database, so your real data is never touched.
# These lines must come before the app is imported.
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["SECRET_KEY"] = "test-secret-key-that-is-at-least-32-bytes"

import pytest
from fastapi.testclient import TestClient

from database import Base, engine
from main import app

engine.echo = False  # hide SQL messages


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)    # delete old test tables
    Base.metadata.create_all(engine)  # create empty ones
    return TestClient(app)            # works like /docs, but in code
