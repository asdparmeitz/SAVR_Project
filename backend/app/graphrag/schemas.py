from datetime import datetime
from pydantic import BaseModel


class WhaleInfo(BaseModel):
    address: str
    label: str | None
    entity_type: str | None
    pct_of_supply: float


class PoolInfo(BaseModel):
    address: str
    tvl_usd: float
    fee_tier: int | None
    exchange_name: str | None


class ClusterInfo(BaseModel):
    cluster_id: str
    size: int
    supply_pct: float


class TokenRiskProfile(BaseModel):
    token_address: str
    token_symbol: str
    token_name: str
    total_supply: float
    analysis_timestamp: str

    # Whale
    whale_score: float
    whale_share_pct: float
    hhi: float
    holder_count: int
    top_whales: list[WhaleInfo]

    # Liquidity
    liquidity_score: float
    total_tvl_usd: float
    pool_count: int
    pool_hhi: float
    top_lp_share_pct: float
    pools: list[PoolInfo]

    # Exchange
    exchange_score: float
    top_exchange_name: str | None
    top_exchange_tvl_share_pct: float
    cex_holder_pct: float

    # Clustering
    clustering_score: float
    suspicious_cluster_count: int
    top_cluster_supply_pct: float
    notable_clusters: list[ClusterInfo]

    # Composite
    composite_score: float
    risk_level: str
