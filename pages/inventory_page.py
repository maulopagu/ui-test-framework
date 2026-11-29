from pages.base_page import BasePage


def _slug(product_name: str) -> str:
    """'Sauce Labs Backpack' -> 'sauce-labs-backpack', as used in the site's data-test IDs."""
    return product_name.lower().replace(" ", "-")


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    # Value of each <option> in the sort dropdown.
    SORTS = {"az", "za", "lohi", "hilo"}

    def __init__(self, page):
        super().__init__(page)
        self.title = page.get_by_test_id("title")
        self.container = page.get_by_test_id("inventory-container")
        self.sort_select = page.get_by_test_id("product-sort-container")
        self.active_sort = page.get_by_test_id("active-option")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.cart_link = page.get_by_test_id("shopping-cart-link")
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")

    def sort_by(self, order: str):
        if order not in self.SORTS:
            raise ValueError(f"unknown sort {order!r}, expected one of {sorted(self.SORTS)}")
        self.sort_select.select_option(order)

    def names(self) -> list[str]:
        return self.item_names.all_inner_texts()

    def prices(self) -> list[float]:
        return [float(text.lstrip("$")) for text in self.item_prices.all_inner_texts()]

    def add_button(self, product_name: str):
        return self.page.get_by_test_id(f"add-to-cart-{_slug(product_name)}")

    def remove_button(self, product_name: str):
        return self.page.get_by_test_id(f"remove-{_slug(product_name)}")

    def add_to_cart(self, product_name: str):
        self.add_button(product_name).click()

    def remove_from_cart(self, product_name: str):
        self.remove_button(product_name).click()

    def open_cart(self):
        self.cart_link.click()
