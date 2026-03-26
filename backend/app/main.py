import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.neo4j_driver import get_driver, close_driver
from app.db.constraints import apply_constraints
from app.api import tokens, risk, graph, admin

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting SAVR backend...")
    driver = await get_driver()
    await apply_constraints(driver)
    logger.info("Neo4j constraints applied")
    yield
    await close_driver()
    logger.info("SAVR backend shut down")


app = FastAPI(
    title="SAVR Crypto Risk API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tokens.router, prefix="/api/v1")
app.include_router(risk.router, prefix="/api/v1")
app.include_router(graph.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "savr-backend"}
