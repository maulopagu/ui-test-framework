import re

from playwright.sync_api import expect


def test_login_success(login_page, users):
    login_page.login(users["users"]["standard"], users["password"])
    expect(login_page.page).to_have_url(re.compile(r"/inventory\.html$"))


def test_logged_in_fixture_lands_on_products(logged_in_page):
    expect(logged_in_page.title).to_have_text("Products")
