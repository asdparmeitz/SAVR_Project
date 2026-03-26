"""WCC-based wallet clustering via Neo4j GDS."""
import logging
from neo4j import AsyncSession

logger = logging.getLogger(__name__)

GRAPH_NAME_PREFIX = "savr_wcc_"


async def compute_wallet_clustering(session: AsyncSession, token_address: str) -> dict:
    graph_name = f"{GRAPH_NAME_PREFIX}{token_address[:8]}"

    # Drop any existing projected graph
    try:
        await session.run("CALL gds.graph.drop($name, false)", name=graph_name)
    except Exception:
        pass

    # Check if there are enough wallets and transfers to run GDS
    count_result = await session.run(
        """
        MATCH (w:Wallet)-[:TRANSFERRED {token_address: $token_address}]->(:Wallet)
        RETURN count(w) AS edge_count
        """,
        token_address=token_address,
    )
    count_row = await count_result.single()
    edge_count = int((count_row["edge_count"] or 0)) if count_row else 0

    if edge_count < 2:
        logger.warning(f"Not enough transfer edges for WCC on {token_address} ({edge_count}). Skipping GDS.")
        return {
            "score": 0.0,
            "suspicious_cluster_count": 0,
            "top_cluster_supply_pct": 0.0,
            "notable_clusters": [],
        }

    try:
        # Project in-memory graph
        await session.run(
            """
            CALL gds.graph.project.cypher(
                $graph_name,
                'MATCH (w:Wallet) RETURN id(w) AS id',
                'MATCH (a:Wallet)-[r:TRANSFERRED {token_address: $token_address}]->(b:Wallet) RETURN id(a) AS source, id(b) AS target, r.amount AS amount',
                {parameters: {token_address: $token_address}}
            )
            """,
            graph_name=graph_name,
            token_address=token_address,
        )

        # Run WCC
        await session.run(
            "CALL gds.wcc.write($graph_name, {writeProperty: 'wcc_component_id'})",
            graph_name=graph_name,
        )
    except Exception as e:
        logger.warning(f"GDS WCC failed for {token_address}: {e}. Falling back to degree-based approximation.")
        return await _fallback_clustering(session, token_address)
    finally:
        try:
            await session.run("CALL gds.graph.drop($name, false)", name=graph_name)
        except Exception:
            pass

    return await _aggregate_clusters(session, token_address)


async def _fallback_clustering(session: AsyncSession, token_address: str) -> dict:
    """Simple degree-based approximation when GDS is unavailable."""
    result = await session.run(
        """
        MATCH (w:Wallet)-[:TRANSFERRED {token_address: $token_address}]->(w2:Wallet)
        WITH w, count(w2) AS out_degree
        WHERE out_degree >= 3
        WITH collect(w.address) AS suspicious_wallets, count(w) AS suspicious_count
        RETURN suspicious_count,
               suspicious_count * 0.05 AS approx_top_cluster_pct
        """,
        token_address=token_address,
    )
    row = await result.single()
    suspicious_count = int((row["suspicious_count"] or 0)) if row else 0
    top_pct = float((row["approx_top_cluster_pct"] or 0)) if row else 0.0
    score = min(1.0, top_pct * 0.7 + suspicious_count * 0.05)
    return {
        "score": round(score, 4),
        "suspicious_cluster_count": suspicious_count,
        "top_cluster_supply_pct": round(top_pct * 100, 2),
        "notable_clusters": [],
    }


async def _aggregate_clusters(session: AsyncSession, token_address: str) -> dict:
    """Aggregate WCC results into risk metrics."""
    result = await session.run(
        """
        MATCH (w:Wallet)-[h:HOLDS]->(t:Token {address: $token_address})
        WHERE w.wcc_component_id IS NOT NULL
        WITH w.wcc_component_id AS cluster_id,
             count(w) AS cluster_size,
             sum(h.pct_of_supply) AS cluster_supply_pct
        WHERE cluster_size >= 3 AND cluster_supply_pct > 0.05
        WITH collect({id: cluster_id, size: cluster_size, supply_pct: cluster_supply_pct}) AS clusters
        RETURN clusters,
               size(clusters) AS suspicious_count,
               reduce(mx = 0.0, c IN clusters | CASE WHEN c.supply_pct > mx THEN c.supply_pct ELSE mx END) AS top_cluster_pct
        """,
        token_address=token_address,
    )
    row = await result.single()
    if not row:
        return {"score": 0.0, "suspicious_cluster_count": 0, "top_cluster_supply_pct": 0.0, "notable_clusters": []}

    suspicious_count = int(row["suspicious_count"] or 0)
    top_cluster_pct = float(row["top_cluster_pct"] or 0)
    score = min(1.0, top_cluster_pct * 0.7 + suspicious_count * 0.05)

    clusters = row["clusters"] or []
    notable = sorted(clusters, key=lambda c: c["supply_pct"], reverse=True)[:5]

    return {
        "score": round(score, 4),
        "suspicious_cluster_count": suspicious_count,
        "top_cluster_supply_pct": round(top_cluster_pct * 100, 2),
        "notable_clusters": [
            {
                "cluster_id": str(c["id"]),
                "size": int(c["size"]),
                "supply_pct": round(float(c["supply_pct"]) * 100, 2),
            }
            for c in notable
        ],
    }
