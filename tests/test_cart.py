import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.regression


@pytest.mark.smoke
def test_add_item_to_cart(logged_in_page, users):
    item = users["products"]["cart_items"][0]
    logged_in_page.add_to_cart(item)

    expect(logged_in_page.remove_button(item)).to_be_visible()
    expect(logged_in_page.cart_badge).to_have_text("1")

    cart = logged_in_page.open_cart()
    expect(cart.item_names).to_have_text([item])


def test_remove_item_from_cart(logged_in_page, users):
    item = users["products"]["cart_items"][0]
    logged_in_page.add_to_cart(item)
    cart = logged_in_page.open_cart()
    expect(cart.items).to_have_count(1)

    cart.remove(item)
    expect(cart.items).to_have_count(0)
    expect(cart.cart_badge).to_have_count(0)


def test_badge_count_follows_add_and_remove(logged_in_page, users):
    first, second = users["products"]["cart_items"]
    inventory = logged_in_page
    expect(inventory.cart_badge).to_have_count(0)
    assert inventory.badge_count() == 0

    inventory.add_to_cart(first)
    expect(inventory.cart_badge).to_have_text("1")
    inventory.add_to_cart(second)
    expect(inventory.cart_badge).to_have_text("2")
    assert inventory.badge_count() == 2

    inventory.remove_from_cart(first)
    expect(inventory.cart_badge).to_have_text("1")
    inventory.remove_from_cart(second)
    expect(inventory.cart_badge).to_have_count(0)
    assert inventory.badge_count() == 0
