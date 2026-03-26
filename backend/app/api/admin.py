import uuid
from fastapi import APIRouter, BackgroundTasks, Depends
from neo4j import AsyncDriver
from app.db.neo4j_driver import get_driver
from app.ingestion.orchestrator import ingest_token, get_job_status

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/ingest/{address}")
async def trigger_ingestion(
    address: str,
    background_tasks: BackgroundTasks,
    driver: AsyncDriver = Depends(get_driver),
):
    job_id = str(uuid.uuid4())
    background_tasks.add_task(ingest_token, address.lower(), driver, job_id)
    return {"job_id": job_id, "status": "queued", "address": address.lower()}


@router.get("/ingest/status/{job_id}")
async def ingestion_status(job_id: str):
    return get_job_status(job_id)
