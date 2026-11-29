import json
from pathlib import Path

import pytest
from playwright.sync_api import expect

from pages import InventoryPage, LoginPage

DATA = Path(__file__).parent / "data" / "users.json"


@pytest.fixture(scope="session", autouse=True)
def _use_data_test_ids(playwright):
    """saucedemo marks elements with data-test, so get_by_test_id should read it."""
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session")
def users():
    return json.loads(DATA.read_text(encoding="utf-8"))


@pytest.fixture
def login_page(page):
    return LoginPage(page).open()


@pytest.fixture
def logged_in_page(login_page, users):
    login_page.login(users["users"]["standard"], users["password"])
    inventory = InventoryPage(login_page.page)
    expect(inventory.container).to_be_visible()
    return inventory


@pytest.fixture
def cart_with_items(logged_in_page, users):
    items = users["products"]["cart_items"]
    for item in items:
        logged_in_page.add_to_cart(item)
    expect(logged_in_page.cart_badge).to_have_text(str(len(items)))
    cart = logged_in_page.open_cart()
    expect(cart.items).to_have_count(len(items))
    return cart
