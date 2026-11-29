from decimal import Decimal

from pages.base_page import BasePage, money


class CheckoutPage(BasePage):
    """The three checkout screens: your information, overview, and complete."""

    PATH = "/checkout-step-one.html"

    def __init__(self, page):
        super().__init__(page)
        self.title = page.get_by_test_id("title")
        # Step one: your information
        self.first_name = page.get_by_test_id("firstName")
        self.last_name = page.get_by_test_id("lastName")
        self.postal_code = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.error = page.get_by_test_id("error")
        # Step two: overview
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.subtotal_label = page.get_by_test_id("subtotal-label")
        self.tax_label = page.get_by_test_id("tax-label")
        self.total_label = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_test_id("finish")
        # Complete
        self.complete_header = page.get_by_test_id("complete-header")

    def fill_details(self, first_name: str, last_name: str, postal_code: str):
        self.first_name.fill(first_name)
        self.last_name.fill(last_name)
        self.postal_code.fill(postal_code)
        self.continue_button.click()

    def finish(self):
        self.finish_button.click()

    def prices(self) -> list[Decimal]:
        return [money(text) for text in self.item_prices.all_inner_texts()]

    def subtotal(self) -> Decimal:
        return money(self.subtotal_label.inner_text())

    def tax(self) -> Decimal:
        return money(self.tax_label.inner_text())

    def total(self) -> Decimal:
        return money(self.total_label.inner_text())
