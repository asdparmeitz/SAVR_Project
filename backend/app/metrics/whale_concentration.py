from neo4j import AsyncSession


async def compute_whale_concentration(session: AsyncSession, token_address: str) -> dict:
    """Compute whale concentration score, excluding exchange/protocol wallets."""
    result = await session.run(
        """
        MATCH (w:Wallet)-[h:HOLDS]->(t:Token {address: $token_address})
        WHERE NOT EXISTS { (w)-[:LABELED_AS]->(:Entity {type: 'cex'}) }
          AND NOT EXISTS { (w)-[:LABELED_AS]->(:Entity {type: 'defi_protocol'}) }
        WITH w, h.pct_of_supply AS pct
        ORDER BY pct DESC
        LIMIT 50
        WITH collect(pct) AS pcts, count(w) AS holder_count
        WITH pcts,
             holder_count,
             reduce(s = 0.0, p IN pcts | s + p) AS whale_share,
             reduce(s = 0.0, p IN pcts | s + p * p) AS hhi
        RETURN whale_share, hhi, holder_count, pcts[0..5] AS top5_pcts
        """,
        token_address=token_address,
    )
    row = await result.single()
    if not row:
        return {"score": 0.0, "whale_share_pct": 0.0, "hhi": 0.0, "holder_count": 0}

    whale_share = float(row["whale_share"] or 0)
    hhi = float(row["hhi"] or 0)
    holder_count = int(row["holder_count"] or 0)
    score = min(1.0, whale_share * 0.6 + min(1.0, hhi * 500) * 0.4)

    return {
        "score": round(score, 4),
        "whale_share_pct": round(whale_share * 100, 2),
        "hhi": round(hhi, 6),
        "holder_count": holder_count,
    }


async def get_top_whales(session: AsyncSession, token_address: str, limit: int = 5) -> list[dict]:
    result = await session.run(
        """
        MATCH (w:Wallet)-[h:HOLDS]->(t:Token {address: $token_address})
        OPTIONAL MATCH (w)-[:LABELED_AS]->(e:Entity)
        RETURN w.address AS address,
               w.label AS label,
               e.name AS entity_name,
               e.type AS entity_type,
               h.pct_of_supply AS pct_of_supply,
               h.balance AS balance
        ORDER BY h.pct_of_supply DESC
        LIMIT $limit
        """,
        token_address=token_address,
        limit=limit,
    )
    rows = await result.data()
    return [
        {
            "address": r["address"],
            "label": r["label"] or r["entity_name"],
            "entity_type": r["entity_type"],
            "pct_of_supply": round(float(r["pct_of_supply"] or 0) * 100, 4),
        }
        for r in rows
    ]
