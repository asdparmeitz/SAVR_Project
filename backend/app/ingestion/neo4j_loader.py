"""MERGE-based idempotent graph writes."""
from datetime import datetime, UTC
from neo4j import AsyncSession

BATCH_SIZE = 500

KNOWN_ENTITY_MAP: dict[str, dict] = {
    # CEX hot wallets
    "0x3f5ce5fbfe3e9af3971dd833d26ba9b5c936f0be": {"name": "Binance", "type": "cex", "risk_weight": 0.2},
    "0xd551234ae421e3bcba99a0da6d736074f22192ff": {"name": "Binance", "type": "cex", "risk_weight": 0.2},
    "0x564286362092d8e7936f0549571a803b203aaced": {"name": "Binance", "type": "cex", "risk_weight": 0.2},
    "0xa910f92acdaf488fa6ef02174fb86208ad7722ba": {"name": "Binance", "type": "cex", "risk_weight": 0.2},
    "0x28c6c06298d514db089934071355e5743bf21d60": {"name": "Binance", "type": "cex", "risk_weight": 0.2},
    "0xbe0eb53f46cd790cd13851d5eff43d12404d33e8": {"name": "Binance", "type": "cex", "risk_weight": 0.2},
    "0x71660c4005ba85c37ccec55d0c4493e66fe775d3": {"name": "Coinbase", "type": "cex", "risk_weight": 0.2},
    "0x503828976d22510aad0201ac7ec88293211d23da": {"name": "Coinbase", "type": "cex", "risk_weight": 0.2},
    "0xddfabcdc4d8ffc6d5beaf154f18b778f892a0740": {"name": "Coinbase", "type": "cex", "risk_weight": 0.2},
    "0x3cd751e6b0078be393132286c442345e5dc49699": {"name": "Coinbase", "type": "cex", "risk_weight": 0.2},
    "0x77696bb39917c91a0c3908d577d5e322095425ca": {"name": "Kraken", "type": "cex", "risk_weight": 0.2},
    "0x2910543af39aba0cd09dbb2d50200b3e800a63d2": {"name": "Kraken", "type": "cex", "risk_weight": 0.2},
    # DeFi protocols
    "0x1f9840a85d5af5bf1d1762f925bdaddc4201f984": {"name": "Uniswap", "type": "defi_protocol", "risk_weight": 0.1},
    "0x7a250d5630b4cf539739df2c5dacb4c659f2488d": {"name": "Uniswap Router v2", "type": "defi_protocol", "risk_weight": 0.1},
    "0xe592427a0aece92de3edee1f18e0157c05861564": {"name": "Uniswap Router v3", "type": "defi_protocol", "risk_weight": 0.1},
    "0x5c69bee701ef814a2b6a3edd4b1652cb9cc5aa6f": {"name": "Uniswap V2 Factory", "type": "defi_protocol", "risk_weight": 0.1},
    "0x7d2768de32b0b80b7a3454c06bdac94a69ddc7a9": {"name": "Aave V2", "type": "defi_protocol", "risk_weight": 0.1},
    "0x87870bca3f3fd6335c3f4ce8392d69350b4fa4e2": {"name": "Aave V3", "type": "defi_protocol", "risk_weight": 0.1},
    "0x3d9819210a31b4961b30ef54be2aed79b9c9cd3b": {"name": "Compound", "type": "defi_protocol", "risk_weight": 0.1},
}


async def upsert_token(session: AsyncSession, meta: dict):
    await session.run(
        """
        MERGE (t:Token {address: $address})
        SET t.symbol = $symbol,
            t.name = $name,
            t.decimals = $decimals,
            t.total_supply = $total_supply,
            t.chain = $chain,
            t.last_ingested = $last_ingested
        """,
        address=meta["address"],
        symbol=meta.get("symbol", ""),
        name=meta.get("name", ""),
        decimals=meta.get("decimals", 18),
        total_supply=float(meta.get("totalSupply", 0)) / (10 ** meta.get("decimals", 18)),
        chain=meta.get("chain", "ethereum"),
        last_ingested=datetime.now(UTC).isoformat(),
    )


async def upsert_holders(session: AsyncSession, token_address: str, holders: list[dict]):
    for i in range(0, len(holders), BATCH_SIZE):
        batch = holders[i : i + BATCH_SIZE]
        await session.run(
            """
            UNWIND $batch AS h
            MERGE (w:Wallet {address: h.address})
            MERGE (t:Token {address: $token_address})
            MERGE (w)-[r:HOLDS]->(t)
            SET r.balance = h.balance,
                r.pct_of_supply = h.pct_of_supply,
                r.snapshot_block = $snapshot_block
            """,
            batch=batch,
            token_address=token_address.lower(),
            snapshot_block=0,
        )


async def upsert_transfers(session: AsyncSession, transfers: list[dict]):
    for i in range(0, len(transfers), BATCH_SIZE):
        batch = transfers[i : i + BATCH_SIZE]
        await session.run(
            """
            UNWIND $batch AS tx
            MERGE (from:Wallet {address: tx.from_address})
            MERGE (to:Wallet {address: tx.to_address})
            MERGE (from)-[r:TRANSFERRED {tx_hash: tx.tx_hash, log_index: tx.log_index}]->(to)
            SET r.amount = tx.amount,
                r.block_number = tx.block_number,
                r.timestamp = tx.timestamp,
                r.token_address = tx.token_address
            """,
            batch=batch,
        )


async def upsert_pools(session: AsyncSession, pools: list[dict]):
    if not pools:
        return
    await session.run(
        """
        MERGE (e:Exchange {slug: 'uniswap-v3'})
        SET e.name = 'Uniswap V3', e.type = 'dex'
        """,
    )
    for pool in pools:
        await session.run(
            """
            MERGE (p:LiquidityPool {address: $address})
            SET p.exchange_slug = $exchange_slug,
                p.fee_tier = $fee_tier,
                p.tvl_usd = $tvl_usd,
                p.token0 = $token0,
                p.token1 = $token1
            WITH p
            MATCH (t:Token {address: $token_address})
            MERGE (p)-[:POOLS {side: $side}]->(t)
            WITH p
            MATCH (e:Exchange {slug: 'uniswap-v3'})
            MERGE (e)-[:HOSTS_POOL]->(p)
            """,
            address=pool["address"],
            exchange_slug=pool["exchange_slug"],
            fee_tier=pool["fee_tier"],
            tvl_usd=pool["tvl_usd"],
            token0=pool["token0"],
            token1=pool["token1"],
            token_address=pool["token0"] if pool["side"] == "token0" else pool["token1"],
            side=pool["side"],
        )


async def upsert_lps(session: AsyncSession, lps: list[dict]):
    for i in range(0, len(lps), BATCH_SIZE):
        batch = lps[i : i + BATCH_SIZE]
        await session.run(
            """
            UNWIND $batch AS lp
            MERGE (w:Wallet {address: lp.wallet_address})
            MERGE (p:LiquidityPool {address: lp.pool_address})
            MERGE (w)-[r:PROVIDES_LIQUIDITY]->(p)
            SET r.token_amount = lp.token_amount,
                r.usd_value = lp.usd_value
            """,
            batch=batch,
        )


async def apply_entity_labels(session: AsyncSession):
    for address, entity in KNOWN_ENTITY_MAP.items():
        await session.run(
            """
            MERGE (e:Entity {name: $name})
            SET e.type = $type, e.risk_weight = $risk_weight
            WITH e
            MERGE (w:Wallet {address: $address})
            MERGE (w)-[:LABELED_AS]->(e)
            SET w.label = $name, w.is_contract = $is_contract
            """,
            address=address,
            name=entity["name"],
            type=entity["type"],
            risk_weight=entity["risk_weight"],
            is_contract=entity["type"] in ("defi_protocol", "cex"),
        )
