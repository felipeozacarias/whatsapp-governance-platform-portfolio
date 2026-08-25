from fastapi import APIRouter
from sqlalchemy import func, select

from ..dependencies import DbSession
from ..models import Contact, Conversation, DomainType, Message, PriorityLevel, Subject
from ..schemas import DashboardSummary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(db: DbSession) -> DashboardSummary:
    domains = {
        domain.value: db.scalar(select(func.count(Subject.id)).where(Subject.domain == domain)) or 0
        for domain in DomainType
    }
    return DashboardSummary(
        contacts=db.scalar(select(func.count(Contact.id))) or 0,
        conversations=db.scalar(select(func.count(Conversation.id))) or 0,
        messages=db.scalar(select(func.count(Message.id))) or 0,
        active_subjects=db.scalar(
            select(func.count(Subject.id)).where(Subject.is_archived.is_(False))
        )
        or 0,
        high_priority_subjects=db.scalar(
            select(func.count(Subject.id)).where(
                Subject.priority.in_([PriorityLevel.HIGH, PriorityLevel.CRITICAL]),
                Subject.is_archived.is_(False),
            )
        )
        or 0,
        domains=domains,
    )
