import os

import pytest

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/explorer_test")


@pytest.fixture()
def session():
    from explorer.db import SessionLocal, engine
    from explorer.models import Base

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as s:
        yield s
