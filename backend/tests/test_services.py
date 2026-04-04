from datetime import datetime, timedelta

import pytest

from app.models import User
from app.schemas import AppException
from app.security import create_access_token, create_refresh_token, hash_password


async def _make_user(db, username="testuser1", status="active", role="user"):
    user = User(
        username=username,
        password_hash=hash_password("pass123"),
        nickname="Test",
        status=status,
        role=role,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


# ── AuthService ──────────────────────────────────────────────────────


async def test_svc_auth_register(db_session):
    from app.schemas import RegisterRequest
    from app.services.auth import AuthService

    user = await AuthService.register(
        db_session, RegisterRequest(username="svcuser1", password="p")
    )
    assert user.username == "svcuser1"
    assert user.status == "active"


async def test_svc_auth_register_dup(db_session):
    from app.schemas import RegisterRequest
    from app.services.auth import AuthService

    await AuthService.register(
        db_session, RegisterRequest(username="svcuser1", password="p")
    )
    with pytest.raises(AppException) as exc:
        await AuthService.register(
            db_session, RegisterRequest(username="svcuser1", password="p2")
        )
    assert exc.value.code == 40001


async def test_svc_auth_login(db_session):
    from app.schemas import LoginRequest, RegisterRequest
    from app.services.auth import AuthService

    await AuthService.register(
        db_session, RegisterRequest(username="svcuser1", password="p")
    )
    user, access, refresh = await AuthService.login(
        db_session, LoginRequest(username="svcuser1", password="p")
    )
    assert user.username == "svcuser1"
    assert access and refresh


async def test_svc_auth_login_bad_pw(db_session):
    from app.schemas import LoginRequest, RegisterRequest
    from app.services.auth import AuthService

    await AuthService.register(
        db_session, RegisterRequest(username="svcuser1", password="p")
    )
    with pytest.raises(AppException) as exc:
        await AuthService.login(
            db_session, LoginRequest(username="svcuser1", password="wrong")
        )
    assert exc.value.code == 40002


async def test_svc_auth_login_nonexistent(db_session):
    from app.schemas import LoginRequest
    from app.services.auth import AuthService

    with pytest.raises(AppException) as exc:
        await AuthService.login(
            db_session, LoginRequest(username="nonexistent", password="p")
        )
    assert exc.value.code == 40002


async def test_svc_auth_login_inactive(db_session):
    from app.schemas import LoginRequest, RegisterRequest
    from app.services.auth import AuthService

    user = await AuthService.register(
        db_session, RegisterRequest(username="svcuser1", password="p")
    )
    user.status = "deactivated"
    await db_session.commit()

    with pytest.raises(AppException) as exc:
        await AuthService.login(
            db_session, LoginRequest(username="svcuser1", password="p")
        )
    assert exc.value.code == 40003


async def test_svc_auth_refresh(db_session):
    from app.schemas import RegisterRequest
    from app.services.auth import AuthService

    user = await AuthService.register(
        db_session, RegisterRequest(username="svcuser1", password="p")
    )
    token = create_refresh_token(user.id)
    access, refresh = await AuthService.refresh_token(db_session, token)
    assert access and refresh


async def test_svc_auth_refresh_wrong_type(db_session):
    from app.schemas import RegisterRequest
    from app.services.auth import AuthService

    user = await AuthService.register(
        db_session, RegisterRequest(username="svcuser1", password="p")
    )
    token = create_access_token(user.id, user.role)
    with pytest.raises(AppException) as exc:
        await AuthService.refresh_token(db_session, token)
    assert exc.value.code == 40104


async def test_svc_auth_refresh_user_gone(db_session):
    from app.services.auth import AuthService

    token = create_refresh_token("gone-id")
    with pytest.raises(AppException) as exc:
        await AuthService.refresh_token(db_session, token)
    assert exc.value.code == 40102


# ── UserService ──────────────────────────────────────────────────────


async def test_svc_user_get_profile(db_session):
    from app.services.user import UserService

    user = await _make_user(db_session)
    assert (await UserService.get_profile(db_session, user)) is user


async def test_svc_user_update_profile(db_session):
    from app.schemas import UserUpdateRequest
    from app.services.user import UserService

    user = await _make_user(db_session)
    updated = await UserService.update_profile(
        db_session, user, UserUpdateRequest(nickname="NewName")
    )
    assert updated.nickname == "NewName"


async def test_svc_user_change_password(db_session):
    from app.schemas import ChangePasswordRequest
    from app.services.user import UserService

    user = await _make_user(db_session)
    await UserService.change_password(
        db_session,
        user,
        ChangePasswordRequest(old_password="pass123", new_password="new456"),
    )


async def test_svc_user_change_password_wrong(db_session):
    from app.schemas import ChangePasswordRequest
    from app.services.user import UserService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await UserService.change_password(
            db_session,
            user,
            ChangePasswordRequest(old_password="wrong", new_password="new"),
        )
    assert exc.value.code == 40004


async def test_svc_user_deactivate(db_session):
    from app.services.user import UserService

    user = await _make_user(db_session)
    await UserService.deactivate(db_session, user)
    assert user.status == "deactivated"


# ── PersonalityService ───────────────────────────────────────────────


async def test_svc_personality_submit_new(db_session):
    from app.schemas import PersonalityTestSubmit
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    profile = await PersonalityService.submit_test(
        db_session,
        user.id,
        PersonalityTestSubmit(answers=[{"dimension": "openness", "score": 4}]),
    )
    assert profile.dimensions["openness"] == 0.8
    assert profile.version == 1


async def test_svc_personality_submit_update(db_session):
    from app.schemas import PersonalityTestSubmit
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    await PersonalityService.submit_test(
        db_session, user.id, PersonalityTestSubmit(answers=[])
    )
    profile = await PersonalityService.submit_test(
        db_session,
        user.id,
        PersonalityTestSubmit(answers=[{"dimension": "openness", "score": 5}]),
    )
    assert profile.version == 2
    assert profile.dimensions["openness"] == 1.0


async def test_svc_personality_get_profile(db_session):
    from app.schemas import PersonalityTestSubmit
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    await PersonalityService.submit_test(
        db_session, user.id, PersonalityTestSubmit(answers=[])
    )
    profile = await PersonalityService.get_profile(db_session, user.id)
    assert profile is not None


async def test_svc_personality_get_profile_missing(db_session):
    from app.services.personality import PersonalityService

    with pytest.raises(AppException) as exc:
        await PersonalityService.get_profile(db_session, "nonexistent")
    assert exc.value.code == 40401


async def test_svc_personality_update_profile(db_session):
    from app.schemas import PersonalityProfileUpdate, PersonalityTestSubmit
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    await PersonalityService.submit_test(
        db_session, user.id, PersonalityTestSubmit(answers=[])
    )
    profile = await PersonalityService.update_profile(
        db_session, user.id, PersonalityProfileUpdate(core_tags="creative")
    )
    assert profile.core_tags == "creative"


async def test_svc_personality_scenes_crud(db_session):
    from app.schemas import PersonalitySceneCreate, PersonalitySceneUpdate
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    assert await PersonalityService.list_scenes(db_session, user.id) == []

    scene = await PersonalityService.create_scene(
        db_session,
        user.id,
        PersonalitySceneCreate(scene_name="work", config={"tone": "formal"}),
    )
    assert scene.scene_name == "work"

    scenes = await PersonalityService.list_scenes(db_session, user.id)
    assert len(scenes) == 1

    updated = await PersonalityService.update_scene(
        db_session,
        user.id,
        scene.id,
        PersonalitySceneUpdate(scene_name="office"),
    )
    assert updated.scene_name == "office"

    await PersonalityService.delete_scene(db_session, user.id, scene.id)
    assert await PersonalityService.list_scenes(db_session, user.id) == []


async def test_svc_personality_update_scene_missing(db_session):
    from app.schemas import PersonalitySceneUpdate
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await PersonalityService.update_scene(
            db_session, user.id, "bad-id", PersonalitySceneUpdate(scene_name="x")
        )
    assert exc.value.code == 40402


async def test_svc_personality_delete_scene_missing(db_session):
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await PersonalityService.delete_scene(db_session, user.id, "bad-id")
    assert exc.value.code == 40402


# ── ChatService ──────────────────────────────────────────────────────


async def test_svc_chat_create_conversation(db_session):
    from app.schemas import ConversationCreate
    from app.services.chat import ChatService

    user = await _make_user(db_session)
    conv = await ChatService.create_conversation(
        db_session, user.id, ConversationCreate(title="T")
    )
    assert conv.title == "T"
    assert conv.scene == "daily"


async def test_svc_chat_list_conversations(db_session):
    from app.schemas import ConversationCreate
    from app.services.chat import ChatService

    user = await _make_user(db_session)
    await ChatService.create_conversation(
        db_session, user.id, ConversationCreate()
    )
    convs = await ChatService.list_conversations(db_session, user.id)
    assert len(convs) == 1


async def test_svc_chat_get_conversation_missing(db_session):
    from app.services.chat import ChatService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await ChatService._get_conversation(db_session, user.id, "missing")
    assert exc.value.code == 40403


async def test_svc_chat_system_prompt_no_profile(db_session):
    from app.services.chat import ChatService

    user = await _make_user(db_session)
    prompt = await ChatService._build_system_prompt(db_session, user.id)
    assert "AI clone" in prompt
    assert "Personality traits" not in prompt


async def test_svc_chat_system_prompt_with_profile(db_session):
    from app.schemas import PersonalityTestSubmit
    from app.services.chat import ChatService
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    await PersonalityService.submit_test(
        db_session,
        user.id,
        PersonalityTestSubmit(answers=[{"dimension": "openness", "score": 4}]),
    )
    profile = await PersonalityService.get_profile(db_session, user.id)
    profile.core_tags = "creative"
    profile.taboos = "politics"
    await db_session.commit()

    prompt = await ChatService._build_system_prompt(db_session, user.id)
    assert "openness" in prompt
    assert "creative" in prompt
    assert "politics" in prompt


async def test_svc_chat_system_prompt_profile_no_tags(db_session):
    from app.schemas import PersonalityTestSubmit
    from app.services.chat import ChatService
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    await PersonalityService.submit_test(
        db_session, user.id, PersonalityTestSubmit(answers=[])
    )

    prompt = await ChatService._build_system_prompt(db_session, user.id)
    assert "Personality traits" in prompt
    assert "Core tags" not in prompt
    assert "Avoid topics" not in prompt


async def test_svc_chat_send_message(db_session):
    from app.llm import MockLLMProvider
    from app.schemas import ConversationCreate, MessageCreate
    from app.services.chat import ChatService

    user = await _make_user(db_session)
    conv = await ChatService.create_conversation(
        db_session, user.id, ConversationCreate()
    )
    msg = await ChatService.send_message(
        db_session,
        user.id,
        conv.id,
        MessageCreate(content="Hello"),
        MockLLMProvider(),
    )
    assert msg.role == "assistant"
    assert msg.content == "This is a mock response from the AI clone."


async def test_svc_chat_get_messages(db_session):
    from app.llm import MockLLMProvider
    from app.schemas import ConversationCreate, MessageCreate
    from app.services.chat import ChatService

    user = await _make_user(db_session)
    conv = await ChatService.create_conversation(
        db_session, user.id, ConversationCreate()
    )
    await ChatService.send_message(
        db_session,
        user.id,
        conv.id,
        MessageCreate(content="Hi"),
        MockLLMProvider(),
    )
    msgs = await ChatService.get_messages(db_session, user.id, conv.id)
    assert len(msgs) == 2


async def test_svc_chat_get_messages_conv_missing(db_session):
    from app.services.chat import ChatService

    user = await _make_user(db_session)
    with pytest.raises(AppException):
        await ChatService.get_messages(db_session, user.id, "bad")


# ── MemoryService ────────────────────────────────────────────────────


async def test_svc_memory_crud(db_session):
    from app.schemas import MemoryCreate, MemoryUpdate
    from app.services.memory import MemoryService

    user = await _make_user(db_session)
    mem = await MemoryService.create(
        db_session, user.id, MemoryCreate(memory_type="episodic", content="test")
    )
    assert mem.content == "test"

    assert len(await MemoryService.list_all(db_session, user.id)) == 1

    got = await MemoryService.get_by_id(db_session, user.id, mem.id)
    assert got.id == mem.id

    updated = await MemoryService.update(
        db_session, user.id, mem.id, MemoryUpdate(content="updated")
    )
    assert updated.content == "updated"

    await MemoryService.delete(db_session, user.id, mem.id)
    with pytest.raises(AppException):
        await MemoryService.get_by_id(db_session, user.id, mem.id)


async def test_svc_memory_get_missing(db_session):
    from app.services.memory import MemoryService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await MemoryService.get_by_id(db_session, user.id, "missing")
    assert exc.value.code == 40401


async def test_svc_memory_search(db_session):
    from app.schemas import MemoryCreate, MemorySearch
    from app.services.memory import MemoryService

    user = await _make_user(db_session)
    await MemoryService.create(
        db_session,
        user.id,
        MemoryCreate(memory_type="episodic", content="beach trip"),
    )
    results = await MemoryService.search(
        db_session, user.id, MemorySearch(query="beach")
    )
    assert len(results) == 1


async def test_svc_memory_search_with_type(db_session):
    from app.schemas import MemoryCreate, MemorySearch
    from app.services.memory import MemoryService

    user = await _make_user(db_session)
    await MemoryService.create(
        db_session,
        user.id,
        MemoryCreate(memory_type="episodic", content="beach trip"),
    )
    await MemoryService.create(
        db_session,
        user.id,
        MemoryCreate(memory_type="semantic", content="beach facts"),
    )
    results = await MemoryService.search(
        db_session,
        user.id,
        MemorySearch(query="beach", memory_type="semantic"),
    )
    assert len(results) == 1
    assert results[0].memory_type == "semantic"


# ── KnowledgeService ────────────────────────────────────────────────


async def test_svc_knowledge_person_crud(db_session):
    from app.schemas import PersonCreate, PersonUpdate
    from app.services.knowledge import KnowledgeService

    user = await _make_user(db_session)
    person = await KnowledgeService.create_person(
        db_session, user.id, PersonCreate(name="Alice", relation_type="friend")
    )
    assert person.name == "Alice"

    assert len(await KnowledgeService.list_persons(db_session, user.id)) == 1

    got = await KnowledgeService.get_person(db_session, user.id, person.id)
    assert got.name == "Alice"

    updated = await KnowledgeService.update_person(
        db_session, user.id, person.id, PersonUpdate(closeness=5)
    )
    assert updated.closeness == 5

    await KnowledgeService.delete_person(db_session, user.id, person.id)
    with pytest.raises(AppException):
        await KnowledgeService.get_person(db_session, user.id, person.id)


async def test_svc_knowledge_person_not_found(db_session):
    from app.services.knowledge import KnowledgeService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await KnowledgeService.get_person(db_session, user.id, "bad")
    assert exc.value.code == 40401


async def test_svc_knowledge_event_crud(db_session):
    from app.schemas import EventCreate, EventUpdate
    from app.services.knowledge import KnowledgeService

    user = await _make_user(db_session)
    event = await KnowledgeService.create_event(
        db_session, user.id, EventCreate(title="Grad", category="edu")
    )
    assert event.title == "Grad"

    assert len(await KnowledgeService.list_events(db_session, user.id)) == 1

    got = await KnowledgeService.get_event(db_session, user.id, event.id)
    assert got.title == "Grad"

    updated = await KnowledgeService.update_event(
        db_session, user.id, event.id, EventUpdate(title="Graduation")
    )
    assert updated.title == "Graduation"

    await KnowledgeService.delete_event(db_session, user.id, event.id)
    with pytest.raises(AppException):
        await KnowledgeService.get_event(db_session, user.id, event.id)


async def test_svc_knowledge_event_not_found(db_session):
    from app.services.knowledge import KnowledgeService

    user = await _make_user(db_session)
    with pytest.raises(AppException):
        await KnowledgeService.get_event(db_session, user.id, "bad")


async def test_svc_knowledge_preference_crud(db_session):
    from app.schemas import PreferenceCreate, PreferenceUpdate
    from app.services.knowledge import KnowledgeService

    user = await _make_user(db_session)
    pref = await KnowledgeService.create_preference(
        db_session, user.id, PreferenceCreate(category="food", item="Sushi")
    )
    assert pref.item == "Sushi"

    assert len(await KnowledgeService.list_preferences(db_session, user.id)) == 1

    got = await KnowledgeService.get_preference(db_session, user.id, pref.id)
    assert got.item == "Sushi"

    updated = await KnowledgeService.update_preference(
        db_session, user.id, pref.id, PreferenceUpdate(attitude="love")
    )
    assert updated.attitude == "love"

    await KnowledgeService.delete_preference(db_session, user.id, pref.id)
    with pytest.raises(AppException):
        await KnowledgeService.get_preference(db_session, user.id, pref.id)


async def test_svc_knowledge_preference_not_found(db_session):
    from app.services.knowledge import KnowledgeService

    user = await _make_user(db_session)
    with pytest.raises(AppException):
        await KnowledgeService.get_preference(db_session, user.id, "bad")


async def test_svc_knowledge_opinion_crud(db_session):
    from app.schemas import OpinionCreate, OpinionUpdate
    from app.services.knowledge import KnowledgeService

    user = await _make_user(db_session)
    opinion = await KnowledgeService.create_opinion(
        db_session, user.id, OpinionCreate(topic="AI", stance="positive")
    )
    assert opinion.topic == "AI"

    assert len(await KnowledgeService.list_opinions(db_session, user.id)) == 1

    got = await KnowledgeService.get_opinion(db_session, user.id, opinion.id)
    assert got.topic == "AI"

    updated = await KnowledgeService.update_opinion(
        db_session, user.id, opinion.id, OpinionUpdate(stance="very positive")
    )
    assert updated.stance == "very positive"

    await KnowledgeService.delete_opinion(db_session, user.id, opinion.id)
    with pytest.raises(AppException):
        await KnowledgeService.get_opinion(db_session, user.id, opinion.id)


async def test_svc_knowledge_opinion_not_found(db_session):
    from app.services.knowledge import KnowledgeService

    user = await _make_user(db_session)
    with pytest.raises(AppException):
        await KnowledgeService.get_opinion(db_session, user.id, "bad")


# ── EmotionService ───────────────────────────────────────────────────


async def test_svc_emotion_analyze_positive():
    from app.services.emotion import EmotionService

    result = EmotionService.analyze_text("I am so happy and excited!")
    assert result["emotion_type"] == "positive"
    assert result["trigger"] is not None


async def test_svc_emotion_analyze_negative():
    from app.services.emotion import EmotionService

    result = EmotionService.analyze_text("I feel sad and terrible about this")
    assert result["emotion_type"] == "negative"
    assert result["trigger"] is not None


async def test_svc_emotion_analyze_neutral():
    from app.services.emotion import EmotionService

    result = EmotionService.analyze_text("The sky is blue")
    assert result["emotion_type"] == "neutral"
    assert result["trigger"] is None


async def test_svc_emotion_analyze_short_positive():
    from app.services.emotion import EmotionService

    result = EmotionService.analyze_text("happy joy")
    assert result["emotion_type"] == "positive"
    assert result["trigger"] is None


async def test_svc_emotion_create_record(db_session):
    from app.services.emotion import EmotionService

    user = await _make_user(db_session)
    record = await EmotionService.create_record(
        db_session, user.id, "positive", 0.8, 0.9, "happy day"
    )
    assert record.emotion_type == "positive"


async def test_svc_emotion_get_trend(db_session):
    from app.services.emotion import EmotionService

    user = await _make_user(db_session)
    await EmotionService.create_record(db_session, user.id, "positive", 0.8, 0.9)
    records = await EmotionService.get_trend(db_session, user.id, 7)
    assert len(records) == 1


async def test_svc_emotion_list_records(db_session):
    from app.services.emotion import EmotionService

    user = await _make_user(db_session)
    await EmotionService.create_record(db_session, user.id, "neutral", 0.3, 0.5)
    records = await EmotionService.list_records(db_session, user.id)
    assert len(records) == 1


# ── ProactiveService ────────────────────────────────────────────────


async def test_svc_proactive_rules_crud(db_session):
    from app.schemas import ProactiveSettingsUpdate
    from app.services.proactive import ProactiveService

    user = await _make_user(db_session)
    assert await ProactiveService.list_rules(db_session, user.id) == []

    rule = await ProactiveService.create_rule(
        db_session,
        user.id,
        ProactiveSettingsUpdate(rule_type="greeting", config={"time": "09:00"}),
    )
    assert rule.rule_type == "greeting"

    assert len(await ProactiveService.list_rules(db_session, user.id)) == 1

    updated = await ProactiveService.update_rule(
        db_session,
        user.id,
        rule.id,
        ProactiveSettingsUpdate(rule_type="reminder", config={}),
    )
    assert updated.rule_type == "reminder"

    await ProactiveService.delete_rule(db_session, user.id, rule.id)
    assert await ProactiveService.list_rules(db_session, user.id) == []


async def test_svc_proactive_update_rule_missing(db_session):
    from app.schemas import ProactiveSettingsUpdate
    from app.services.proactive import ProactiveService

    user = await _make_user(db_session)
    with pytest.raises(AppException):
        await ProactiveService.update_rule(
            db_session,
            user.id,
            "bad",
            ProactiveSettingsUpdate(rule_type="x", config={}),
        )


async def test_svc_proactive_delete_rule_missing(db_session):
    from app.services.proactive import ProactiveService

    user = await _make_user(db_session)
    with pytest.raises(AppException):
        await ProactiveService.delete_rule(db_session, user.id, "bad")


async def test_svc_proactive_list_messages(db_session):
    from app.services.proactive import ProactiveService

    user = await _make_user(db_session)
    assert await ProactiveService.list_messages(db_session, user.id) == []


# ── GrowthService ───────────────────────────────────────────────────


async def test_svc_growth_create_snapshot(db_session):
    from app.schemas import SnapshotCreate
    from app.services.growth import GrowthService

    user = await _make_user(db_session)
    snapshot = await GrowthService.create_snapshot(
        db_session, user.id, SnapshotCreate(label="S1")
    )
    assert snapshot.label == "S1"
    assert snapshot.memory_count == 0


async def test_svc_growth_create_snapshot_with_data(db_session):
    from app.schemas import (
        MemoryCreate,
        PersonalityTestSubmit,
        PersonCreate,
        SnapshotCreate,
    )
    from app.services.growth import GrowthService
    from app.services.knowledge import KnowledgeService
    from app.services.memory import MemoryService
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    await PersonalityService.submit_test(
        db_session,
        user.id,
        PersonalityTestSubmit(answers=[{"dimension": "openness", "score": 4}]),
    )
    await MemoryService.create(
        db_session,
        user.id,
        MemoryCreate(memory_type="episodic", content="test"),
    )
    await KnowledgeService.create_person(
        db_session,
        user.id,
        PersonCreate(name="Alice", relation_type="friend"),
    )
    snapshot = await GrowthService.create_snapshot(
        db_session, user.id, SnapshotCreate(label="S1")
    )
    assert snapshot.memory_count == 1
    assert snapshot.knowledge_count >= 1
    assert snapshot.personality_data is not None


async def test_svc_growth_list_snapshots(db_session):
    from app.schemas import SnapshotCreate
    from app.services.growth import GrowthService

    user = await _make_user(db_session)
    await GrowthService.create_snapshot(
        db_session, user.id, SnapshotCreate(label="S1")
    )
    assert len(await GrowthService.list_snapshots(db_session, user.id)) == 1


async def test_svc_growth_capsule_crud(db_session):
    from app.schemas import CapsuleCreate
    from app.services.growth import GrowthService

    user = await _make_user(db_session)
    capsule = await GrowthService.create_capsule(
        db_session,
        user.id,
        CapsuleCreate(
            content="Future me",
            unlock_date=datetime.utcnow() + timedelta(days=30),
        ),
    )
    assert capsule.content == "Future me"
    assert capsule.is_unlocked is False

    capsules = await GrowthService.list_capsules(db_session, user.id)
    assert len(capsules) == 1


async def test_svc_growth_unlock_capsule(db_session):
    from app.schemas import CapsuleCreate
    from app.services.growth import GrowthService

    user = await _make_user(db_session)
    capsule = await GrowthService.create_capsule(
        db_session,
        user.id,
        CapsuleCreate(
            content="Past",
            unlock_date=datetime.utcnow() - timedelta(days=1),
        ),
    )
    unlocked = await GrowthService.unlock_capsule(
        db_session, user.id, capsule.id
    )
    assert unlocked.is_unlocked is True


async def test_svc_growth_unlock_missing(db_session):
    from app.services.growth import GrowthService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await GrowthService.unlock_capsule(db_session, user.id, "bad")
    assert exc.value.code == 40401


async def test_svc_growth_unlock_already(db_session):
    from app.schemas import CapsuleCreate
    from app.services.growth import GrowthService

    user = await _make_user(db_session)
    capsule = await GrowthService.create_capsule(
        db_session,
        user.id,
        CapsuleCreate(
            content="Past",
            unlock_date=datetime.utcnow() - timedelta(days=1),
        ),
    )
    await GrowthService.unlock_capsule(db_session, user.id, capsule.id)
    with pytest.raises(AppException) as exc:
        await GrowthService.unlock_capsule(db_session, user.id, capsule.id)
    assert exc.value.code == 40005


async def test_svc_growth_unlock_too_early(db_session):
    from app.schemas import CapsuleCreate
    from app.services.growth import GrowthService

    user = await _make_user(db_session)
    capsule = await GrowthService.create_capsule(
        db_session,
        user.id,
        CapsuleCreate(
            content="Future",
            unlock_date=datetime.utcnow() + timedelta(days=30),
        ),
    )
    with pytest.raises(AppException) as exc:
        await GrowthService.unlock_capsule(db_session, user.id, capsule.id)
    assert exc.value.code == 40006


async def test_svc_growth_archive_with_changes(db_session):
    from app.schemas import PersonalityTestSubmit, SnapshotCreate
    from app.services.growth import GrowthService
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    await PersonalityService.submit_test(
        db_session,
        user.id,
        PersonalityTestSubmit(answers=[{"dimension": "openness", "score": 3}]),
    )
    await GrowthService.create_snapshot(
        db_session, user.id, SnapshotCreate(label="A")
    )
    await PersonalityService.submit_test(
        db_session,
        user.id,
        PersonalityTestSubmit(answers=[{"dimension": "openness", "score": 5}]),
    )
    await GrowthService.create_snapshot(
        db_session, user.id, SnapshotCreate(label="B")
    )

    archive = await GrowthService.get_archive(db_session, user.id)
    assert len(archive["snapshots"]) == 2
    assert len(archive["personality_changes"]) >= 1


async def test_svc_growth_archive_empty(db_session):
    from app.services.growth import GrowthService

    user = await _make_user(db_session)
    archive = await GrowthService.get_archive(db_session, user.id)
    assert archive["snapshots"] == []
    assert archive["personality_changes"] == []


async def test_svc_growth_archive_no_personality_change(db_session):
    from app.schemas import PersonalityTestSubmit, SnapshotCreate
    from app.services.growth import GrowthService
    from app.services.personality import PersonalityService

    user = await _make_user(db_session)
    await PersonalityService.submit_test(
        db_session,
        user.id,
        PersonalityTestSubmit(answers=[{"dimension": "openness", "score": 3}]),
    )
    await GrowthService.create_snapshot(
        db_session, user.id, SnapshotCreate(label="A")
    )
    await GrowthService.create_snapshot(
        db_session, user.id, SnapshotCreate(label="B")
    )

    archive = await GrowthService.get_archive(db_session, user.id)
    assert len(archive["snapshots"]) == 2
    assert archive["personality_changes"] == []


# ── EthicsService ───────────────────────────────────────────────────


async def test_svc_ethics_will_lifecycle(db_session):
    from app.schemas import WillUpdate
    from app.services.ethics import EthicsService

    user = await _make_user(db_session)
    assert await EthicsService.get_will(db_session, user.id) is None

    will = await EthicsService.create_or_update_will(
        db_session, user.id, WillUpdate(action="freeze", trigger_type="inactivity")
    )
    assert will.action == "freeze"

    updated = await EthicsService.create_or_update_will(
        db_session,
        user.id,
        WillUpdate(action="delete", trigger_type="manual"),
    )
    assert updated.action == "delete"


async def test_svc_ethics_heirs_crud(db_session):
    from app.schemas import HeirCreate, HeirUpdate, WillUpdate
    from app.services.ethics import EthicsService

    user = await _make_user(db_session)
    await EthicsService.create_or_update_will(
        db_session, user.id, WillUpdate(action="freeze", trigger_type="inactivity")
    )
    assert await EthicsService.list_heirs(db_session, user.id) == []

    heir = await EthicsService.add_heir(
        db_session,
        user.id,
        HeirCreate(name="John", contact="john@example.com"),
    )
    assert heir.name == "John"

    assert len(await EthicsService.list_heirs(db_session, user.id)) == 1

    updated = await EthicsService.update_heir(
        db_session, user.id, heir.id, HeirUpdate(name="John Doe")
    )
    assert updated.name == "John Doe"

    await EthicsService.remove_heir(db_session, user.id, heir.id)
    with pytest.raises(AppException):
        await EthicsService._get_heir(db_session, user.id, heir.id)


async def test_svc_ethics_add_heir_no_will(db_session):
    from app.schemas import HeirCreate
    from app.services.ethics import EthicsService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await EthicsService.add_heir(
            db_session,
            user.id,
            HeirCreate(name="J", contact="j@e.com"),
        )
    assert exc.value.code == 40007


async def test_svc_ethics_get_heir_missing(db_session):
    from app.services.ethics import EthicsService

    user = await _make_user(db_session)
    with pytest.raises(AppException) as exc:
        await EthicsService._get_heir(db_session, user.id, "bad")
    assert exc.value.code == 40401


# ── AdminService ────────────────────────────────────────────────────


async def test_svc_admin_list_users(db_session):
    from app.services.admin import AdminService

    await _make_user(db_session)
    users = await AdminService.list_users(db_session)
    assert len(users) >= 1


async def test_svc_admin_get_user(db_session):
    from app.services.admin import AdminService

    user = await _make_user(db_session)
    detail = await AdminService.get_user_detail(db_session, user.id)
    assert detail.id == user.id


async def test_svc_admin_get_user_missing(db_session):
    from app.services.admin import AdminService

    with pytest.raises(AppException) as exc:
        await AdminService.get_user_detail(db_session, "bad")
    assert exc.value.code == 40401


async def test_svc_admin_toggle_status(db_session):
    from app.services.admin import AdminService

    user = await _make_user(db_session)
    updated = await AdminService.toggle_user_status(
        db_session, user.id, "suspended"
    )
    assert updated.status == "suspended"


async def test_svc_admin_api_key_lifecycle(db_session):
    from app.schemas import ApiKeyCreate
    from app.services.admin import AdminService

    assert await AdminService.list_api_keys(db_session) == []

    user = await _make_user(db_session)
    key, raw = await AdminService.create_api_key(
        db_session, user.id, ApiKeyCreate(name="Test")
    )
    assert key.name == "Test"
    assert raw

    assert len(await AdminService.list_api_keys(db_session)) == 1

    await AdminService.revoke_api_key(db_session, key.id)


async def test_svc_admin_revoke_key_missing(db_session):
    from app.services.admin import AdminService

    with pytest.raises(AppException):
        await AdminService.revoke_api_key(db_session, "bad")


async def test_svc_admin_audit_logs(db_session):
    from app.services.admin import AdminService

    assert await AdminService.list_audit_logs(db_session) == []

    user = await _make_user(db_session)
    log = await AdminService.create_audit_log(
        db_session,
        user_id=user.id,
        action="test_action",
        resource_type="test",
        resource_id="r1",
        detail={"key": "value"},
        ip_address="127.0.0.1",
    )
    assert log.action == "test_action"
    assert len(await AdminService.list_audit_logs(db_session)) == 1


# ── DataService ──────────────────────────────────────────────────────


async def test_svc_data_import_lifecycle(db_session):
    from app.services.data import DataService

    user = await _make_user(db_session)
    record = await DataService.create_import_record(
        db_session, user.id, "test.txt", "text/plain", 100
    )
    assert record.file_name == "test.txt"
    assert record.status == "pending"

    imports = await DataService.list_imports(db_session, user.id)
    assert len(imports) == 1


async def test_svc_data_update_status_completed(db_session):
    from app.services.data import DataService

    user = await _make_user(db_session)
    record = await DataService.create_import_record(
        db_session, user.id, "f.csv", "text/csv", 50
    )
    updated = await DataService.update_import_status(
        db_session, record.id, "completed", result_data={"rows": 10}
    )
    assert updated.status == "completed"
    assert updated.result == {"rows": 10}
    assert updated.completed_at is not None


async def test_svc_data_update_status_failed(db_session):
    from app.services.data import DataService

    user = await _make_user(db_session)
    record = await DataService.create_import_record(
        db_session, user.id, "f.csv", "text/csv", 50
    )
    updated = await DataService.update_import_status(
        db_session, record.id, "failed", error_message="Parse error"
    )
    assert updated.status == "failed"
    assert updated.error_message == "Parse error"
    assert updated.completed_at is not None


async def test_svc_data_update_status_processing(db_session):
    from app.services.data import DataService

    user = await _make_user(db_session)
    record = await DataService.create_import_record(
        db_session, user.id, "f.csv", "text/csv", 50
    )
    updated = await DataService.update_import_status(
        db_session, record.id, "processing"
    )
    assert updated.status == "processing"
    assert updated.completed_at is None


async def test_svc_data_update_status_missing(db_session):
    from app.services.data import DataService

    with pytest.raises(AppException) as exc:
        await DataService.update_import_status(db_session, "bad", "completed")
    assert exc.value.code == 40401
