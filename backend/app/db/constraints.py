from neo4j import AsyncDriver

CONSTRAINTS = [
    "CREATE CONSTRAINT token_address_unique IF NOT EXISTS FOR (t:Token) REQUIRE t.address IS UNIQUE",
    "CREATE CONSTRAINT wallet_address_unique IF NOT EXISTS FOR (w:Wallet) REQUIRE w.address IS UNIQUE",
    "CREATE CONSTRAINT pool_address_unique IF NOT EXISTS FOR (p:LiquidityPool) REQUIRE p.address IS UNIQUE",
    "CREATE CONSTRAINT exchange_slug_unique IF NOT EXISTS FOR (e:Exchange) REQUIRE e.slug IS UNIQUE",
    "CREATE INDEX holds_pct_idx IF NOT EXISTS FOR ()-[r:HOLDS]-() ON (r.pct_of_supply)",
]


async def apply_constraints(driver: AsyncDriver):
    async with driver.session() as session:
        for cypher in CONSTRAINTS:
            await session.run(cypher)
