import os
from collections.abc import Iterator

from sqlmodel import Session, SQLModel, create_engine, select

from app.models import Plan

DATABASE_URL = os.getenv("GYM_DATABASE_URL", "sqlite:///./gym.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        seed_plans(session)


def seed_plans(session: Session) -> None:
    """Insert default plans the first time the database is created."""
    if session.exec(select(Plan)).first():
        return
    session.add_all(
        [
            Plan(name="Monthly", duration_months=1, price=1500),
            Plan(name="Quarterly", duration_months=3, price=4000),
            Plan(name="Half-Yearly", duration_months=6, price=7500),
            Plan(name="Yearly", duration_months=12, price=14000),
        ]
    )
    session.commit()


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
