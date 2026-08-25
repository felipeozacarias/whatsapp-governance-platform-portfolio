from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from ..dependencies import DbSession
from ..models import (
    ClassificationConfidence,
    ClassificationSource,
    Contact,
    Conversation,
    ConversationType,
)
from ..schemas import (
    ConversationAuthorizationUpdate,
    ConversationCreate,
    ConversationRead,
)
from ..services.audit import write_audit

router = APIRouter(
    prefix="/conversations",
    tags=["conversations"],
)


def _manual_classification(
    payload: ConversationCreate,
) -> tuple[
    bool,
    ConversationType,
    ClassificationSource,
    ClassificationConfidence,
]:
    if payload.conversation_type is not None:
        if payload.conversation_type is ConversationType.GROUP:
            if payload.is_group is False:
                raise HTTPException(
                    status_code=422,
                    detail=("conversation_type=group conflicts with is_group=false"),
                )
            return (
                True,
                ConversationType.GROUP,
                ClassificationSource.MANUAL_DECLARATION,
                ClassificationConfidence.HIGH,
            )

        if payload.conversation_type is ConversationType.INDIVIDUAL:
            if payload.is_group is True:
                raise HTTPException(
                    status_code=422,
                    detail=("conversation_type=individual conflicts with is_group=true"),
                )
            return (
                False,
                ConversationType.INDIVIDUAL,
                ClassificationSource.MANUAL_DECLARATION,
                ClassificationConfidence.HIGH,
            )

        return (
            False,
            ConversationType.UNKNOWN,
            ClassificationSource.MANUAL_DECLARATION,
            ClassificationConfidence.NONE,
        )

    if payload.is_group is not None:
        return (
            payload.is_group,
            (ConversationType.GROUP if payload.is_group else ConversationType.INDIVIDUAL),
            ClassificationSource.LEGACY_BOOLEAN_COMPATIBILITY,
            ClassificationConfidence.MEDIUM,
        )

    return (
        False,
        ConversationType.UNKNOWN,
        ClassificationSource.UNRESOLVED,
        ClassificationConfidence.NONE,
    )


@router.get(
    "",
    response_model=list[ConversationRead],
)
def list_conversations(
    db: DbSession,
) -> list[Conversation]:
    statement = select(Conversation).order_by(Conversation.last_activity_at.desc())
    return list(db.scalars(statement).all())


@router.post(
    "",
    response_model=ConversationRead,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(
    payload: ConversationCreate,
    db: DbSession,
) -> Conversation:
    participants: list[Contact] = []

    if payload.participant_ids:
        participants = list(
            db.scalars(select(Contact).where(Contact.id.in_(payload.participant_ids))).all()
        )

        if len(participants) != len(set(payload.participant_ids)):
            raise HTTPException(
                status_code=422,
                detail=("One or more participants do not exist"),
            )

    (
        legacy_is_group,
        conversation_type,
        classification_source,
        classification_confidence,
    ) = _manual_classification(payload)

    conversation = Conversation(
        title=payload.title,
        is_group=legacy_is_group,
        conversation_type=conversation_type,
        classification_source=classification_source,
        classification_confidence=classification_confidence,
        authorization_state=payload.authorization_state,
        participants=participants,
    )

    db.add(conversation)
    db.flush()

    write_audit(
        db,
        entity_type="conversation",
        entity_id=conversation.id,
        action="created",
        details={
            "title": conversation.title,
            "is_group": conversation.is_group,
            "conversation_type": (conversation.conversation_type.value),
            "classification_source": (conversation.classification_source.value),
            "classification_confidence": (conversation.classification_confidence.value),
        },
    )

    db.commit()
    db.refresh(conversation)
    return conversation


@router.patch(
    "/{conversation_id}/authorization",
    response_model=ConversationRead,
)
def update_conversation_authorization(
    conversation_id: str,
    payload: ConversationAuthorizationUpdate,
    db: DbSession,
) -> Conversation:
    conversation = db.get(
        Conversation,
        conversation_id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation does not exist",
        )

    previous = conversation.authorization_state
    conversation.authorization_state = payload.authorization_state

    write_audit(
        db,
        entity_type="conversation",
        entity_id=conversation.id,
        action="authorization_changed",
        details={
            "from": previous.value,
            "to": payload.authorization_state.value,
        },
    )

    db.commit()
    db.refresh(conversation)
    return conversation
