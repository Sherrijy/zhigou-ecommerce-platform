import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from .models import Base

load_dotenv()


class Database:
    _instance = None
    _engine = None
    _session_factory = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._engine is None:
            self._initialize()

    def _initialize(self):
        db_url = os.getenv(
            "DATABASE_URL",
            "postgresql://user:1234@localhost:5432/agent",
        )
        self._engine = create_engine(
            db_url,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
        )
        self._session_factory = sessionmaker(bind=self._engine)

    def ensure_extensions(self):
        with self._engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            conn.commit()

    def ensure_schema(self):
        with self._engine.connect() as conn:
            conn.execute(text("CREATE SCHEMA IF NOT EXISTS customer_service"))
            conn.commit()

    def create_tables(self):
        self.ensure_schema()
        self.ensure_extensions()
        Base.metadata.create_all(self._engine)

    def get_session(self):
        return self._session_factory()

    def close_session(self, session):
        session.close()


db_instance = Database()


def init_database():
    db_instance.create_tables()
