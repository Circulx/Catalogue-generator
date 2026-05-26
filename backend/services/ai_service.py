"""
AI Description Generation Service.
Generates professional marketing descriptions for products using an OpenAI-compatible LLM.
Falls back gracefully if the API is unavailable or the key is missing.
"""

import os
import asyncio
import logging
from typing import Optional
from openai import AsyncOpenAI, APIError, APITimeoutError

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Client initialisation — reads from environment variables set in .env
# ---------------------------------------------------------------------------
_client: Optional[AsyncOpenAI] = None


def _get_client() -> Optional[AsyncOpenAI]:
    """Lazily initialise the OpenAI client from environment variables."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY", "")
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        if not api_key:
            logger.warning("OPENAI_API_KEY not set — AI descriptions will use fallback text.")
            return None
        _client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=20.0)
    return _client


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

async def generate_description(name: str, specs: list[dict]) -> str:
    """
    Generate a compelling e-commerce product description.

    Args:
        name: Product name.
        specs: List of {key, value} specification dicts.

    Returns:
        A clean, marketing-style description string.
    """
    client = _get_client()
    if client is None:
        return _fallback_description(name, specs)

    # Build the spec block for the prompt
    spec_lines = "\n".join(f"  - {s['key']}: {s['value']}" for s in specs) if specs else "  (no specifications provided)"

    prompt = (
        f"Write a compelling, concise e-commerce product description (2-3 sentences, "
        f"marketing tone) for:\n\n"
        f"Product Name: {name}\n"
        f"Specifications:\n{spec_lines}\n\n"
        f"Return ONLY the description text, no extra commentary."
    )

    model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional copywriter specialising in e-commerce product listings. "
                        "Write concise, persuasive, and elegant product descriptions."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=150,
            temperature=0.7,
        )
        text = response.choices[0].message.content.strip()
        return text if text else _fallback_description(name, specs)

    except APITimeoutError:
        logger.error("AI service timed out generating description for '%s'", name)
        return _fallback_description(name, specs)
    except APIError as exc:
        logger.error("AI API error for '%s': %s", name, exc)
        return _fallback_description(name, specs)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected error generating description for '%s': %s", name, exc)
        return _fallback_description(name, specs)


# ---------------------------------------------------------------------------
# Fallback — no LLM available
# ---------------------------------------------------------------------------

def _fallback_description(name: str, specs: list[dict]) -> str:
    """
    Construct a simple description from the product name and specs
    when the LLM is unavailable.
    """
    if specs:
        highlights = ", ".join(f"{s['key']}: {s['value']}" for s in specs[:3])
        return (
            f"Introducing the {name} — crafted for exceptional performance and reliability. "
            f"Key features include {highlights}. "
            f"A premium choice for discerning customers."
        )
    return (
        f"Introducing the {name} — a premium product delivering outstanding quality and value. "
        f"Designed to exceed your expectations in every way."
    )
