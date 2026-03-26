from fastapi import APIRouter, Depends, HTTPException
from neo4j import AsyncDriver
from app.db.neo4j_driver import get_driver

router = APIRouter(prefix="/tokens", tags=["tokens"])


@router.get("")
async def list_tokens(driver: AsyncDriver = Depends(get_driver)):
    async with driver.session() as session:
        result = await session.run(
            """
            MATCH (t:Token)
            RETURN t.address AS address,
                   t.symbol AS symbol,
                   t.name AS name,
                   t.composite_score AS composite_score,
                   t.risk_level AS risk_level,
                   t.last_ingested AS last_ingested
            ORDER BY t.composite_score DESC
            """
        )
        rows = await result.data()
    return [
        {
            "address": r["address"],
            "symbol": r["symbol"],
            "name": r["name"],
            "composite_score": r["composite_score"],
            "risk_level": r["risk_level"],
            "last_ingested": r["last_ingested"],
        }
        for r in rows
    ]


@router.get("/{address}")
async def get_token(address: str, driver: AsyncDriver = Depends(get_driver)):
    from app.graphrag.retriever import build_token_risk_profile

    addr = address.lower()
    async with driver.session() as session:
        try:
            profile = await build_token_risk_profile(addr, session)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))
    return profile.model_dump()
