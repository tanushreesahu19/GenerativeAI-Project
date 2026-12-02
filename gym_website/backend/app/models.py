import calendar
from datetime import date
from typing import Optional

from sqlmodel import Field, SQLModel


def add_months(start: date, months: int) -> date:
    """Add calendar months, clamping the day (e.g. Jan 31 + 1 month -> Feb 28/29)."""
    month_index = start.month - 1 + months
    year = start.year + month_index // 12
    month = month_index % 12 + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


# ---------- Plans ----------

class PlanBase(SQLModel):
    name: str = Field(min_length=1, unique=True)
    duration_months: int = Field(gt=0)
    price: float = Field(ge=0)


class Plan(PlanBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class PlanCreate(PlanBase):
    pass


class PlanRead(PlanBase):
    id: int


# ---------- Members ----------

class MemberBase(SQLModel):
    full_name: str = Field(min_length=1)
    email: str = Field(unique=True, index=True)
    phone: str = ""
    plan_id: int = Field(foreign_key="plan.id")
    start_date: date


class Member(MemberBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    end_date: date


class MemberCreate(MemberBase):
    pass


class MemberUpdate(SQLModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    plan_id: Optional[int] = None
    start_date: Optional[date] = None


class MemberRead(MemberBase):
    id: int
    end_date: date
    status: str
    plan_name: str
