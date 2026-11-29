from pages.base_page import BasePage


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    def __init__(self, page):
        super().__init__(page)
        self.title = page.get_by_test_id("title")
        self.container = page.get_by_test_id("inventory-container")
