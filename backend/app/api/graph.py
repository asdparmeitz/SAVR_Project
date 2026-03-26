from fastapi import APIRouter, Depends, Query
from neo4j import AsyncDriver
from app.db.neo4j_driver import get_driver

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("/{address}/subgraph")
async def get_subgraph(
    address: str,
    depth: int = Query(2, ge=1, le=3),
    limit: int = Query(50, ge=1, le=200),
    include_transfers: bool = False,
    driver: AsyncDriver = Depends(get_driver),
):
    addr = address.lower()
    async with driver.session() as session:
        # Token node
        token_result = await session.run(
            "MATCH (t:Token {address: $addr}) RETURN t",
            addr=addr,
        )
        token_row = await token_result.single()
        if not token_row:
            return {"nodes": [], "edges": []}

        token = token_row["t"]
        nodes = [{
            "data": {
                "id": addr,
                "label": "Token",
                "display_name": token.get("symbol", addr[:8]),
                "pct_of_supply": 100.0,
                "entity_type": "token",
            }
        }]
        edges = []

        # Top holder wallets
        holders_result = await session.run(
            """
            MATCH (w:Wallet)-[h:HOLDS]->(t:Token {address: $addr})
            OPTIONAL MATCH (w)-[:LABELED_AS]->(e:Entity)
            RETURN w.address AS address,
                   w.label AS label,
                   e.type AS entity_type,
                   h.pct_of_supply AS pct_of_supply
            ORDER BY h.pct_of_supply DESC
            LIMIT $limit
            """,
            addr=addr,
            limit=limit,
        )
        holder_rows = await holders_result.data()
        for r in holder_rows:
            wallet_id = r["address"]
            pct = float(r["pct_of_supply"] or 0) * 100
            entity_type = r["entity_type"] or ("whale" if pct > 5 else "wallet")
            nodes.append({
                "data": {
                    "id": wallet_id,
                    "label": "Wallet",
                    "display_name": r["label"] or f"{wallet_id[:6]}…",
                    "pct_of_supply": round(pct, 4),
                    "entity_type": entity_type,
                }
            })
            edges.append({
                "data": {
                    "id": f"holds_{wallet_id}",
                    "source": wallet_id,
                    "target": addr,
                    "type": "HOLDS",
                    "pct_of_supply": round(pct, 4),
                }
            })

        # Liquidity pools
        pools_result = await session.run(
            """
            MATCH (e:Exchange)-[:HOSTS_POOL]->(p:LiquidityPool)-[:POOLS]->(t:Token {address: $addr})
            RETURN p.address AS pool_address,
                   p.tvl_usd AS tvl_usd,
                   p.fee_tier AS fee_tier,
                   e.slug AS exchange_slug,
                   e.name AS exchange_name
            ORDER BY p.tvl_usd DESC
            LIMIT 10
            """,
            addr=addr,
        )
        pool_rows = await pools_result.data()
        seen_exchanges: set[str] = set()
        for r in pool_rows:
            pool_id = r["pool_address"]
            ex_slug = r["exchange_slug"]
            nodes.append({
                "data": {
                    "id": pool_id,
                    "label": "LiquidityPool",
                    "display_name": f"{r['exchange_name']} pool",
                    "pct_of_supply": 0.0,
                    "entity_type": "pool",
                    "tvl_usd": float(r["tvl_usd"] or 0),
                }
            })
            edges.append({
                "data": {
                    "id": f"pools_{pool_id}",
                    "source": pool_id,
                    "target": addr,
                    "type": "POOLS",
                    "pct_of_supply": 0.0,
                }
            })
            if ex_slug and ex_slug not in seen_exchanges:
                seen_exchanges.add(ex_slug)
                nodes.append({
                    "data": {
                        "id": ex_slug,
                        "label": "Exchange",
                        "display_name": r["exchange_name"],
                        "pct_of_supply": 0.0,
                        "entity_type": "exchange",
                    }
                })
            if ex_slug:
                edges.append({
                    "data": {
                        "id": f"hosts_{ex_slug}_{pool_id}",
                        "source": ex_slug,
                        "target": pool_id,
                        "type": "HOSTS_POOL",
                        "pct_of_supply": 0.0,
                    }
                })

    return {"nodes": nodes, "edges": edges}
