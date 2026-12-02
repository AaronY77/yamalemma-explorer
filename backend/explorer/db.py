import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def database_url():
    return os.environ.get("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/explorer")


engine = create_engine(database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
