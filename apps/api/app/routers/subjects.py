from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from ..dependencies import DbSession
from ..models import Conversation, Subject
from ..schemas import SubjectCreate, SubjectRead
from ..services.audit import write_audit

router = APIRouter(prefix="/subjects", tags=["subjects"])


@router.get("", response_model=list[SubjectRead])
def list_subjects(db: DbSession) -> list[Subject]:
    statement = select(Subject).where(Subject.is_archived.is_(False)).order_by(Subject.due_at)
    return list(db.scalars(statement).all())


@router.post("", response_model=SubjectRead, status_code=status.HTTP_201_CREATED)
def create_subject(payload: SubjectCreate, db: DbSession) -> Subject:
    if payload.conversation_id and not db.get(Conversation, payload.conversation_id):
        raise HTTPException(status_code=422, detail="Conversation does not exist")

    subject = Subject(**payload.model_dump())
    db.add(subject)
    db.flush()
    write_audit(
        db,
        entity_type="subject",
        entity_id=subject.id,
        action="created",
        details={"title": subject.title, "domain": subject.domain.value},
    )
    db.commit()
    db.refresh(subject)
    return subject
