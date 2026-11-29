import re
from decimal import ROUND_HALF_UP, Decimal

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.regression

TAX_RATE = Decimal("0.08")
CENT = Decimal("0.01")


@pytest.mark.smoke
def test_complete_order(cart_with_items, users):
    details = users["checkout"]
    checkout = cart_with_items.checkout()
    checkout.fill_details(details["first_name"], details["last_name"], details["postal_code"])
    expect(checkout.page).to_have_url(re.compile(r"/checkout-step-two\.html$"))

    checkout.finish()
    expect(checkout.page).to_have_url(re.compile(r"/checkout-complete\.html$"))
    expect(checkout.complete_header).to_have_text(details["complete_header"])
    expect(checkout.cart_badge).to_have_count(0)


def test_missing_details_shows_error(cart_with_items, users):
    details, errors = users["checkout"], users["errors"]
    checkout = cart_with_items.checkout()

    checkout.fill_details("", "", "")
    expect(checkout.error).to_have_text(errors["first_name_required"])

    checkout.fill_details(details["first_name"], "", "")
    expect(checkout.error).to_have_text(errors["last_name_required"])

    checkout.fill_details(details["first_name"], details["last_name"], "")
    expect(checkout.error).to_have_text(errors["postal_code_required"])
    expect(checkout.page).to_have_url(re.compile(r"/checkout-step-one\.html$"))


def test_price_total(cart_with_items, users):
    details = users["checkout"]
    cart_prices = cart_with_items.prices()
    checkout = cart_with_items.checkout()
    checkout.fill_details(details["first_name"], details["last_name"], details["postal_code"])
    expect(checkout.total_label).to_be_visible()

    expected_subtotal = sum(cart_prices)
    expected_tax = (expected_subtotal * TAX_RATE).quantize(CENT, rounding=ROUND_HALF_UP)

    assert checkout.prices() == cart_prices
    assert checkout.subtotal() == expected_subtotal
    assert checkout.tax() == expected_tax
    assert checkout.total() == expected_subtotal + expected_tax
