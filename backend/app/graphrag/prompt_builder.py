from app.graphrag.schemas import TokenRiskProfile

SYSTEM_PROMPT = (
    "You are a risk analyst at SAVR, a retail investing platform. "
    "Ground every claim strictly in the provided on-chain data. "
    "Do not speculate or give investment advice. "
    "Keep your response under 300 words. Use Markdown formatting."
)


def build_user_prompt(profile: TokenRiskProfile) -> str:
    whales_text = "\n".join(
        f"  - {w.address[:10]}… ({w.label or 'unlabeled'}): {w.pct_of_supply:.2f}% of supply"
        for w in profile.top_whales
    )
    pools_text = "\n".join(
        f"  - {p.exchange_name or 'Unknown'} pool {p.address[:10]}…: ${p.tvl_usd:,.0f} TVL"
        for p in profile.pools
    )
    clusters_text = "\n".join(
        f"  - Cluster {c.cluster_id}: {c.size} wallets, {c.supply_pct:.2f}% of supply"
        for c in profile.notable_clusters
    ) or "  None detected"

    return f"""
## On-Chain Risk Data for {profile.token_symbol} ({profile.token_name})

**Composite Risk Score**: {profile.composite_score:.2f} / 1.00 — **{profile.risk_level.upper()}**
Computed at: {profile.analysis_timestamp}

### Whale Concentration (score: {profile.whale_score:.2f})
- Top non-exchange wallets hold **{profile.whale_share_pct:.1f}%** of supply
- Herfindahl-Hirschman Index (HHI): {profile.hhi:.6f}
- Total holders tracked: {profile.holder_count}
- Top wallets:
{whales_text or '  None'}

### Liquidity (score: {profile.liquidity_score:.2f})
- Total DEX TVL: **${profile.total_tvl_usd:,.0f}**
- Pool count: {profile.pool_count}
- Pool HHI: {profile.pool_hhi:.4f}
- Single largest LP controls **{profile.top_lp_share_pct:.1f}%** of liquidity
- Top pools:
{pools_text or '  None'}

### Exchange Dependency (score: {profile.exchange_score:.2f})
- Top exchange: **{profile.top_exchange_name or 'N/A'}** — {profile.top_exchange_tvl_share_pct:.1f}% of DEX TVL
- CEX-labeled wallets hold **{profile.cex_holder_pct:.1f}%** of supply

### Wallet Clustering (score: {profile.clustering_score:.2f})
- Suspicious clusters (≥3 wallets, >5% supply): **{profile.suspicious_cluster_count}**
- Largest cluster supply: **{profile.top_cluster_supply_pct:.1f}%**
- Notable clusters:
{clusters_text}

---
Based on this data, provide a structured analysis with:
1. What the overall risk level means for a retail investor
2. The single biggest risk factor with specific numbers
3. One concrete concern an investor should monitor
4. What the data would look like for a low-risk token (for comparison)
""".strip()
