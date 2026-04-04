from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import SystemConfig

DEFAULT_CONFIGS = [
    {
        "key": "llm.provider",
        "value": "mock",
        "category": "llm",
        "label": "LLM 服务商",
        "description": "大语言模型提供商类型：mock（测试用）、ollama（本地部署）、openai（OpenAI兼容接口，适用于OpenAI/智谱/月之暗面/DeepSeek等）",
        "is_secret": False,
        "sort_order": 1,
    },
    {
        "key": "llm.api_key",
        "value": "",
        "category": "llm",
        "label": "LLM API Key",
        "description": "大语言模型 API 密钥（OpenAI、智谱GLM、月之暗面Moonshot、DeepSeek等）",
        "is_secret": True,
        "sort_order": 2,
    },
    {
        "key": "llm.base_url",
        "value": "https://api.openai.com/v1",
        "category": "llm",
        "label": "LLM API 地址",
        "description": "API基础地址。OpenAI: https://api.openai.com/v1 | 智谱: https://open.bigmodel.cn/api/paas/v4 | Moonshot: https://api.moonshot.cn/v1 | DeepSeek: https://api.deepseek.com/v1 | Ollama: http://localhost:11434",
        "is_secret": False,
        "sort_order": 3,
    },
    {
        "key": "llm.model",
        "value": "gpt-4o-mini",
        "category": "llm",
        "label": "LLM 模型名称",
        "description": "模型名称。OpenAI: gpt-4o/gpt-4o-mini | 智谱: glm-4-flash | Moonshot: moonshot-v1-8k | DeepSeek: deepseek-chat | Ollama: qwen2.5:7b",
        "is_secret": False,
        "sort_order": 4,
    },
    {
        "key": "llm.max_tokens",
        "value": "2048",
        "category": "llm",
        "label": "最大生成Token数",
        "description": "单次对话最大生成Token数量",
        "is_secret": False,
        "sort_order": 5,
    },
    {
        "key": "llm.temperature",
        "value": "0.7",
        "category": "llm",
        "label": "温度参数",
        "description": "生成随机性，0.0-2.0，值越高越随机",
        "is_secret": False,
        "sort_order": 6,
    },
    {
        "key": "system.site_name",
        "value": "AI Clone - 最懂你的AI数字分身",
        "category": "system",
        "label": "站点名称",
        "description": "系统显示名称",
        "is_secret": False,
        "sort_order": 1,
    },
    {
        "key": "system.registration_enabled",
        "value": "true",
        "category": "system",
        "label": "开放注册",
        "description": "是否允许新用户注册（true/false）",
        "is_secret": False,
        "sort_order": 2,
    },
    {
        "key": "sms.provider",
        "value": "",
        "category": "sms",
        "label": "短信服务商",
        "description": "短信服务提供商（aliyun/tencent），留空则不启用短信验证",
        "is_secret": False,
        "sort_order": 1,
    },
    {
        "key": "sms.api_key",
        "value": "",
        "category": "sms",
        "label": "短信 API Key",
        "description": "短信服务 AccessKeyId",
        "is_secret": True,
        "sort_order": 2,
    },
    {
        "key": "sms.api_secret",
        "value": "",
        "category": "sms",
        "label": "短信 API Secret",
        "description": "短信服务 AccessKeySecret",
        "is_secret": True,
        "sort_order": 3,
    },
    {
        "key": "storage.provider",
        "value": "",
        "category": "storage",
        "label": "对象存储服务商",
        "description": "对象存储提供商（minio/s3/oss），留空则使用本地存储",
        "is_secret": False,
        "sort_order": 1,
    },
    {
        "key": "storage.access_key",
        "value": "",
        "category": "storage",
        "label": "存储 Access Key",
        "description": "对象存储 AccessKey",
        "is_secret": True,
        "sort_order": 2,
    },
    {
        "key": "storage.secret_key",
        "value": "",
        "category": "storage",
        "label": "存储 Secret Key",
        "description": "对象存储 SecretKey",
        "is_secret": True,
        "sort_order": 3,
    },
    {
        "key": "storage.endpoint",
        "value": "",
        "category": "storage",
        "label": "存储服务地址",
        "description": "对象存储 Endpoint URL",
        "is_secret": False,
        "sort_order": 4,
    },
    {
        "key": "storage.bucket",
        "value": "aiclone",
        "category": "storage",
        "label": "存储桶名称",
        "description": "对象存储 Bucket 名称",
        "is_secret": False,
        "sort_order": 5,
    },
]


class ConfigService:
    @staticmethod
    async def seed_defaults(db: AsyncSession) -> None:
        for cfg in DEFAULT_CONFIGS:
            result = await db.execute(
                select(SystemConfig).where(SystemConfig.key == cfg["key"])
            )
            if result.scalar_one_or_none() is None:
                db.add(SystemConfig(**cfg))
        await db.commit()

    @staticmethod
    async def get_all(
        db: AsyncSession, category: str | None = None
    ) -> list[SystemConfig]:
        stmt = select(SystemConfig).order_by(
            SystemConfig.category, SystemConfig.sort_order
        )
        if category:
            stmt = stmt.where(SystemConfig.category == category)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def get_value(db: AsyncSession, key: str) -> str | None:
        result = await db.execute(
            select(SystemConfig).where(SystemConfig.key == key)
        )
        cfg = result.scalar_one_or_none()
        return cfg.value if cfg else None

    @staticmethod
    async def batch_update(
        db: AsyncSession,
        items: list[dict],
        updated_by: str | None = None,
    ) -> list[SystemConfig]:
        updated = []
        for item in items:
            result = await db.execute(
                select(SystemConfig).where(SystemConfig.key == item["key"])
            )
            cfg = result.scalar_one_or_none()
            if cfg is not None:
                cfg.value = item["value"]
                cfg.updated_by = updated_by
                cfg.updated_at = __import__("datetime").datetime.utcnow()
                updated.append(cfg)
        await db.commit()
        for c in updated:
            await db.refresh(c)
        return updated
