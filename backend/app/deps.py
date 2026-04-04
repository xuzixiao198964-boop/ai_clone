from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.llm import LLMProvider, MockLLMProvider, OllamaProvider, OpenAICompatibleProvider
from app.models import User
from app.schemas import AppException
from app.security import decode_token

bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    payload = decode_token(credentials.credentials)
    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise AppException(code=40102, message="User not found", status_code=401)
    if user.status != "active":
        raise AppException(code=40103, message="User account is not active", status_code=401)
    return user


async def get_current_admin(
    user: User = Depends(get_current_user),
) -> User:
    if user.role not in ("admin", "super_admin"):
        raise AppException(code=40301, message="Admin access required", status_code=403)
    return user


async def get_llm(db: AsyncSession = Depends(get_db)) -> LLMProvider:
    from app.services.config import ConfigService

    provider = await ConfigService.get_value(db, "llm.provider")
    if provider is None:
        provider = settings.LLM_PROVIDER

    if provider == "openai":
        api_key = await ConfigService.get_value(db, "llm.api_key") or ""
        base_url = await ConfigService.get_value(db, "llm.base_url") or "https://api.openai.com/v1"
        model = await ConfigService.get_value(db, "llm.model") or "gpt-4o-mini"
        max_tokens_str = await ConfigService.get_value(db, "llm.max_tokens") or "2048"
        temp_str = await ConfigService.get_value(db, "llm.temperature") or "0.7"
        if not api_key:
            return MockLLMProvider()
        return OpenAICompatibleProvider(
            api_key=api_key,
            base_url=base_url,
            model=model,
            max_tokens=int(max_tokens_str),
            temperature=float(temp_str),
        )

    if provider == "ollama":
        base_url = await ConfigService.get_value(db, "llm.base_url") or settings.OLLAMA_BASE_URL
        model = await ConfigService.get_value(db, "llm.model") or settings.OLLAMA_MODEL
        return OllamaProvider(base_url=base_url, model=model)

    return MockLLMProvider()
