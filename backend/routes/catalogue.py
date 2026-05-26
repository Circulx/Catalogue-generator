"""
Catalogue API Routes.
Handles POST /generate-catalogue and POST /preview-catalogue.
"""

import asyncio
import logging
import base64
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse, HTMLResponse, JSONResponse
from io import BytesIO

from models.product import CatalogueRequest, EnrichedProduct, ProductSpec
from services.ai_service import generate_description
from services.image_service import generate_product_image, get_fallback_image_url
from services.template_service import render_template
from services.pdf_service import generate_pdf

logger = logging.getLogger(__name__)
router = APIRouter()
IMAGE_SEMAPHORE = asyncio.Semaphore(3)  # Limit concurrent image fetches


# ---------------------------------------------------------------------------
# Image Fetcher - Bypasses Cloudflare block in browser Native fetch
# ---------------------------------------------------------------------------
async def _fetch_image_as_base64(url: str, product_name: str = "product") -> str:
    """Download image to base64 string with retries and concurrency limiting."""
    if url.startswith("data:"):
        return url

    @retry(
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        stop=stop_after_attempt(3),
        reraise=True
    )
    async def fetch_with_retry():
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            resp = await client.get(url)
            # Only retry on 429 or 5xx
            if resp.status_code == 429 or resp.status_code >= 500:
                resp.raise_for_status()
            return resp

    try:
        async with IMAGE_SEMAPHORE:
            resp = await fetch_with_retry()
            ctype = resp.headers.get("content-type", "image/jpeg")
            encoded = base64.b64encode(resp.content).decode("utf-8")
            return f"data:{ctype};base64,{encoded}"
    except Exception as exc:
        logger.warning(
            "Final failure fetching proxy image %s (product: %s): %s. Using fallback.", 
            url, product_name, exc
        )
        # Use fallback placeholder on ultimate failure
        fallback_url = get_fallback_image_url(product_name)
        return fallback_url

# ---------------------------------------------------------------------------
# Enrichment pipeline — fills in missing descriptions and images
# ---------------------------------------------------------------------------

async def _enrich_product(product) -> EnrichedProduct:
    """
    Enrich a single product:
    - Generate AI description if missing
    - Generate Pollinations image URL if missing
    - Convert image to base64
    """
    specs = [s.model_dump() for s in product.specifications]

    description_task = None
    if not product.description:
        description_task = asyncio.create_task(
            generate_description(product.name, specs)
        )

    image_url = product.image_url if product.image_url else generate_product_image(product.name, specs)
    
    # Download the image via backend to avoid browser Cloudflare checks
    image_task = asyncio.create_task(_fetch_image_as_base64(image_url, product.name))

    if description_task:
        description = await description_task
    else:
        description = product.description
        
    final_image_url = await image_task

    return EnrichedProduct(
        name=product.name,
        price=product.price,
        description=description,
        image_url=final_image_url,
        specifications=product.specifications,
        currency=product.currency,
    )


async def _enrich_all(products: list) -> list[dict]:
    """Enrich all products concurrently."""
    enriched = await asyncio.gather(*[_enrich_product(p) for p in products])
    # Convert to plain dicts for template rendering
    result = []
    for ep in enriched:
        d = ep.model_dump()
        d["specifications"] = [s.model_dump() for s in ep.specifications]
        result.append(d)
    return result


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.post("/generate-catalogue", summary="Generate and download catalogue as PDF")
async def generate_catalogue(request: CatalogueRequest):
    """
    Main endpoint:
    1. Validate products
    2. Enrich with AI descriptions + Pollinations images
    3. Render HTML template
    4. Convert HTML → PDF
    5. Stream PDF to client
    """
    logger.info(
        "Generating catalogue: %d products, template='%s'",
        len(request.products), request.template,
    )

    # Step 1 — Enrich products
    try:
        enriched_products = await _enrich_all(request.products)
    except Exception as exc:
        logger.exception("Product enrichment failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Enrichment failed: {exc}")

    # Step 2 — Render HTML
    try:
        html = render_template(
            enriched_products,
            request.template,
            request.catalogue_title,
            request.accent_color,
        )
    except Exception as exc:
        logger.exception("Template rendering failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Template error: {exc}")

    # Step 3 — Generate PDF
    try:
        pdf_bytes = await generate_pdf(html)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    # Step 4 — Stream PDF response
    filename = request.catalogue_title.replace(" ", "_").lower() + ".pdf"
    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Length": str(len(pdf_bytes)),
        },
    )


@router.post("/preview-catalogue", summary="Preview catalogue as HTML")
async def preview_catalogue(request: CatalogueRequest):
    """
    Returns the rendered HTML for live frontend preview (no PDF conversion).
    Also returns enriched image URLs so the frontend can cache them.
    """
    logger.info(
        "Previewing catalogue: %d products, template='%s'",
        len(request.products), request.template,
    )

    # Enrich products
    try:
        enriched_products = await _enrich_all(request.products)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Enrichment failed: {exc}")

    # Render HTML
    try:
        html = render_template(
            enriched_products,
            request.template,
            request.catalogue_title,
            request.accent_color,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Template error: {exc}")

    # Return JSON with HTML + enriched image URLs for frontend caching
    enriched_images = [
        {"name": p["name"], "image_url": p["image_url"]} for p in enriched_products
    ]
    return JSONResponse(content={"html": html, "enriched_images": enriched_images})


@router.post("/download-catalogue-html", summary="Download catalogue as HTML file")
async def download_catalogue_html(request: CatalogueRequest):
    """
    Fallback download — returns the rendered HTML as a downloadable .html file.
    Use this when PDF generation (Playwright) is not available.
    """
    logger.info(
        "Downloading catalogue HTML: %d products, template='%s'",
        len(request.products), request.template,
    )

    try:
        enriched_products = await _enrich_all(request.products)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Enrichment failed: {exc}")

    try:
        html = render_template(
            enriched_products,
            request.template,
            request.catalogue_title,
            request.accent_color,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Template error: {exc}")

    filename = request.catalogue_title.replace(" ", "_").lower() + ".html"
    return StreamingResponse(
        BytesIO(html.encode("utf-8")),
        media_type="text/html",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
        },
    )


@router.get("/health", summary="Health check")
async def health():
    return {"status": "ok", "service": "AI Catalogue Engine"}
