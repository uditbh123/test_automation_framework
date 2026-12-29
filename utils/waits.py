from playwright.sync_api import Page, expect


def wait_for_page(page: Page, path: str, title: str, timeout: int = 5000) -> None:
    """
    Waits until the shop has both navigated to `path` and drawn that page.

    The shop is a single-page app, so the URL changes before the new page is
    on screen. Waiting for the URL alone lets a test read the previous page.
    """
    page.wait_for_url(f"**/{path}.html", timeout=timeout)
    expect(page.locator(".title")).to_have_text(title, timeout=timeout)
