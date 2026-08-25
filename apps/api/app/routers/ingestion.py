from fastapi import APIRouter

from connectors.mock_connector import MockConnector

from ..dependencies import AppSettings, DbSession
from ..models import AuthorizationState
from ..schemas import ConnectorStatusRead, IngestionRunRead
from ..services.ingestion import IngestionPolicy, ingest_connector_snapshot

router = APIRouter(prefix="/ingestion", tags=["ingestion"])


@router.get("/whatsapp-web/status", response_model=ConnectorStatusRead)
def whatsapp_web_status(settings: AppSettings) -> ConnectorStatusRead:
    return ConnectorStatusRead(
        name="whatsapp_web",
        read_only=True,
        configured_profile_dir=settings.whatsapp_profile_dir,
        live_connection_attempted=False,
    )


@router.post("/mock", response_model=IngestionRunRead)
async def ingest_mock_snapshot(db: DbSession) -> IngestionRunRead:
    policy = IngestionPolicy(
        allowlist=frozenset({"mock-conversation-1"}),
        default_state=AuthorizationState.METADATA_ONLY,
    )
    result = await ingest_connector_snapshot(db, MockConnector(), policy)
    return IngestionRunRead(
        run_id=result.run_id,
        discovered_conversations=result.discovered_conversations,
        imported_messages=result.imported_messages,
        duplicate_messages=result.duplicate_messages,
        updated_messages=result.updated_messages,
        skipped_messages=result.skipped_messages,
        errors=list(result.errors),
    )
