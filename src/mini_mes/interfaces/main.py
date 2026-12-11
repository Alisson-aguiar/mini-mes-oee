from contextlib import asynccontextmanager

from fastapi import FastAPI

from mini_mes.core.config import settings
from mini_mes.infrastructure.mqtt.client import mqtt_client
from mini_mes.interfaces.api.v1.oee import router as oee_router
from mini_mes.interfaces.api.v1.production import router as production_router
from mini_mes.interfaces.api.v1.quality import router as quality_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    mqtt_client.start()
    yield
    # Shutdown
    mqtt_client.stop()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(production_router, prefix="/api/v1")
app.include_router(oee_router, prefix="/api/v1")
app.include_router(quality_router, prefix="/api/v1")


@app.get("/health", tags=["Infra"])
async def health_check():
    """Endpoint de saúde — usado por orquestradores e CI."""
    return {
        "status": "ok",
        "app": settings.app_name,
        "env": settings.app_env,
    }
