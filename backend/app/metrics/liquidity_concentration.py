from neo4j import AsyncSession


async def compute_liquidity_concentration(session: AsyncSession, token_address: str) -> dict:
    result = await session.run(
        """
        MATCH (p:LiquidityPool)-[:POOLS]->(t:Token {address: $token_address})
        WITH collect(p) AS pools, sum(p.tvl_usd) AS total_tvl
        WHERE total_tvl > 0
        WITH pools, total_tvl,
             reduce(s = 0.0, p IN pools | s + (p.tvl_usd / total_tvl) * (p.tvl_usd / total_tvl)) AS pool_hhi,
             size(pools) AS pool_count
        RETURN total_tvl, pool_hhi, pool_count
        """,
        token_address=token_address,
    )
    pool_row = await result.single()

    lp_result = await session.run(
        """
        MATCH (p:LiquidityPool)-[:POOLS]->(t:Token {address: $token_address})
        WITH sum(p.tvl_usd) AS total_tvl
        WHERE total_tvl > 0
        MATCH (w:Wallet)-[lp:PROVIDES_LIQUIDITY]->(p2:LiquidityPool)-[:POOLS]->(t2:Token {address: $token_address})
        RETURN max(lp.usd_value) / total_tvl AS top_lp_share,
               total_tvl
        LIMIT 1
        """,
        token_address=token_address,
    )
    lp_row = await lp_result.single()

    if not pool_row:
        return {"score": 0.0, "total_tvl_usd": 0.0, "pool_count": 0, "top_lp_share_pct": 0.0, "pool_hhi": 0.0}

    total_tvl = float(pool_row["total_tvl"] or 0)
    pool_hhi = float(pool_row["pool_hhi"] or 0)
    pool_count = int(pool_row["pool_count"] or 0)
    top_lp_share = float((lp_row["top_lp_share"] or 0)) if lp_row else 0.0
    score = min(1.0, pool_hhi * 0.5 + min(1.0, top_lp_share) * 0.5)

    return {
        "score": round(score, 4),
        "total_tvl_usd": round(total_tvl, 2),
        "pool_count": pool_count,
        "pool_hhi": round(pool_hhi, 6),
        "top_lp_share_pct": round(top_lp_share * 100, 2),
    }


async def get_top_pools(session: AsyncSession, token_address: str, limit: int = 5) -> list[dict]:
    result = await session.run(
        """
        MATCH (e:Exchange)-[:HOSTS_POOL]->(p:LiquidityPool)-[:POOLS]->(t:Token {address: $token_address})
        RETURN p.address AS address,
               p.tvl_usd AS tvl_usd,
               p.fee_tier AS fee_tier,
               e.name AS exchange_name,
               p.token0 AS token0,
               p.token1 AS token1
        ORDER BY p.tvl_usd DESC
        LIMIT $limit
        """,
        token_address=token_address,
        limit=limit,
    )
    rows = await result.data()
    return [
        {
            "address": r["address"],
            "tvl_usd": float(r["tvl_usd"] or 0),
            "fee_tier": r["fee_tier"],
            "exchange_name": r["exchange_name"],
        }
        for r in rows
    ]
