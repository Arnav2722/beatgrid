from contextlib import asynccontextmanager
import traceback
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import create_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create DB tables
    create_tables()
    yield
    # Shutdown: nothing needed


def create_app() -> FastAPI:
    app = FastAPI(
        title="NEURALMIX AI",
        version=settings.app_version,
        description="AI-powered DJ music mixing platform",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers (imported lazily to avoid circular deps)
    from app.routers.health import router as health_router
    from app.routers.users import router as users_router
    from app.routers.songs import router as songs_router
    from app.routers.mixes import router as mixes_router
    from app.routers.ws import router as ws_router

    app.include_router(health_router, prefix="/api")
    app.include_router(users_router, prefix="/api")
    app.include_router(songs_router, prefix="/api")
    app.include_router(mixes_router, prefix="/api")
    app.include_router(ws_router)

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"detail": f"Internal error: {type(exc).__name__}: {exc}"},
        )

    return app


app = create_app()
