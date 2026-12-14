"""Profile updates use the database clock, including on legacy databases."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from routes import profiles
from schemas import ProfileUpdate


@pytest.mark.asyncio
async def test_profile_update_uses_database_time(monkeypatch):
    """Keep the profile ID bound after the last user field, without a naive timestamp."""
    pool = MagicMock()
    conn = AsyncMock()
    pool.acquire.return_value.__aenter__.return_value = conn
    monkeypatch.setattr(profiles, "get_db_pool", AsyncMock(return_value=pool))
    conn.fetchrow.return_value = {"id": 42, "name": "Theory", "email_notify": False}

    await profiles.update_profile(42, ProfileUpdate(name="Theory", email_notify=False))

    query, *args = conn.fetchrow.await_args.args
    assert "updated_at = NOW()" in query
    assert "WHERE id = $3" in query
    assert args == ["Theory", False, 42]
