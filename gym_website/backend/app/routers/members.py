from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.models import (
    Member,
    MemberCreate,
    MemberRead,
    MemberUpdate,
    Plan,
    add_months,
)

router = APIRouter(prefix="/api/members", tags=["members"])

EXPIRING_SOON_DAYS = 7


def membership_status(end_date: date, today: date | None = None) -> str:
    today = today or date.today()
    if end_date < today:
        return "expired"
    if (end_date - today).days <= EXPIRING_SOON_DAYS:
        return "expiring"
    return "active"


def to_read(member: Member, plan: Plan) -> MemberRead:
    return MemberRead(
        **member.model_dump(),
        status=membership_status(member.end_date),
        plan_name=plan.name,
    )


def get_plan_or_400(session: Session, plan_id: int) -> Plan:
    plan = session.get(Plan, plan_id)
    if not plan:
        raise HTTPException(400, "Invalid plan_id")
    return plan


def ensure_email_free(session: Session, email: str, member_id: int | None = None) -> None:
    existing = session.exec(select(Member).where(Member.email == email)).first()
    if existing and existing.id != member_id:
        raise HTTPException(409, "A member with this email already exists")


@router.get("", response_model=list[MemberRead])
def list_members(
    status: str | None = None,
    q: str | None = None,
    session: Session = Depends(get_session),
):
    rows = session.exec(select(Member, Plan).join(Plan).order_by(Member.full_name)).all()
    members = [to_read(m, p) for m, p in rows]
    if status:
        members = [m for m in members if m.status == status]
    if q:
        needle = q.lower()
        members = [
            m for m in members
            if needle in m.full_name.lower() or needle in m.email.lower() or needle in m.phone
        ]
    return members


@router.get("/stats")
def member_stats(session: Session = Depends(get_session)):
    counts = {"total": 0, "active": 0, "expiring": 0, "expired": 0}
    for member in session.exec(select(Member)).all():
        counts["total"] += 1
        counts[membership_status(member.end_date)] += 1
    return counts


@router.get("/{member_id}", response_model=MemberRead)
def get_member(member_id: int, session: Session = Depends(get_session)):
    member = session.get(Member, member_id)
    if not member:
        raise HTTPException(404, "Member not found")
    return to_read(member, session.get(Plan, member.plan_id))


@router.post("", response_model=MemberRead, status_code=201)
def create_member(data: MemberCreate, session: Session = Depends(get_session)):
    plan = get_plan_or_400(session, data.plan_id)
    ensure_email_free(session, data.email)
    member = Member(
        **data.model_dump(),
        end_date=add_months(data.start_date, plan.duration_months),
    )
    session.add(member)
    session.commit()
    session.refresh(member)
    return to_read(member, plan)


@router.put("/{member_id}", response_model=MemberRead)
def update_member(member_id: int, data: MemberUpdate, session: Session = Depends(get_session)):
    member = session.get(Member, member_id)
    if not member:
        raise HTTPException(404, "Member not found")
    changes = data.model_dump(exclude_unset=True)
    if "email" in changes:
        ensure_email_free(session, changes["email"], member_id)
    plan = get_plan_or_400(session, changes.get("plan_id", member.plan_id))
    # Only recompute end_date when the period actually changes, so editing
    # contact details does not undo extensions made by /renew.
    period_changed = any(
        key in changes and changes[key] != getattr(member, key)
        for key in ("plan_id", "start_date")
    )
    for key, value in changes.items():
        setattr(member, key, value)
    if period_changed:
        member.end_date = add_months(member.start_date, plan.duration_months)
    session.add(member)
    session.commit()
    session.refresh(member)
    return to_read(member, plan)


@router.post("/{member_id}/renew", response_model=MemberRead)
def renew_member(
    member_id: int,
    plan_id: int | None = None,
    session: Session = Depends(get_session),
):
    """Extend the membership by one plan period. An active membership is extended
    from its current end date; an expired one restarts from today."""
    member = session.get(Member, member_id)
    if not member:
        raise HTTPException(404, "Member not found")
    plan = get_plan_or_400(session, plan_id or member.plan_id)
    today = date.today()
    if member.end_date < today:
        member.start_date = today
        base = today
    else:
        base = member.end_date
    member.plan_id = plan.id
    member.end_date = add_months(base, plan.duration_months)
    session.add(member)
    session.commit()
    session.refresh(member)
    return to_read(member, plan)


@router.delete("/{member_id}", status_code=204)
def delete_member(member_id: int, session: Session = Depends(get_session)):
    member = session.get(Member, member_id)
    if not member:
        raise HTTPException(404, "Member not found")
    session.delete(member)
    session.commit()
