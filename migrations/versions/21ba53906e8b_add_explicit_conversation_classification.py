"""add explicit conversation classification

Revision ID: 21ba53906e8b
Revises: ce7c21fb2f61
Create Date: 2026-08-08
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "21ba53906e8b"
down_revision: str | None = "ce7c21fb2f61"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

CONVERSATION_TYPE = sa.Enum(
    "INDIVIDUAL",
    "GROUP",
    "UNKNOWN",
    name="conversationtype",
)

CLASSIFICATION_SOURCE = sa.Enum(
    "WHATSAPP_NATIVE_GROUPS_FILTER",
    "WHATSAPP_NATIVE_GROUPS_FILTER_TITLE_FALLBACK",
    "EXPLICIT_DOM_ATTRIBUTE",
    "AMBIGUOUS_IDENTITY_RECONCILIATION",
    "LEGACY_BOOLEAN_COMPATIBILITY",
    "MANUAL_DECLARATION",
    "UNRESOLVED",
    name="classificationsource",
)

CLASSIFICATION_CONFIDENCE = sa.Enum(
    "HIGH",
    "MEDIUM",
    "NONE",
    name="classificationconfidence",
)


def upgrade() -> None:
    """Add explicit classification fields and backfill legacy conversations."""

    with op.batch_alter_table("conversations") as batch_op:
        batch_op.add_column(
            sa.Column(
                "conversation_type",
                CONVERSATION_TYPE,
                nullable=True,
            )
        )
        batch_op.add_column(
            sa.Column(
                "classification_source",
                CLASSIFICATION_SOURCE,
                nullable=True,
            )
        )
        batch_op.add_column(
            sa.Column(
                "classification_confidence",
                CLASSIFICATION_CONFIDENCE,
                nullable=True,
            )
        )

    op.execute(
        sa.text(
            """
            UPDATE conversations
            SET
                conversation_type = CASE
                    WHEN is_group = 1 THEN 'GROUP'
                    ELSE 'INDIVIDUAL'
                END,
                classification_source = 'LEGACY_BOOLEAN_COMPATIBILITY',
                classification_confidence = 'MEDIUM'
            """
        )
    )

    with op.batch_alter_table("conversations") as batch_op:
        batch_op.alter_column(
            "conversation_type",
            existing_type=CONVERSATION_TYPE,
            nullable=False,
        )
        batch_op.alter_column(
            "classification_source",
            existing_type=CLASSIFICATION_SOURCE,
            nullable=False,
        )
        batch_op.alter_column(
            "classification_confidence",
            existing_type=CLASSIFICATION_CONFIDENCE,
            nullable=False,
        )

        batch_op.create_index(
            "ix_conversations_conversation_type",
            ["conversation_type"],
            unique=False,
        )
        batch_op.create_index(
            "ix_conversations_classification_source",
            ["classification_source"],
            unique=False,
        )
        batch_op.create_index(
            "ix_conversations_classification_confidence",
            ["classification_confidence"],
            unique=False,
        )


def downgrade() -> None:
    """Return to the legacy schema while preserving is_group."""

    with op.batch_alter_table("conversations") as batch_op:
        batch_op.drop_index("ix_conversations_classification_confidence")
        batch_op.drop_index("ix_conversations_classification_source")
        batch_op.drop_index("ix_conversations_conversation_type")

        batch_op.drop_column("classification_confidence")
        batch_op.drop_column("classification_source")
        batch_op.drop_column("conversation_type")
