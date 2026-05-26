"""
PDF Generation Service.
Converts an HTML string to a PDF byte stream using WeasyPrint.
"""

import logging
from io import BytesIO

logger = logging.getLogger(__name__)


async def generate_pdf(html_content: str) -> bytes:
    """
    Render an HTML string to a PDF using Playwright and return the raw bytes.

    Args:
        html_content: Complete, styled HTML document string.

    Returns:
        PDF as bytes, ready to be streamed to the client.

    Raises:
        RuntimeError: If Playwright rendering fails.
    """
    try:
        from playwright.async_api import async_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is not installed. Run: pip install playwright && playwright install chromium"
        ) from exc

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            await page.set_content(html_content, wait_until="networkidle")
            
            await page.add_style_tag(content="""
                img {
                    max-width: 100%;
                    height: auto;
                    object-fit: contain;
                }
                .page-break {
                    page-break-after: always;
                }
                * {
                    box-sizing: border-box;
                }
            """)
            
            pdf_bytes = await page.pdf(
                format="A4",
                margin={"top": "1cm", "bottom": "1cm", "left": "1cm", "right": "1cm"},
                print_background=True
            )
            
            await browser.close()
            
            logger.info("PDF generated successfully (%d bytes)", len(pdf_bytes))
            return pdf_bytes

    except Exception as exc:  # noqa: BLE001
        logger.exception("PDF generation failed: %s", exc)
        raise RuntimeError(f"PDF generation failed: {exc}") from exc
