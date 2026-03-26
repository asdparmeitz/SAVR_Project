#!/usr/bin/env python3
"""CLI runner for ingestion pipeline. Usage: python scripts/run_ingestion.py [address|all]"""
import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from app.db.neo4j_driver import get_driver, close_driver
from app.ingestion.orchestrator import ingest_token
sys.path.insert(0, os.path.dirname(__file__))
from seed_tokens import TOKEN_REGISTRY


async def run(addresses: list[str]):
    driver = await get_driver()
    try:
        for addr in addresses:
            print(f"\n{'='*60}")
            print(f"Ingesting: {addr}")
            print(f"{'='*60}")
            await ingest_token(addr, driver)
            print(f"Done: {addr}")
    finally:
        await close_driver()


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "all":
        targets = [t["address"].lower() for t in TOKEN_REGISTRY]
        print(f"Ingesting all {len(targets)} tokens...")
    else:
        targets = [sys.argv[1].lower()]

    asyncio.run(run(targets))
