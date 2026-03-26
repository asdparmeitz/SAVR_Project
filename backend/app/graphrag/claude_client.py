"""Async Claude client with TTL cache."""
import time
import logging
from anthropic import AsyncAnthropic
from app.config import settings
from app.graphrag.schemas import TokenRiskProfile
from app.graphrag.prompt_builder import SYSTEM_PROMPT, build_user_prompt

logger = logging.getLogger(__name__)

_client: AsyncAnthropic | None = None

# Simple in-memory TTL cache: {token_address: (timestamp, explanation)}
_cache: dict[str, tuple[float, str]] = {}
CACHE_TTL = 3600  # 1 hour


def _get_client() -> AsyncAnthropic:
    global _client
    if _client is None:
        _client = AsyncAnthropic(api_key=settings.anthropic_api_key)
    return _client


async def get_explanation(profile: TokenRiskProfile) -> str:
    addr = profile.token_address
    now = time.time()

    # Check cache
    if addr in _cache:
        ts, explanation = _cache[addr]
        if now - ts < CACHE_TTL:
            logger.info(f"Cache hit for {addr}")
            return explanation

    user_prompt = build_user_prompt(profile)

    response = await _get_client().messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=600,
        temperature=0.3,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    explanation = response.content[0].text
    _cache[addr] = (now, explanation)
    return explanation


def invalidate_cache(token_address: str):
    _cache.pop(token_address.lower(), None)
