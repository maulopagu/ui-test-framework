from playwright.sync_api import Page


class BasePage:
    """Shared parts of every page. Subclasses set PATH and own their locators."""

    PATH = "/"

    def __init__(self, page: Page):
        self.page = page
        # The header with the cart icon is on every page after login.
        self.cart_link = page.get_by_test_id("shopping-cart-link")
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")

    def open(self):
        self.page.goto(self.PATH)
        return self

    def badge_count(self) -> int:
        """Number on the cart badge. The site removes the badge when the cart is empty."""
        if self.cart_badge.count() == 0:
            return 0
        return int(self.cart_badge.inner_text())

    def open_cart(self):
        from pages.cart_page import CartPage  # avoid a circular import

        self.cart_link.click()
        return CartPage(self.page)
