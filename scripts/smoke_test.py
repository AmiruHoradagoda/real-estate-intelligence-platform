import asyncio
import logging

from playwright.async_api import async_playwright

from real_estate_intelligence_platform.core.config import (
    load_config,
)
from real_estate_intelligence_platform.core.logging import (
    configure_logging,
    APP_LOGGER_NAME,
)

logger = logging.getLogger(f"{APP_LOGGER_NAME}.smoke_test")


async def main() -> None:
    """Validate application initialization and browser execution."""

    config = load_config()

    configure_logging(config.logging)

    logger.info("Configuration loaded successfully")

    try:
        async with async_playwright() as playwright:

            browser = await playwright.chromium.launch(
                headless=config.crawler.headless
            )

            try:
                logger.info("Chromium launched successfully")

                page = await browser.new_page()

                await page.set_content(
                    "<html>"
                    "<head><title>Smoke Test</title></head>"
                    "<body><h1>Real Estate Intelligence</h1></body>"
                    "</html>"
                )

                heading = await page.locator("h1").inner_text()

                assert heading == "Real Estate Intelligence"

                logger.info("HTML extraction successful: %s", heading)

            finally:
                await browser.close()

        logger.info("Foundation smoke test passed")

    except Exception:
        logger.exception("Foundation smoke test failed")
        raise


if __name__ == "__main__":
    asyncio.run(main())