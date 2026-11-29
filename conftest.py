import pytest


@pytest.fixture(scope="session", autouse=True)
def _use_data_test_ids(playwright):
    """saucedemo marks elements with data-test, so get_by_test_id should read it."""
    playwright.selectors.set_test_id_attribute("data-test")
