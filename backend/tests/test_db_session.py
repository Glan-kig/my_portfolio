from unittest.mock import AsyncMock

import pytest

from app.db import session as db_module


class SessionContext:
    def __init__(self, session):
        self.session = session

    async def __aenter__(self):
        return self.session

    async def __aexit__(self, exc_type, exc, traceback):
        return False


@pytest.mark.asyncio
async def test_get_db_closes_session(monkeypatch: pytest.MonkeyPatch):
    session = AsyncMock()
    monkeypatch.setattr(
        db_module, "AsyncSessionLocal", lambda: SessionContext(session)
    )

    async for yielded_session in db_module.get_db():
        assert yielded_session is session

    session.close.assert_awaited_once()
    session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_db_rolls_back_and_closes_on_error(
    monkeypatch: pytest.MonkeyPatch,
):
    session = AsyncMock()
    monkeypatch.setattr(
        db_module, "AsyncSessionLocal", lambda: SessionContext(session)
    )
    generator = db_module.get_db()

    assert await anext(generator) is session
    with pytest.raises(RuntimeError, match="request failed"):
        await generator.athrow(RuntimeError("request failed"))

    session.rollback.assert_awaited_once()
    session.close.assert_awaited_once()