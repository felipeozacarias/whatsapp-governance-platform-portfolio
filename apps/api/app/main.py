from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import Settings, get_settings
from .database import Database
from .logging_config import configure_logging
from .routers import contacts, conversations, dashboard, health, ingestion, subjects
from .services.seed import seed_demo_data

PROJECT_ROOT = Path(__file__).resolve().parents[3]
WEB_ROOT = PROJECT_ROOT / "apps" / "web"


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    configure_logging(app_settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        database = Database(app_settings.database_url)
        app.state.database = database
        app.state.settings = app_settings
        database.create_all()
        if app_settings.seed_demo_data:
            with database.session_factory() as db:
                seed_demo_data(db)
        yield
        database.engine.dispose()

    application = FastAPI(
        title=app_settings.app_name,
        version="0.2.0",
        description="Governed read-only ingestion POC using fictitious data by default.",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in app_settings.cors_origins.split(",")],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router, prefix="/api/v1")
    application.include_router(contacts.router, prefix="/api/v1")
    application.include_router(conversations.router, prefix="/api/v1")
    application.include_router(subjects.router, prefix="/api/v1")
    application.include_router(ingestion.router, prefix="/api/v1")
    application.include_router(dashboard.router, prefix="/api/v1")

    application.mount("/static", StaticFiles(directory=WEB_ROOT), name="static")

    @application.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(WEB_ROOT / "index.html")

    return application


app = create_app()
