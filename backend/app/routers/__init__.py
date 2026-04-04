from app.routers.admin import router as admin_router
from app.routers.auth import router as auth_router
from app.routers.conversations import router as conversations_router
from app.routers.data_mgmt import router as data_mgmt_router
from app.routers.emotions import router as emotions_router
from app.routers.ethics import router as ethics_router
from app.routers.growth import router as growth_router
from app.routers.knowledge import router as knowledge_router
from app.routers.mbti import router as mbti_router
from app.routers.memories import router as memories_router
from app.routers.onboarding_guide import router as onboarding_guide_router
from app.routers.personality import router as personality_router
from app.routers.proactive import router as proactive_router
from app.routers.user_model import router as user_model_router
from app.routers.users import router as users_router

all_routers = [
    auth_router,
    users_router,
    personality_router,
    mbti_router,
    user_model_router,
    onboarding_guide_router,
    conversations_router,
    memories_router,
    knowledge_router,
    emotions_router,
    proactive_router,
    growth_router,
    ethics_router,
    data_mgmt_router,
    admin_router,
]
