"""Assembles TokenRiskProfile from Neo4j for GraphRAG."""
from datetime import datetime, UTC
from neo4j import AsyncSession

from app.graphrag.schemas import TokenRiskProfile, WhaleInfo, PoolInfo, ClusterInfo
from app.metrics.whale_concentration import get_top_whales
from app.metrics.liquidity_concentration import get_top_pools


async def build_token_risk_profile(token_address: str, session: AsyncSession) -> TokenRiskProfile:
    addr = token_address.lower()

    # Read token metadata + all pre-computed metric fields in one query
    result = await session.run(
        """
        MATCH (t:Token {address: $address})
        RETURN t
        """,
        address=addr,
    )
    row = await result.single()
    if not row:
        raise ValueError(f"Token {addr} not found in graph")

    t = row["t"]

    # Lightweight detail queries (no GDS)
    top_whales = await get_top_whales(session, addr)
    top_pools = await get_top_pools(session, addr)

    whale_score = float(t.get("whale_score") or 0)
    liquidity_score = float(t.get("liquidity_score") or 0)
    exchange_score = float(t.get("exchange_score") or 0)
    clustering_score = float(t.get("clustering_score") or 0)
    composite = float(t.get("composite_score") or 0)

    def risk_level(s: float) -> str:
        return "low" if s < 0.3 else "medium" if s < 0.6 else "high" if s < 0.8 else "critical"

    return TokenRiskProfile(
        token_address=addr,
        token_symbol=t.get("symbol", ""),
        token_name=t.get("name", ""),
        total_supply=float(t.get("total_supply") or 0),
        analysis_timestamp=t.get("metrics_computed_at") or datetime.now(UTC).isoformat(),
        whale_score=whale_score,
        whale_share_pct=float(t.get("whale_share_pct") or 0),
        hhi=float(t.get("whale_hhi") or 0),
        holder_count=int(t.get("holder_count") or 0),
        top_whales=[WhaleInfo(**w) for w in top_whales],
        liquidity_score=liquidity_score,
        total_tvl_usd=float(t.get("total_tvl_usd") or 0),
        pool_count=int(t.get("pool_count") or 0),
        pool_hhi=float(t.get("pool_hhi") or 0),
        top_lp_share_pct=float(t.get("top_lp_share_pct") or 0),
        pools=[PoolInfo(**p) for p in top_pools],
        exchange_score=exchange_score,
        top_exchange_name=t.get("top_exchange_name"),
        top_exchange_tvl_share_pct=float(t.get("top_exchange_tvl_share_pct") or 0),
        cex_holder_pct=float(t.get("cex_holder_pct") or 0),
        clustering_score=clustering_score,
        suspicious_cluster_count=int(t.get("suspicious_cluster_count") or 0),
        top_cluster_supply_pct=float(t.get("top_cluster_supply_pct") or 0),
        notable_clusters=[],
        composite_score=round(composite, 4),
        risk_level=t.get("risk_level") or risk_level(composite),
    )
