"""Fetches ERC-20 token metadata via Alchemy RPC (eth_call)."""
import httpx
from app.config import settings

ERC20_ABI_CALLS = {
    "name": "0x06fdde03",
    "symbol": "0x95d89b41",
    "decimals": "0x313ce567",
    "totalSupply": "0x18160ddd",
}

BASE_URL = f"https://eth-mainnet.g.alchemy.com/v2/{settings.alchemy_api_key}"


def _hex_to_str(hex_val: str) -> str:
    """Decode ABI-encoded string from hex."""
    try:
        raw = bytes.fromhex(hex_val[2:])
        # Skip first 64 bytes (offset + length), read string
        offset = int.from_bytes(raw[:32], "big")
        length = int.from_bytes(raw[32:64], "big")
        return raw[64 : 64 + length].decode("utf-8", errors="replace")
    except Exception:
        return ""


def _hex_to_int(hex_val: str) -> int:
    try:
        return int(hex_val, 16)
    except Exception:
        return 0


async def fetch_token_metadata(token_address: str) -> dict:
    payload = [
        {
            "jsonrpc": "2.0",
            "id": i,
            "method": "eth_call",
            "params": [{"to": token_address, "data": data}, "latest"],
        }
        for i, (field, data) in enumerate(ERC20_ABI_CALLS.items())
    ]

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(BASE_URL, json=payload)
        resp.raise_for_status()
        results = resp.json()

    fields = list(ERC20_ABI_CALLS.keys())
    meta = {}
    for i, field in enumerate(fields):
        result = results[i].get("result", "0x")
        if field in ("name", "symbol"):
            meta[field] = _hex_to_str(result)
        elif field == "decimals":
            meta[field] = _hex_to_int(result)
        elif field == "totalSupply":
            meta[field] = _hex_to_int(result)

    meta["address"] = token_address.lower()
    meta["chain"] = "ethereum"
    return meta
