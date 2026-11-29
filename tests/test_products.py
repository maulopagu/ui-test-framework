import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.regression

# (sort value, label shown after sorting, what to read off the page, reverse?)
SORTS = [
    ("az", "Name (A to Z)", "names", False),
    ("za", "Name (Z to A)", "names", True),
    ("lohi", "Price (low to high)", "prices", False),
    ("hilo", "Price (high to low)", "prices", True),
]

# The page loads sorted A-Z, so sort away from the target first; otherwise
# the A-Z test would pass without the dropdown doing anything.
OPPOSITE = {"az": "za", "za": "az", "lohi": "hilo", "hilo": "lohi"}


@pytest.mark.parametrize(
    ("order", "label", "field", "reverse"), SORTS, ids=[s[0] for s in SORTS]
)
def test_sort_products(logged_in_page, order, label, field, reverse):
    inventory = logged_in_page
    inventory.sort_by(OPPOSITE[order])
    expect(inventory.active_sort).not_to_have_text(label)

    inventory.sort_by(order)
    expect(inventory.active_sort).to_have_text(label)

    values = getattr(inventory, field)()
    assert len(values) == 6
    assert values == sorted(values, reverse=reverse)
