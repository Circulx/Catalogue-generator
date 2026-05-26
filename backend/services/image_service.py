"""
Image Generation Service using Pollinations.ai.
Generates product images via URL construction — no API key required.
"""

import urllib.parse
import logging
import random

logger = logging.getLogger(__name__)

# Pollinations.ai base endpoint
POLLINATIONS_BASE = "https://image.pollinations.ai/prompt"

# Deterministic seeds per product name for reproducible images
_SEED_RANGE = (100, 999_999)


def generate_product_image(product_name: str, specs: list[dict] | None = None) -> str:
    """
    Build a Pollinations.ai image URL for a product.

    Args:
        product_name: Name of the product.
        specs: Optional list of spec dicts for richer prompts.

    Returns:
        A fully-formed, URL-encoded image URL string.
    """
    # Build a rich, ecommerce-style prompt
    prompt = _build_prompt(product_name, specs or [])
    encoded_prompt = urllib.parse.quote(prompt, safe="")

    # Stable seed based on product name for reproducibility
    seed = _stable_seed(product_name)

    # Pollinations supports ?width, ?height, ?seed, ?nologo query params
    url = (
        f"{POLLINATIONS_BASE}/{encoded_prompt}"
        f"?width=800&height=800&seed={seed}&nologo=true&enhance=true"
    )
    logger.debug("Generated Pollinations URL for '%s': %s", product_name, url)
    return url


def _build_prompt(product_name: str, specs: list[dict]) -> str:
    """
    Construct a detailed image generation prompt.
    More spec detail = more relevant images.
    """
    # Pick key specs to enrich the prompt (max 2)
    spec_hints = ""
    if specs:
        top = specs[:2]
        spec_hints = ", " + ", ".join(f"{s['key']} {s['value']}" for s in top)

    return (
        f"high quality professional product photograph of {product_name}{spec_hints}, "
        f"clean white background, studio lighting, sharp focus, ecommerce style, "
        f"8K resolution, photorealistic, isolated product shot"
    )


def _stable_seed(name: str) -> int:
    """Return a deterministic seed based on the product name."""
    return (hash(name) % (_SEED_RANGE[1] - _SEED_RANGE[0])) + _SEED_RANGE[0]


def get_fallback_image_url(product_name: str) -> str:
    """
    Returns a placeholder image URL using a neutral placeholder service.
    Used when the Pollinations URL fails to load on the client.
    """
    encoded = urllib.parse.quote(product_name, safe="")
    return f"https://placehold.co/800x800/1a1a2e/ffffff?text={encoded}"
