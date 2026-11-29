from decimal import Decimal

from pages.base_page import BasePage, money
from pages.inventory_page import _slug


class CartPage(BasePage):
    PATH = "/cart.html"

    def __init__(self, page):
        super().__init__(page)
        self.title = page.get_by_test_id("title")
        self.items = page.get_by_test_id("inventory-item")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.checkout_button = page.get_by_test_id("checkout")
        self.continue_shopping_button = page.get_by_test_id("continue-shopping")

    def names(self) -> list[str]:
        return self.item_names.all_inner_texts()

    def prices(self) -> list[Decimal]:
        return [money(text) for text in self.item_prices.all_inner_texts()]

    def remove(self, product_name: str):
        self.page.get_by_test_id(f"remove-{_slug(product_name)}").click()

    def checkout(self):
        from pages.checkout_page import CheckoutPage  # avoid a circular import

        self.checkout_button.click()
        return CheckoutPage(self.page)
