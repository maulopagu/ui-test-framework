import re

from playwright.sync_api import expect

from pages import LoginPage


def test_login_success(page):
    login = LoginPage(page).open()
    login.login("standard_user", "secret_sauce")
    expect(page).to_have_url(re.compile(r"/inventory\.html$"))
