import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db, init_db
from app.deps import get_current_admin, get_current_user, get_llm
from app.llm import MockLLMProvider, OllamaProvider, OpenAICompatibleProvider
from app.models import User
from app.schemas import AppException
from app.security import create_access_token, hash_password


# ── database.py ──────────────────────────────────────────────────────


async def test_get_db_yields_session():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    with patch("app.database.async_session", factory):
        sessions = []
        async for session in get_db():
            sessions.append(session)
        assert len(sessions) == 1
        assert isinstance(sessions[0], AsyncSession)

    await engine.dispose()


async def test_init_db_creates_tables():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    with patch("app.database.engine", engine):
        await init_db()
        async with engine.connect() as conn:
            result = await conn.run_sync(
                lambda sc: sc.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
            )
            tables = [r[0] for r in result]
            assert "users" in tables

    await engine.dispose()


# ── deps.py ──────────────────────────────────────────────────────────


async def test_get_current_user_success(db_session):
    user = User(
        username="infrauser1",
        password_hash=hash_password("p"),
        nickname="U",
        status="active",
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    creds = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=create_access_token(user.id, user.role),
    )
    result = await get_current_user(credentials=creds, db=db_session)
    assert result.id == user.id


async def test_get_current_user_not_found(db_session):
    creds = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=create_access_token("missing-id", "user"),
    )
    with pytest.raises(AppException) as exc:
        await get_current_user(credentials=creds, db=db_session)
    assert exc.value.code == 40102


async def test_get_current_user_inactive(db_session):
    user = User(
        username="infrauser2",
        password_hash=hash_password("p"),
        nickname="I",
        status="banned",
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    creds = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=create_access_token(user.id, user.role),
    )
    with pytest.raises(AppException) as exc:
        await get_current_user(credentials=creds, db=db_session)
    assert exc.value.code == 40103


async def test_get_current_admin_allowed():
    user = MagicMock(spec=User)
    user.role = "admin"
    assert (await get_current_admin(user=user)) is user


async def test_get_current_admin_super():
    user = MagicMock(spec=User)
    user.role = "super_admin"
    assert (await get_current_admin(user=user)) is user


async def test_get_current_admin_denied():
    user = MagicMock(spec=User)
    user.role = "user"
    with pytest.raises(AppException) as exc:
        await get_current_admin(user=user)
    assert exc.value.code == 40301


async def test_get_llm_returns_mock_by_default(db_session):
    result = await get_llm(db=db_session)
    assert isinstance(result, MockLLMProvider)


async def test_get_llm_returns_openai_when_configured(db_session):
    from app.services.config import ConfigService

    await ConfigService.seed_defaults(db_session)
    await ConfigService.batch_update(db_session, [
        {"key": "llm.provider", "value": "openai"},
        {"key": "llm.api_key", "value": "sk-test-key-123"},
        {"key": "llm.base_url", "value": "https://api.openai.com/v1"},
        {"key": "llm.model", "value": "gpt-4o"},
        {"key": "llm.max_tokens", "value": "4096"},
        {"key": "llm.temperature", "value": "0.5"},
    ])
    result = await get_llm(db=db_session)
    assert isinstance(result, OpenAICompatibleProvider)
    assert result.api_key == "sk-test-key-123"
    assert result.model == "gpt-4o"
    assert result.max_tokens == 4096
    assert result.temperature == 0.5


async def test_get_llm_returns_ollama_when_configured(db_session):
    from app.services.config import ConfigService

    await ConfigService.seed_defaults(db_session)
    await ConfigService.batch_update(db_session, [
        {"key": "llm.provider", "value": "ollama"},
        {"key": "llm.base_url", "value": "http://localhost:11434"},
        {"key": "llm.model", "value": "qwen2.5:7b"},
    ])
    result = await get_llm(db=db_session)
    assert isinstance(result, OllamaProvider)
    assert result.model == "qwen2.5:7b"


async def test_get_llm_returns_mock_when_openai_no_key(db_session):
    from app.services.config import ConfigService

    await ConfigService.seed_defaults(db_session)
    await ConfigService.batch_update(db_session, [
        {"key": "llm.provider", "value": "openai"},
        {"key": "llm.api_key", "value": ""},
    ])
    result = await get_llm(db=db_session)
    assert isinstance(result, MockLLMProvider)


# ── llm.py ───────────────────────────────────────────────────────────


async def test_ollama_generate():
    provider = OllamaProvider(base_url="http://localhost:11434", model="m")

    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = {"message": {"content": "test response"}}

    mock_client = AsyncMock()
    mock_client.post = AsyncMock(return_value=mock_resp)
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)

    with patch("app.llm.httpx.AsyncClient", return_value=mock_client):
        result = await provider.generate(
            [{"role": "user", "content": "hello"}], temperature=0.7
        )
        assert result == "test response"
        mock_client.post.assert_called_once()


async def test_ollama_generate_empty_response():
    provider = OllamaProvider(base_url="http://localhost:11434", model="m")

    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = {}

    mock_client = AsyncMock()
    mock_client.post = AsyncMock(return_value=mock_resp)
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)

    with patch("app.llm.httpx.AsyncClient", return_value=mock_client):
        result = await provider.generate([{"role": "user", "content": "hello"}])
        assert result == ""


async def test_openai_provider_generate_success():
    provider = OpenAICompatibleProvider(
        api_key="sk-test", base_url="https://api.example.com/v1", model="gpt-4o"
    )

    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = {
        "choices": [{"message": {"content": "Hello from OpenAI!"}}]
    }

    mock_client = AsyncMock()
    mock_client.post = AsyncMock(return_value=mock_resp)
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)

    with patch("app.llm.httpx.AsyncClient", return_value=mock_client):
        result = await provider.generate(
            [{"role": "user", "content": "hello"}], temperature=0.5
        )
        assert result == "Hello from OpenAI!"
        mock_client.post.assert_called_once()
        call_args = mock_client.post.call_args
        assert call_args[0][0] == "https://api.example.com/v1/chat/completions"


async def test_openai_provider_sends_correct_headers():
    provider = OpenAICompatibleProvider(
        api_key="sk-my-secret-key",
        base_url="https://api.test.com/v1",
        model="gpt-4o-mini",
    )

    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = {"choices": [{"message": {"content": "ok"}}]}

    mock_client = AsyncMock()
    mock_client.post = AsyncMock(return_value=mock_resp)
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)

    with patch("app.llm.httpx.AsyncClient", return_value=mock_client):
        await provider.generate([{"role": "user", "content": "hi"}])
        call_kwargs = mock_client.post.call_args[1]
        assert call_kwargs["headers"]["Authorization"] == "Bearer sk-my-secret-key"
        assert call_kwargs["headers"]["Content-Type"] == "application/json"


async def test_openai_provider_empty_choices():
    provider = OpenAICompatibleProvider(api_key="sk-test", model="gpt-4o")

    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = {"choices": []}

    mock_client = AsyncMock()
    mock_client.post = AsyncMock(return_value=mock_resp)
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)

    with patch("app.llm.httpx.AsyncClient", return_value=mock_client):
        result = await provider.generate([{"role": "user", "content": "hello"}])
        assert result == ""


# ── main.py ──────────────────────────────────────────────────────────


async def test_lifespan_calls_init_db():
    from app.main import lifespan

    mock_app = MagicMock()
    mock_session = AsyncMock()
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = MagicMock()
    mock_session.execute = AsyncMock(return_value=mock_result)

    with (
        patch("app.main.init_db", new_callable=AsyncMock) as m,
        patch("app.database.async_session", return_value=mock_session),
        patch("app.services.config.ConfigService.seed_defaults", new_callable=AsyncMock),
    ):
        async with lifespan(mock_app):
            m.assert_called_once()


async def test_lifespan_retries_on_failure():
    from app.main import lifespan

    mock_app = MagicMock()
    call_count = 0

    async def failing_init():
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise ConnectionError("DB not ready")

    mock_session = AsyncMock()
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = MagicMock()
    mock_session.execute = AsyncMock(return_value=mock_result)

    with (
        patch("app.main.init_db", side_effect=failing_init),
        patch("asyncio.sleep", new_callable=AsyncMock) as mock_sleep,
        patch("app.database.async_session", return_value=mock_session),
        patch("app.services.config.ConfigService.seed_defaults", new_callable=AsyncMock),
    ):
        async with lifespan(mock_app):
            assert call_count == 3
        assert mock_sleep.call_count == 2


async def test_lifespan_raises_after_max_retries():
    from app.main import lifespan

    mock_app = MagicMock()

    with (
        patch("app.main.init_db", new_callable=AsyncMock, side_effect=ConnectionError("fail")),
        patch("asyncio.sleep", new_callable=AsyncMock),
    ):
        with pytest.raises(ConnectionError):
            async with lifespan(mock_app):
                pass


async def test_lifespan_creates_default_admin():
    from app.main import lifespan

    mock_app = MagicMock()
    mock_session = AsyncMock()
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_session.execute = AsyncMock(return_value=mock_result)
    mock_session.add = MagicMock()
    mock_session.commit = AsyncMock()

    with (
        patch("app.main.init_db", new_callable=AsyncMock),
        patch("app.database.async_session", return_value=mock_session),
        patch("app.services.config.ConfigService.seed_defaults", new_callable=AsyncMock),
    ):
        async with lifespan(mock_app):
            mock_session.add.assert_called_once()


async def test_lifespan_seeds_default_configs():
    from app.main import lifespan

    mock_app = MagicMock()
    mock_session = AsyncMock()
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = MagicMock()
    mock_session.execute = AsyncMock(return_value=mock_result)

    with (
        patch("app.main.init_db", new_callable=AsyncMock),
        patch("app.database.async_session", return_value=mock_session),
        patch("app.services.config.ConfigService.seed_defaults", new_callable=AsyncMock) as mock_seed,
    ):
        async with lifespan(mock_app):
            mock_seed.assert_called_once_with(mock_session)


async def test_generic_exception_handler():
    from app.main import generic_exception_handler

    resp = await generic_exception_handler(MagicMock(), RuntimeError("boom"))
    assert resp.status_code == 500
    body = json.loads(resp.body)
    assert body["code"] == 50000
    assert body["message"] == "Internal server error"
