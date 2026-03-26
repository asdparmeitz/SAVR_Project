"""Orchestrates all metric computations and persists composite score to Token node."""
import logging
from datetime import datetime, UTC
from neo4j import AsyncSession

from app.metrics.whale_concentration import compute_whale_concentration
from app.metrics.liquidity_concentration import compute_liquidity_concentration
from app.metrics.exchange_dependency import compute_exchange_dependency
from app.metrics.wallet_clustering import compute_wallet_clustering

logger = logging.getLogger(__name__)

WEIGHTS = {"whale": 0.35, "liquidity": 0.25, "exchange": 0.20, "clustering": 0.20}


def risk_level(score: float) -> str:
    if score < 0.3:
        return "low"
    elif score < 0.6:
        return "medium"
    elif score < 0.8:
        return "high"
    return "critical"


async def compute_all_metrics(session: AsyncSession, token_address: str) -> dict:
    logger.info(f"Computing metrics for {token_address}")

    whale = await compute_whale_concentration(session, token_address)
    liquidity = await compute_liquidity_concentration(session, token_address)
    exchange = await compute_exchange_dependency(session, token_address)
    clustering = await compute_wallet_clustering(session, token_address)

    composite = (
        whale["score"] * WEIGHTS["whale"]
        + liquidity["score"] * WEIGHTS["liquidity"]
        + exchange["score"] * WEIGHTS["exchange"]
        + clustering["score"] * WEIGHTS["clustering"]
    )
    composite = round(composite, 4)
    level = risk_level(composite)

    # Persist all metric details to Token node
    await session.run(
        """
        MATCH (t:Token {address: $address})
        SET t.whale_score = $whale_score,
            t.whale_share_pct = $whale_share_pct,
            t.whale_hhi = $whale_hhi,
            t.holder_count = $holder_count,
            t.liquidity_score = $liquidity_score,
            t.total_tvl_usd = $total_tvl_usd,
            t.pool_count = $pool_count,
            t.pool_hhi = $pool_hhi,
            t.top_lp_share_pct = $top_lp_share_pct,
            t.exchange_score = $exchange_score,
            t.top_exchange_name = $top_exchange_name,
            t.top_exchange_tvl_share_pct = $top_exchange_tvl_share_pct,
            t.cex_holder_pct = $cex_holder_pct,
            t.clustering_score = $clustering_score,
            t.suspicious_cluster_count = $suspicious_cluster_count,
            t.top_cluster_supply_pct = $top_cluster_supply_pct,
            t.composite_score = $composite_score,
            t.risk_level = $risk_level,
            t.metrics_computed_at = $computed_at
        """,
        address=token_address,
        whale_score=whale["score"],
        whale_share_pct=whale.get("whale_share_pct", 0.0),
        whale_hhi=whale.get("hhi", 0.0),
        holder_count=whale.get("holder_count", 0),
        liquidity_score=liquidity["score"],
        total_tvl_usd=liquidity.get("total_tvl_usd", 0.0),
        pool_count=liquidity.get("pool_count", 0),
        pool_hhi=liquidity.get("pool_hhi", 0.0),
        top_lp_share_pct=liquidity.get("top_lp_share_pct", 0.0),
        exchange_score=exchange["score"],
        top_exchange_name=exchange.get("top_exchange_name"),
        top_exchange_tvl_share_pct=exchange.get("top_exchange_tvl_share_pct", 0.0),
        cex_holder_pct=exchange.get("cex_holder_pct", 0.0),
        clustering_score=clustering["score"],
        suspicious_cluster_count=clustering.get("suspicious_cluster_count", 0),
        top_cluster_supply_pct=clustering.get("top_cluster_supply_pct", 0.0),
        composite_score=composite,
        risk_level=level,
        computed_at=datetime.now(UTC).isoformat(),
    )

    return {
        "whale": whale,
        "liquidity": liquidity,
        "exchange": exchange,
        "clustering": clustering,
        "composite_score": composite,
        "risk_level": level,
    }
