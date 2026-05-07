import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import configs, dashboard, deployments, services
from src.core.config import settings
from src.core.database import create_tables
from src.services.k8s_client import K8sClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    app.state.k8s = K8sClient(enabled=settings.k8s_enabled)
    logger.info(f"K8s integration: {'enabled' if app.state.k8s.available else 'disabled/unavailable'}")
    yield


app = FastAPI(
    title="Developer Portal API",
    description=(
        "Internal developer portal for platform engineering. "
        "Register services, track deployments, manage per-environment configs, "
        "and get a live view of cluster health — all through a single API."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(services.router)
app.include_router(deployments.router)
app.include_router(configs.router)
app.include_router(dashboard.router)


@app.get("/health")
def health():
    return {"status": "ok"}
