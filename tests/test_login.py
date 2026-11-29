import re

import pytest
from playwright.sync_api import expect


def test_login_success(login_page, users):
    login_page.login(users["users"]["standard"], users["password"])
    expect(login_page.page).to_have_url(re.compile(r"/inventory\.html$"))


def test_logged_in_fixture_lands_on_products(logged_in_page):
    expect(logged_in_page.title).to_have_text("Products")


def test_login_locked_user(login_page, users):
    login_page.login(users["users"]["locked"], users["password"])
    expect(login_page.error).to_have_text(users["errors"]["locked"])
    expect(login_page.page).not_to_have_url(re.compile(r"/inventory\.html$"))


def test_login_wrong_password(login_page, users):
    login_page.login(users["users"]["standard"], "not_the_password")
    expect(login_page.error).to_have_text(users["errors"]["wrong_password"])


@pytest.mark.parametrize(
    ("username", "password", "error_key"),
    [
        ("", "secret_sauce", "username_required"),
        ("standard_user", "", "password_required"),
        ("", "", "username_required"),
    ],
    ids=["no-username", "no-password", "both-empty"],
)
def test_login_empty_fields(login_page, users, username, password, error_key):
    login_page.login(username, password)
    expect(login_page.error).to_have_text(users["errors"][error_key])
