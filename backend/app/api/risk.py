from fastapi import APIRouter, Depends, HTTPException
from neo4j import AsyncDriver
from app.db.neo4j_driver import get_driver
from app.graphrag.retriever import build_token_risk_profile
from app.graphrag.claude_client import get_explanation, invalidate_cache

router = APIRouter(prefix="/risk", tags=["risk"])


@router.get("/{address}")
async def get_risk_profile(address: str, driver: AsyncDriver = Depends(get_driver)):
    addr = address.lower()
    async with driver.session() as session:
        try:
            profile = await build_token_risk_profile(addr, session)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))
    return profile.model_dump()


@router.get("/{address}/explanation")
async def get_explanation_endpoint(
    address: str,
    regenerate: bool = False,
    driver: AsyncDriver = Depends(get_driver),
):
    addr = address.lower()
    if regenerate:
        invalidate_cache(addr)

    async with driver.session() as session:
        try:
            profile = await build_token_risk_profile(addr, session)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))

    explanation = await get_explanation(profile)
    return {
        "token_address": addr,
        "token_symbol": profile.token_symbol,
        "explanation": explanation,
        "composite_score": profile.composite_score,
        "risk_level": profile.risk_level,
        "analysis_timestamp": profile.analysis_timestamp,
    }


@router.get("/{address}/history")
async def get_risk_history(
    address: str,
    n: int = 30,
    driver: AsyncDriver = Depends(get_driver),
):
    """Placeholder — returns current snapshot as single-point history."""
    addr = address.lower()
    async with driver.session() as session:
        result = await session.run(
            """
            MATCH (t:Token {address: $address})
            RETURN t.composite_score AS composite_score,
                   t.risk_level AS risk_level,
                   t.metrics_computed_at AS computed_at
            """,
            address=addr,
        )
        row = await result.single()
    if not row:
        raise HTTPException(status_code=404, detail="Token not found")
    return [
        {
            "timestamp": row["computed_at"],
            "composite_score": row["composite_score"],
            "risk_level": row["risk_level"],
        }
    ]
