"""Etherscan API client — holders snapshot + transfer history."""
import asyncio
import httpx
from app.config import settings

BASE_URL = "https://api.etherscan.io/v2/api"
_semaphore = asyncio.Semaphore(4)


async def _get(params: dict) -> dict:
    params["apikey"] = settings.etherscan_api_key
    params.setdefault("chainid", 1)
    async with _semaphore:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(BASE_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") == "0" and data.get("message") != "No transactions found":
                raise RuntimeError(f"Etherscan error: {data.get('result')}")
            return data


async def fetch_top_holders(token_address: str, limit: int = 100) -> list[dict]:
    """Returns list of {address, balance, pct_of_supply} from Moralis token owner API."""
    holders = []
    cursor = None
    page_size = min(limit, 100)

    async with httpx.AsyncClient(timeout=30) as client:
        while len(holders) < limit:
            params = {"limit": page_size, "chain": "eth"}
            if cursor:
                params["cursor"] = cursor
            resp = await client.get(
                f"https://deep-index.moralis.io/api/v2.2/erc20/{token_address}/owners",
                params=params,
                headers={"X-API-Key": settings.moralis_api_key},
            )
            resp.raise_for_status()
            data = resp.json()
            results = data.get("result", [])
            if not results:
                break
            for h in results:
                holders.append({
                    "address": h["owner_address"].lower(),
                    "balance": float(h["balance"]),
                    "pct_of_supply": float(h.get("percentage", 0)) / 100,
                })
            cursor = data.get("cursor")
            if not cursor:
                break

    return holders[:limit]


async def fetch_transfers(token_address: str, limit: int = 10000) -> list[dict]:
    """Returns recent ERC-20 transfers."""
    data = await _get({
        "module": "account",
        "action": "tokentx",
        "contractaddress": token_address,
        "page": 1,
        "offset": limit,
        "sort": "desc",
    })
    result = data.get("result", [])
    if not isinstance(result, list):
        return []
    transfers = []
    for tx in result:
        try:
            transfers.append({
                "from_address": tx["from"].lower(),
                "to_address": tx["to"].lower(),
                "amount": float(tx["value"]),
                "block_number": int(tx["blockNumber"]),
                "tx_hash": tx["hash"],
                "log_index": int(tx.get("transactionIndex", 0)),
                "timestamp": int(tx["timeStamp"]),
                "token_address": token_address.lower(),
            })
        except (KeyError, ValueError):
            continue
    return transfers
