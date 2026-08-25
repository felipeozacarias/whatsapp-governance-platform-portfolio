from collections.abc import Generator
from typing import Annotated, cast

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from .config import Settings


def get_db(request: Request) -> Generator[Session]:
    yield from request.app.state.database.session()


def get_settings_dependency(request: Request) -> Settings:
    return cast(Settings, request.app.state.settings)


DbSession = Annotated[Session, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_settings_dependency)]
