"""FastAPI application entrypoint for SpaceGuard AI."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.api.routes import router as api_router
from app.config import Settings, get_settings
from app.db.database import DatabaseManager
from app.services.aggregator import SpaceWeatherService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def create_app(settings: Settings | None = None) -> FastAPI:
    active_settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        db = DatabaseManager(active_settings.resolved_db_path)
        app.state.settings = active_settings
        app.state.db = db
        app.state.space_weather_service = SpaceWeatherService(active_settings, db)
        yield

    app = FastAPI(
        title="SpaceGuard AI API",
        description=(
            "AI-Powered Space Weather Monitoring, Intelligence & Impact Awareness API. "
            "Aggregates authentic NOAA SWPC and NASA DONKI telemetry with transparent plain-language interpretation."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    app.include_router(api_router)

    @app.get("/", include_in_schema=False)
    async def root_redirect() -> RedirectResponse:
        return RedirectResponse(url="/docs")

    return app


app = create_app()
