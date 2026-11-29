from playwright.sync_api import Page


class BasePage:
    """Shared parts of every page. Subclasses set PATH and own their locators."""

    PATH = "/"

    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.goto(self.PATH)
        return self
