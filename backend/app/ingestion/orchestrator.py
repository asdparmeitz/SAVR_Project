"""Per-token ingestion pipeline orchestrator."""
import asyncio
import logging
from neo4j import AsyncDriver

from app.ingestion import alchemy_client, etherscan_client, thegraph_client, neo4j_loader
from app.metrics.calculator import compute_all_metrics

logger = logging.getLogger(__name__)

# Status store for background jobs
_job_status: dict[str, dict] = {}


async def ingest_token(token_address: str, driver: AsyncDriver, job_id: str | None = None):
    addr = token_address.lower()
    if job_id:
        _job_status[job_id] = {"status": "running", "step": "metadata", "address": addr}

    def set_step(step: str):
        if job_id:
            _job_status[job_id]["step"] = step
        logger.info(f"[{addr[:8]}] {step}")

    try:
        # 1. Token metadata
        set_step("metadata")
        meta = await alchemy_client.fetch_token_metadata(addr)

        async with driver.session() as session:
            await neo4j_loader.upsert_token(session, meta)

        # 2. Holders snapshot
        set_step("holders")
        holders = await etherscan_client.fetch_top_holders(addr)
        # Compute pct_of_supply from raw balance / totalSupply (Moralis percentage field unreliable)
        total_supply_raw = float(meta.get("totalSupply", 0))
        if total_supply_raw > 0:
            for h in holders:
                h["pct_of_supply"] = h["balance"] / total_supply_raw
        async with driver.session() as session:
            await neo4j_loader.upsert_holders(session, addr, holders)

        # 3. Transfer history
        set_step("transfers")
        transfers = await etherscan_client.fetch_transfers(addr)
        async with driver.session() as session:
            await neo4j_loader.upsert_transfers(session, transfers)

        # 4. Liquidity pools (best-effort — external subgraph may be unavailable)
        set_step("liquidity")
        try:
            pools = await thegraph_client.fetch_pools_for_token(addr)
            async with driver.session() as session:
                await neo4j_loader.upsert_pools(session, pools)

            lp_tasks = [thegraph_client.fetch_top_lps(p["address"]) for p in pools[:5]]
            lp_results = await asyncio.gather(*lp_tasks, return_exceptions=True)
            all_lps = []
            for result in lp_results:
                if isinstance(result, list):
                    all_lps.extend(result)

            async with driver.session() as session:
                await neo4j_loader.upsert_lps(session, all_lps)
        except Exception as lp_exc:
            logger.warning(f"[{addr[:8]}] Liquidity step skipped: {lp_exc}")

        # 5. Entity labels
        set_step("entity_labels")
        async with driver.session() as session:
            await neo4j_loader.apply_entity_labels(session)

        # 6. Compute metrics
        set_step("metrics")
        async with driver.session() as session:
            await compute_all_metrics(session, addr)

        if job_id:
            _job_status[job_id] = {"status": "completed", "step": "done", "address": addr}
        logger.info(f"[{addr[:8]}] Ingestion complete")

    except Exception as exc:
        logger.exception(f"[{addr[:8]}] Ingestion failed: {exc}")
        if job_id:
            _job_status[job_id] = {"status": "failed", "step": "error", "error": str(exc), "address": addr}
        raise


def get_job_status(job_id: str) -> dict:
    return _job_status.get(job_id, {"status": "not_found"})
