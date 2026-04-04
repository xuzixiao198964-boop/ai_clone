from app.services.config import ConfigService, DEFAULT_CONFIGS


async def test_seed_defaults_creates_configs(db_session):
    await ConfigService.seed_defaults(db_session)
    configs = await ConfigService.get_all(db_session)
    assert len(configs) == len(DEFAULT_CONFIGS)


async def test_seed_defaults_idempotent(db_session):
    await ConfigService.seed_defaults(db_session)
    await ConfigService.seed_defaults(db_session)
    configs = await ConfigService.get_all(db_session)
    assert len(configs) == len(DEFAULT_CONFIGS)


async def test_get_all_returns_all(db_session):
    await ConfigService.seed_defaults(db_session)
    configs = await ConfigService.get_all(db_session)
    keys = {c.key for c in configs}
    for dc in DEFAULT_CONFIGS:
        assert dc["key"] in keys


async def test_get_all_filters_by_category(db_session):
    await ConfigService.seed_defaults(db_session)
    llm_configs = await ConfigService.get_all(db_session, category="llm")
    expected = [d for d in DEFAULT_CONFIGS if d["category"] == "llm"]
    assert len(llm_configs) == len(expected)
    assert all(c.category == "llm" for c in llm_configs)

    sms_configs = await ConfigService.get_all(db_session, category="sms")
    expected_sms = [d for d in DEFAULT_CONFIGS if d["category"] == "sms"]
    assert len(sms_configs) == len(expected_sms)


async def test_get_value_returns_value(db_session):
    await ConfigService.seed_defaults(db_session)
    val = await ConfigService.get_value(db_session, "llm.provider")
    assert val == "mock"


async def test_get_value_returns_none_for_missing(db_session):
    await ConfigService.seed_defaults(db_session)
    val = await ConfigService.get_value(db_session, "nonexistent.key")
    assert val is None


async def test_batch_update_updates_values(db_session):
    await ConfigService.seed_defaults(db_session)
    items = [
        {"key": "llm.provider", "value": "openai"},
        {"key": "llm.model", "value": "gpt-4o"},
    ]
    updated = await ConfigService.batch_update(db_session, items, updated_by="test-user")
    assert len(updated) == 2
    assert await ConfigService.get_value(db_session, "llm.provider") == "openai"
    assert await ConfigService.get_value(db_session, "llm.model") == "gpt-4o"

    matching = [c for c in updated if c.key == "llm.provider"]
    assert matching[0].updated_by == "test-user"


async def test_batch_update_ignores_unknown_keys(db_session):
    await ConfigService.seed_defaults(db_session)
    items = [
        {"key": "llm.provider", "value": "ollama"},
        {"key": "totally.fake.key", "value": "ignored"},
    ]
    updated = await ConfigService.batch_update(db_session, items)
    assert len(updated) == 1
    assert updated[0].key == "llm.provider"
    assert updated[0].value == "ollama"
