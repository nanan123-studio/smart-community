import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.db.base import Base
from app.db.session import create_db_engine, create_session_factory
from app.main import create_app
from app.seed import seed


@pytest.fixture
def context(tmp_path):
    settings = Settings(_env_file=None, app_env="development", enable_demo_auth=True, database_url=f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    engine = create_db_engine(settings.database_url)
    Base.metadata.create_all(engine)
    factory = create_session_factory(engine)
    with factory() as db:
        seed(db)
    app = create_app(settings, factory)
    with TestClient(app) as client:
        yield client, factory, settings
    engine.dispose()


@pytest.fixture
def client(context):
    return context[0]


def login(client, account):
    response = client.post('/api/v1/dev/session', json={'account_code': account})
    assert response.status_code == 200, response.text
    return {'Authorization': 'Bearer ' + response.json()['token']}


@pytest.fixture
def auth(client):
    return {name: login(client, name) for name in ['resident_a', 'resident_b', 'resident_pending', 'manager_a', 'manager_b']}
