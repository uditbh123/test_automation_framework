import pytest
import logging
import os
from datetime import datetime
from playwright.sync_api import sync_playwright
from utils.screenshot import take_screenshot
from utils.waits import wait_for_page

UI_BASE_URL = os.getenv("UI_BASE_URL", "https://www.saucedemo.com").rstrip("/")
# Optional: use an installed browser, for example BROWSER_CHANNEL=chrome
BROWSER_CHANNEL = os.getenv("BROWSER_CHANNEL") or None

# ----------------------------
# Session-scoped logging setup
# ----------------------------
@pytest.fixture(scope="session", autouse=True)
def setup_logging():
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    logging.basicConfig(
        filename=f"{log_dir}/test_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    logging.info("Test session started")
    yield
    logging.info("Test session ended")

# ----------------------------
# SauceDemo fixture
# ----------------------------
@pytest.fixture(scope="function")
def saucedemo_page():
    headless = os.getenv("CI", "false").lower() == "true"  # headless in CI, headed locally
    logging.info("Launching browser for SauceDemo")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, channel=BROWSER_CHANNEL)
        context = browser.new_context()
        page = context.new_page()
        page.goto(f"{UI_BASE_URL}/")
        logging.info("Navigated to SauceDemo")
        yield page
        context.close()
        browser.close()

# ----------------------------
# Screenshot on failure hook
# ----------------------------
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("saucedemo_page")
        if page:
            screenshot_name = f"FAIL_{item.name}_{datetime.now().strftime('%H%M%S')}"
            path = take_screenshot(page, screenshot_name)
            logging.error(f"Test failed. Screenshot saved: {path}")

# Logged_in_page

@pytest.fixture(scope="function")
def logged_in_page(saucedemo_page):
    """
    Builds on top of saucedemo_page.
    logs in as standard_user and return the page
    already on the inventory screen
    """
    from pages.login_page import LoginPage
    login_page = LoginPage(saucedemo_page)
    login_page.login("standard_user", "secret_sauce")
    wait_for_page(saucedemo_page, "inventory", "Products")
    logging.info("Logged in successfully")
    yield saucedemo_page

# Cart ready fixture 
@pytest.fixture(scope="function")
def cart_page_ready(logged_in_page):
    """
    Builds on top of logged_in_page.
     Adds the first product to cart and navigates to cart page.
    """
    from pages.inventory_page import InventoryPage
    inventory = InventoryPage(logged_in_page)
    inventory.add_first_product_to_cart()
    logged_in_page.click(".shopping_cart_link")
    wait_for_page(logged_in_page, "cart", "Your Cart")
    logging.info("Product added to cart — on cart page")
    yield logged_in_page

# Checkout ready fixture 
@pytest.fixture(scope="function")
def checkout_ready(cart_page_ready):
    """
    Builds on top of cart_page_ready.
    clicks checkout button and lands on checkout step 1.
    """
    from pages.cart_page import CartPage
    cart = CartPage(cart_page_ready)
    cart.click_checkout()
    wait_for_page(cart_page_ready, "checkout-step-one", "Checkout: Your Information")
    logging.info("On checkout step 1 — ready for checkout tests")
    yield cart_page_ready
