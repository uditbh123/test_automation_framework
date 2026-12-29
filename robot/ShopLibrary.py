"""Robot Framework keywords built on the same page objects as the PyTest suite."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from playwright.sync_api import sync_playwright

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.screenshot import take_screenshot
from utils.waits import wait_for_page


class ShopLibrary:
    ROBOT_LIBRARY_SCOPE = "TEST"

    def open_shop(self):
        base_url = os.getenv("UI_BASE_URL", "https://www.saucedemo.com").rstrip("/")
        headless = os.getenv("CI", "false").lower() == "true"
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=headless, channel=os.getenv("BROWSER_CHANNEL") or None
        )
        self.page = self.browser.new_page()
        self.page.goto(f"{base_url}/")

    def close_shop(self):
        self.browser.close()
        self.playwright.stop()

    def save_screenshot(self, name):
        take_screenshot(self.page, f"ROBOT_{name}")

    def log_in(self, username, password):
        LoginPage(self.page).login(username, password)

    def products_should_be_visible(self):
        wait_for_page(self.page, "inventory", "Products")

    def login_error_should_contain(self, expected):
        actual = LoginPage(self.page).get_error_message()
        if expected not in actual:
            raise AssertionError(f"Expected '{expected}' in the login error, got '{actual}'")

    def add_cheapest_product_to_cart(self):
        inventory = InventoryPage(self.page)
        inventory.sort_by("lohi")
        name = inventory.get_all_product_names()[0]
        inventory.add_first_product_to_cart()
        return name

    def open_cart(self):
        self.page.click(".shopping_cart_link")
        wait_for_page(self.page, "cart", "Your Cart")

    def cart_should_contain_only(self, product):
        names = CartPage(self.page).get_cart_item_names()
        if names != [product]:
            raise AssertionError(f"Expected only '{product}' in the cart, got {names}")

    def check_out_as(self, first_name, last_name, postal_code):
        CartPage(self.page).click_checkout()
        wait_for_page(self.page, "checkout-step-one", "Checkout: Your Information")
        checkout = CheckoutPage(self.page)
        checkout.enter_information(first_name, last_name, postal_code)
        checkout.click_continue()
        wait_for_page(self.page, "checkout-step-two", "Checkout: Overview")
        checkout.click_finish()

    def order_should_be_confirmed(self):
        wait_for_page(self.page, "checkout-complete", "Checkout: Complete!")
        message = CheckoutPage(self.page).get_confirmation_message()
        if message != "Thank you for your order!":
            raise AssertionError(f"Unexpected confirmation message: '{message}'")
