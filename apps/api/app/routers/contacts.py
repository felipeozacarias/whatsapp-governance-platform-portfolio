from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..dependencies import DbSession
from ..models import Contact
from ..schemas import ContactCreate, ContactRead
from ..services.audit import write_audit

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.get("", response_model=list[ContactRead])
def list_contacts(db: DbSession) -> list[Contact]:
    return list(db.scalars(select(Contact).order_by(Contact.display_name)).all())


@router.post("", response_model=ContactRead, status_code=status.HTTP_201_CREATED)
def create_contact(payload: ContactCreate, db: DbSession) -> Contact:
    contact = Contact(**payload.model_dump())
    db.add(contact)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Phone number already registered") from exc
    write_audit(
        db,
        entity_type="contact",
        entity_id=contact.id,
        action="created",
        details={"display_name": contact.display_name},
    )
    db.commit()
    db.refresh(contact)
    return contact
