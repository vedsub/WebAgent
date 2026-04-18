from browser_use import Browser, BrowserConfig

from config import Config


async def create_browser() -> Browser:
    """Create a Browserbase-hosted Chrome browser via CDP (Chrome DevTools Protocol).

    Browserbase provides cloud-hosted browser instances accessible through the
    CDP WebSocket interface. Instead of launching a local Chromium process,
    this function connects to a remote Chrome session managed by Browserbase,
    which handles browser lifecycle, stealth configuration, and proxy rotation.

    Returns:
        Browser: A browser-use Browser instance connected to the remote
                 Browserbase Chrome session over CDP.
    """
    cfg = Config()

    cdp_url = (
        f"wss://connect.browserbase.com"
        f"?apiKey={cfg.BROWSERBASE_API_KEY}"
        f"&projectId={cfg.BROWSERBASE_PROJECT_ID}"
    )

    browser_config = BrowserConfig(cdp_url=cdp_url)
    return Browser(config=browser_config)
