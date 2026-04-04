from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import (
    BaseResponse,
    EventCreate,
    EventResponse,
    EventUpdate,
    OpinionCreate,
    OpinionResponse,
    OpinionUpdate,
    PersonCreate,
    PersonResponse,
    PersonUpdate,
    PreferenceCreate,
    PreferenceResponse,
    PreferenceUpdate,
)
from app.services.knowledge import KnowledgeService

router = APIRouter(prefix="/api/v1/knowledge", tags=["knowledge"])

# ── Persons ───────────────────────────────────────────────────────────


@router.post("/persons", response_model=BaseResponse[PersonResponse])
async def create_person(
    data: PersonCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    person = await KnowledgeService.create_person(db, user.id, data)
    return BaseResponse(data=PersonResponse.model_validate(person, from_attributes=True))


@router.get("/persons", response_model=BaseResponse[list[PersonResponse]])
async def list_persons(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    persons = await KnowledgeService.list_persons(db, user.id)
    return BaseResponse(
        data=[PersonResponse.model_validate(p, from_attributes=True) for p in persons]
    )


@router.get("/persons/{person_id}", response_model=BaseResponse[PersonResponse])
async def get_person(
    person_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    person = await KnowledgeService.get_person(db, user.id, person_id)
    return BaseResponse(data=PersonResponse.model_validate(person, from_attributes=True))


@router.put("/persons/{person_id}", response_model=BaseResponse[PersonResponse])
async def update_person(
    person_id: str,
    data: PersonUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    person = await KnowledgeService.update_person(db, user.id, person_id, data)
    return BaseResponse(data=PersonResponse.model_validate(person, from_attributes=True))


@router.delete("/persons/{person_id}", response_model=BaseResponse)
async def delete_person(
    person_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await KnowledgeService.delete_person(db, user.id, person_id)
    return BaseResponse(message="Person deleted")


# ── Events ────────────────────────────────────────────────────────────


@router.post("/events", response_model=BaseResponse[EventResponse])
async def create_event(
    data: EventCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    event = await KnowledgeService.create_event(db, user.id, data)
    return BaseResponse(data=EventResponse.model_validate(event, from_attributes=True))


@router.get("/events", response_model=BaseResponse[list[EventResponse]])
async def list_events(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    events = await KnowledgeService.list_events(db, user.id)
    return BaseResponse(
        data=[EventResponse.model_validate(e, from_attributes=True) for e in events]
    )


@router.get("/events/{event_id}", response_model=BaseResponse[EventResponse])
async def get_event(
    event_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    event = await KnowledgeService.get_event(db, user.id, event_id)
    return BaseResponse(data=EventResponse.model_validate(event, from_attributes=True))


@router.put("/events/{event_id}", response_model=BaseResponse[EventResponse])
async def update_event(
    event_id: str,
    data: EventUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    event = await KnowledgeService.update_event(db, user.id, event_id, data)
    return BaseResponse(data=EventResponse.model_validate(event, from_attributes=True))


@router.delete("/events/{event_id}", response_model=BaseResponse)
async def delete_event(
    event_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await KnowledgeService.delete_event(db, user.id, event_id)
    return BaseResponse(message="Event deleted")


# ── Preferences ───────────────────────────────────────────────────────


@router.post("/preferences", response_model=BaseResponse[PreferenceResponse])
async def create_preference(
    data: PreferenceCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    pref = await KnowledgeService.create_preference(db, user.id, data)
    return BaseResponse(data=PreferenceResponse.model_validate(pref, from_attributes=True))


@router.get("/preferences", response_model=BaseResponse[list[PreferenceResponse]])
async def list_preferences(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    prefs = await KnowledgeService.list_preferences(db, user.id)
    return BaseResponse(
        data=[PreferenceResponse.model_validate(p, from_attributes=True) for p in prefs]
    )


@router.get("/preferences/{pref_id}", response_model=BaseResponse[PreferenceResponse])
async def get_preference(
    pref_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    pref = await KnowledgeService.get_preference(db, user.id, pref_id)
    return BaseResponse(data=PreferenceResponse.model_validate(pref, from_attributes=True))


@router.put("/preferences/{pref_id}", response_model=BaseResponse[PreferenceResponse])
async def update_preference(
    pref_id: str,
    data: PreferenceUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    pref = await KnowledgeService.update_preference(db, user.id, pref_id, data)
    return BaseResponse(data=PreferenceResponse.model_validate(pref, from_attributes=True))


@router.delete("/preferences/{pref_id}", response_model=BaseResponse)
async def delete_preference(
    pref_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await KnowledgeService.delete_preference(db, user.id, pref_id)
    return BaseResponse(message="Preference deleted")


# ── Opinions ──────────────────────────────────────────────────────────


@router.post("/opinions", response_model=BaseResponse[OpinionResponse])
async def create_opinion(
    data: OpinionCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    opinion = await KnowledgeService.create_opinion(db, user.id, data)
    return BaseResponse(data=OpinionResponse.model_validate(opinion, from_attributes=True))


@router.get("/opinions", response_model=BaseResponse[list[OpinionResponse]])
async def list_opinions(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    opinions = await KnowledgeService.list_opinions(db, user.id)
    return BaseResponse(
        data=[OpinionResponse.model_validate(o, from_attributes=True) for o in opinions]
    )


@router.get("/opinions/{opinion_id}", response_model=BaseResponse[OpinionResponse])
async def get_opinion(
    opinion_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    opinion = await KnowledgeService.get_opinion(db, user.id, opinion_id)
    return BaseResponse(data=OpinionResponse.model_validate(opinion, from_attributes=True))


@router.put("/opinions/{opinion_id}", response_model=BaseResponse[OpinionResponse])
async def update_opinion(
    opinion_id: str,
    data: OpinionUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    opinion = await KnowledgeService.update_opinion(db, user.id, opinion_id, data)
    return BaseResponse(data=OpinionResponse.model_validate(opinion, from_attributes=True))


@router.delete("/opinions/{opinion_id}", response_model=BaseResponse)
async def delete_opinion(
    opinion_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await KnowledgeService.delete_opinion(db, user.id, opinion_id)
    return BaseResponse(message="Opinion deleted")
