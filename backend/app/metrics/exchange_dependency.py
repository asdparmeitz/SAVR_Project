from neo4j import AsyncSession


async def compute_exchange_dependency(session: AsyncSession, token_address: str) -> dict:
    # Top single exchange TVL share
    exchange_result = await session.run(
        """
        MATCH (e:Exchange)-[:HOSTS_POOL]->(p:LiquidityPool)-[:POOLS]->(t:Token {address: $token_address})
        WITH e.name AS exchange_name, sum(p.tvl_usd) AS exchange_tvl
        WITH collect({name: exchange_name, tvl: exchange_tvl}) AS exchanges,
             sum(exchange_tvl) AS total_dex_tvl
        WHERE total_dex_tvl > 0
        WITH exchanges, total_dex_tvl,
             reduce(best = {name: '', tvl: 0.0}, ex IN exchanges |
               CASE WHEN ex.tvl > best.tvl THEN ex ELSE best END) AS top_ex
        RETURN top_ex.name AS top_exchange_name,
               top_ex.tvl / total_dex_tvl AS top_exchange_share,
               total_dex_tvl
        """,
        token_address=token_address,
    )
    ex_row = await exchange_result.single()

    # CEX holder percentage
    cex_result = await session.run(
        """
        MATCH (w:Wallet)-[h:HOLDS]->(t:Token {address: $token_address})
        MATCH (w)-[:LABELED_AS]->(e:Entity {type: 'cex'})
        RETURN sum(h.pct_of_supply) AS cex_holder_pct
        """,
        token_address=token_address,
    )
    cex_row = await cex_result.single()

    top_exchange_share = float((ex_row["top_exchange_share"] or 0)) if ex_row else 0.0
    cex_holder_pct = float((cex_row["cex_holder_pct"] or 0)) if cex_row else 0.0
    score = min(1.0, top_exchange_share * 0.6 + min(1.0, cex_holder_pct * 2) * 0.4)

    return {
        "score": round(score, 4),
        "top_exchange_name": ex_row["top_exchange_name"] if ex_row else None,
        "top_exchange_tvl_share_pct": round(top_exchange_share * 100, 2),
        "cex_holder_pct": round(cex_holder_pct * 100, 2),
    }
