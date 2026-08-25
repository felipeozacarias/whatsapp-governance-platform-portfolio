from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import (
    AuthorizationState,
    Contact,
    Conversation,
    DomainType,
    Message,
    PriorityLevel,
    Subject,
    SubjectStatus,
)


def seed_demo_data(db: Session) -> None:
    if db.scalar(select(Contact.id).limit(1)):
        return

    recruiter = Contact(
        display_name="Marina — Recrutamento Exemplo",
        phone_number="+5500000000001",
        authorization_state=AuthorizationState.AUTHORIZED,
    )
    lawyer = Contact(
        display_name="Escritório Jurídico Demonstração",
        phone_number="+5500000000002",
        authorization_state=AuthorizationState.RESTRICTED,
    )
    accountant = Contact(
        display_name="Contabilidade Modelo",
        phone_number="+5500000000003",
        authorization_state=AuthorizationState.AUTHORIZED,
    )
    db.add_all([recruiter, lawyer, accountant])
    db.flush()

    recruitment_chat = Conversation(
        title="Processo seletivo — QA Engineer",
        authorization_state=AuthorizationState.AUTHORIZED,
        participants=[recruiter],
    )
    legal_chat = Conversation(
        title="Documentos do caso demonstrativo",
        authorization_state=AuthorizationState.RESTRICTED,
        participants=[lawyer],
    )
    fiscal_chat = Conversation(
        title="Obrigação fiscal — empresa fictícia",
        authorization_state=AuthorizationState.AUTHORIZED,
        participants=[accountant],
    )
    db.add_all([recruitment_chat, legal_chat, fiscal_chat])
    db.flush()

    now = datetime.now(UTC)
    db.add_all(
        [
            Message(
                external_id="demo-msg-001",
                conversation_id=recruitment_chat.id,
                sender_contact_id=recruiter.id,
                content="Podemos agendar uma conversa técnica na próxima semana?",
                sent_at=now - timedelta(hours=5),
            ),
            Message(
                external_id="demo-msg-002",
                conversation_id=legal_chat.id,
                sender_contact_id=lawyer.id,
                content="Precisamos dos documentos listados antes do prazo informado.",
                sent_at=now - timedelta(days=1),
            ),
            Message(
                external_id="demo-msg-003",
                conversation_id=fiscal_chat.id,
                sender_contact_id=accountant.id,
                content="A guia fictícia deve ser conferida antes do vencimento.",
                sent_at=now - timedelta(days=2),
            ),
        ]
    )

    db.add_all(
        [
            Subject(
                title="Responder recrutadora sobre entrevista técnica",
                domain=DomainType.RECRUITMENT,
                status=SubjectStatus.WAITING_RESPONSE,
                priority=PriorityLevel.HIGH,
                summary="Processo fictício para demonstrar acompanhamento de recolocação.",
                due_at=now + timedelta(days=3),
                conversation_id=recruitment_chat.id,
            ),
            Subject(
                title="Organizar documentos jurídicos demonstrativos",
                domain=DomainType.LEGAL,
                status=SubjectStatus.ANALYSIS,
                priority=PriorityLevel.CRITICAL,
                summary="Dados totalmente fictícios para validar domínio jurídico.",
                due_at=now + timedelta(days=1),
                conversation_id=legal_chat.id,
            ),
            Subject(
                title="Conferir obrigação fiscal fictícia",
                domain=DomainType.FISCAL,
                status=SubjectStatus.FOLLOW_UP_SCHEDULED,
                priority=PriorityLevel.MEDIUM,
                summary="Exemplo de acompanhamento fiscal sem aconselhamento profissional.",
                due_at=now + timedelta(days=5),
                conversation_id=fiscal_chat.id,
            ),
        ]
    )
    db.commit()
