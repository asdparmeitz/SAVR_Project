"""Uniswap V3 subgraph client via The Graph."""
import httpx

SUBGRAPH_URL = "https://interface.gateway.uniswap.org/v1/graphql"

POOLS_QUERY = """
query PoolsForToken($token: String!, $limit: Int!) {
  pools(
    where: { or: [{ token0: $token }, { token1: $token }] }
    orderBy: totalValueLockedUSD
    orderDirection: desc
    first: $limit
  ) {
    id
    token0 { id symbol }
    token1 { id symbol }
    feeTier
    totalValueLockedUSD
    volumeUSD
  }
}
"""

LPS_QUERY = """
query TopLPs($pool: String!, $limit: Int!) {
  positions(
    where: { pool: $pool, liquidity_gt: "0" }
    orderBy: depositedToken0
    orderDirection: desc
    first: $limit
  ) {
    id
    owner
    depositedToken0
    depositedToken1
    pool { id totalValueLockedUSD token0 { id } token1 { id } }
  }
}
"""


async def _graphql(query: str, variables: dict) -> dict:
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            SUBGRAPH_URL,
            json={"query": query, "variables": variables},
            headers={"origin": "https://app.uniswap.org"},
        )
        resp.raise_for_status()
        data = resp.json()
        if "errors" in data:
            raise RuntimeError(f"GraphQL errors: {data['errors']}")
        return data["data"]


async def fetch_pools_for_token(token_address: str, limit: int = 20) -> list[dict]:
    token = token_address.lower()
    data = await _graphql(POOLS_QUERY, {"token": token, "limit": limit})
    pools = []
    for p in data.get("pools", []):
        side = "token0" if p["token0"]["id"] == token else "token1"
        pools.append({
            "address": p["id"],
            "exchange_slug": "uniswap-v3",
            "fee_tier": int(p["feeTier"]),
            "tvl_usd": float(p["totalValueLockedUSD"]),
            "token0": p["token0"]["id"],
            "token1": p["token1"]["id"],
            "token0_symbol": p["token0"]["symbol"],
            "token1_symbol": p["token1"]["symbol"],
            "side": side,
        })
    return pools


async def fetch_top_lps(pool_address: str, limit: int = 100) -> list[dict]:
    data = await _graphql(LPS_QUERY, {"pool": pool_address.lower(), "limit": limit})
    positions = data.get("positions", [])
    pool_tvl = float(positions[0]["pool"]["totalValueLockedUSD"]) if positions else 0
    lps = []
    for pos in positions:
        try:
            deposited0 = float(pos["depositedToken0"])
            deposited1 = float(pos["depositedToken1"])
            # Rough USD estimate: use pool TVL proportionally
            usd_value = (deposited0 + deposited1) / max(1, len(positions)) * pool_tvl if pool_tvl else 0
            lps.append({
                "wallet_address": pos["owner"].lower(),
                "pool_address": pool_address.lower(),
                "token_amount": deposited0 + deposited1,
                "usd_value": usd_value,
            })
        except (KeyError, ValueError, ZeroDivisionError):
            continue
    return lps
