import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from earth import api, db, ingest


@pytest.fixture()
def client(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path}/test.db")
    for module in [api, ingest, db]:
        monkeypatch.setattr(module, "engine", engine)
    with TestClient(api.app) as c:
        yield c
    engine.dispose()
