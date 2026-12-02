from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.models import Member, Plan, PlanCreate, PlanRead

router = APIRouter(prefix="/api/plans", tags=["plans"])


@router.get("", response_model=list[PlanRead])
def list_plans(session: Session = Depends(get_session)):
    return session.exec(select(Plan).order_by(Plan.duration_months)).all()


@router.post("", response_model=PlanRead, status_code=201)
def create_plan(data: PlanCreate, session: Session = Depends(get_session)):
    if session.exec(select(Plan).where(Plan.name == data.name)).first():
        raise HTTPException(409, "A plan with this name already exists")
    plan = Plan.model_validate(data)
    session.add(plan)
    session.commit()
    session.refresh(plan)
    return plan


@router.delete("/{plan_id}", status_code=204)
def delete_plan(plan_id: int, session: Session = Depends(get_session)):
    plan = session.get(Plan, plan_id)
    if not plan:
        raise HTTPException(404, "Plan not found")
    if session.exec(select(Member).where(Member.plan_id == plan_id)).first():
        raise HTTPException(409, "Plan is assigned to members and cannot be deleted")
    session.delete(plan)
    session.commit()
