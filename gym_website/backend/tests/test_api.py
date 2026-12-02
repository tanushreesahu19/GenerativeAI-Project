from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.database import get_session, seed_plans
from app.main import app
from app.models import add_months


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        seed_plans(session)

    def override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override
    # Not using TestClient as a context manager, so the lifespan (which touches
    # the real gym.db) does not run.
    yield TestClient(app)
    app.dependency_overrides.clear()


def monthly_plan_id(client):
    return next(p["id"] for p in client.get("/api/plans").json() if p["name"] == "Monthly")


def new_member(client, email, start=None):
    return client.post("/api/members", json={
        "full_name": email.split("@")[0],
        "email": email,
        "plan_id": monthly_plan_id(client),
        "start_date": (start or date.today()).isoformat(),
    })


def test_add_months_clamps_day():
    assert add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)
    assert add_months(date(2024, 11, 15), 3) == date(2025, 2, 15)


def test_create_member_computes_end_date(client):
    res = new_member(client, "jane@example.com")
    assert res.status_code == 201
    body = res.json()
    assert body["end_date"] == add_months(date.today(), 1).isoformat()
    assert body["status"] == "active"
    assert body["plan_name"] == "Monthly"


def test_duplicate_email_rejected(client):
    assert new_member(client, "a@example.com").status_code == 201
    assert new_member(client, "a@example.com").status_code == 409


def test_renew_expired_member_restarts_from_today(client):
    member = new_member(client, "b@example.com", date.today() - timedelta(days=90)).json()
    assert member["status"] == "expired"
    renewed = client.post(f"/api/members/{member['id']}/renew").json()
    assert renewed["start_date"] == date.today().isoformat()
    assert renewed["status"] == "active"


def test_editing_contact_details_keeps_renewed_end_date(client):
    member = new_member(client, "e@example.com").json()
    renewed = client.post(f"/api/members/{member['id']}/renew").json()
    edited = client.put(f"/api/members/{member['id']}", json={
        "full_name": "Edited", "start_date": member["start_date"],
        "plan_id": member["plan_id"],
    }).json()
    assert edited["full_name"] == "Edited"
    assert edited["end_date"] == renewed["end_date"]


def test_stats_and_delete(client):
    member = new_member(client, "c@example.com").json()
    assert client.get("/api/members/stats").json()["total"] == 1
    assert client.delete(f"/api/members/{member['id']}").status_code == 204
    assert client.get("/api/members/stats").json()["total"] == 0


def test_plan_in_use_cannot_be_deleted(client):
    new_member(client, "d@example.com")
    assert client.delete(f"/api/plans/{monthly_plan_id(client)}").status_code == 409
