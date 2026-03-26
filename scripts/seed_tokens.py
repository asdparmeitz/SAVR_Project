"""Token registry — mix of stable/well-known + higher-risk DeFi tokens."""

TOKEN_REGISTRY = [
    # Low/medium risk — large, established tokens
    {
        "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
        "symbol": "USDC",
        "name": "USD Coin",
        "tier": "low",
    },
    {
        "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
        "symbol": "WBTC",
        "name": "Wrapped Bitcoin",
        "tier": "low",
    },
    {
        "address": "0x1f9840a85d5af5bf1d1762f925bdaddc4201f984",
        "symbol": "UNI",
        "name": "Uniswap",
        "tier": "medium",
    },
    {
        "address": "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9",
        "symbol": "AAVE",
        "name": "Aave",
        "tier": "medium",
    },
    {
        "address": "0x6B175474E89094C44Da98b954EedeAC495271d0F",
        "symbol": "DAI",
        "name": "Dai Stablecoin",
        "tier": "low",
    },
    # Medium/higher risk — governance tokens with notable concentration
    {
        "address": "0xc00e94Cb662C3520282E6f5717214004A7f26888",
        "symbol": "COMP",
        "name": "Compound",
        "tier": "medium",
    },
    {
        "address": "0x9f8F72aA9304c8B593d555F12eF6589cC3A579A2",
        "symbol": "MKR",
        "name": "Maker",
        "tier": "medium",
    },
    # Higher risk — smaller DeFi tokens with known supply concentration
    {
        "address": "0x4d224452801ACEd8B2F0aebE155379bb5D594381",
        "symbol": "APE",
        "name": "ApeCoin",
        "tier": "high",
    },
    {
        "address": "0x5A98FcBEA516Cf06857215779Fd812CA3beF1B32",
        "symbol": "LDO",
        "name": "Lido DAO Token",
        "tier": "medium",
    },
    {
        "address": "0xba100000625a3754423978a60c9317c58a424e3D",
        "symbol": "BAL",
        "name": "Balancer",
        "tier": "high",
    },
]

if __name__ == "__main__":
    print("Token registry:")
    for t in TOKEN_REGISTRY:
        print(f"  [{t['tier'].upper():8}] {t['symbol']:6} — {t['address']}")
