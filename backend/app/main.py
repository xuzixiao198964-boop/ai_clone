from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import init_db
from app.routers import all_routers
from app.schemas import AppException, BaseResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    import asyncio

    from sqlalchemy import select

    from app.database import async_session
    from app.models import User
    from app.security import hash_password
    from app.services.config import ConfigService

    for attempt in range(30):
        try:
            await init_db()
            break
        except Exception:
            if attempt == 29:
                raise
            await asyncio.sleep(2)

    async with async_session() as db:
        result = await db.execute(
            select(User).where(User.role.in_(["admin", "super_admin"]))
        )
        if result.scalar_one_or_none() is None:
            admin = User(
                username="wsxzx",
                password_hash=hash_password("Xuzi-xiao198964"),
                nickname="系统管理员",
                role="super_admin",
                status="active",
            )
            db.add(admin)
            await db.commit()

        await ConfigService.seed_defaults(db)

    yield


app = FastAPI(
    title="AI Clone API",
    description="AI Clone backend – Phase 1: text-based LLM interaction",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content=BaseResponse(code=exc.code, message=exc.message).model_dump(),
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=BaseResponse(code=50000, message="Internal server error").model_dump(),
    )


for router in all_routers:
    app.include_router(router)


@app.get("/health", response_model=BaseResponse)
async def health_check():
    return BaseResponse(message="ok")
