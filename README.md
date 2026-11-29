# UI Test Framework

[![UI tests](https://github.com/maulopagu/ui-test-framework/actions/workflows/tests.yml/badge.svg)](https://github.com/maulopagu/ui-test-framework/actions/workflows/tests.yml)

A Playwright and pytest framework for the practice shop [saucedemo.com](https://www.saucedemo.com), built on the Page Object Model and run with GitHub Actions on every push.

**Shows:** Playwright, pytest, Page Object Model, fixtures, parametrization, markers, traces on failure, CI.

## What it tests

16 test cases across four areas:

| Area | File | Cases |
|---|---|---|
| Login | `tests/test_login.py` | success; locked user; wrong password; empty fields, parametrized (no username, no password, both empty) |
| Products | `tests/test_products.py` | sort, parametrized: name A-Z, name Z-A, price low-high, price high-low |
| Cart | `tests/test_cart.py` | add item; remove item; badge count follows add and remove |
| Checkout | `tests/test_checkout.py` | complete order; missing details show an error; item total + 8% tax = total |

Out of scope: visual testing, mobile, performance.

## Setup

Needs Python 3.12 or newer.

```bash
git clone https://github.com/maulopagu/ui-test-framework.git
cd ui-test-framework
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

## Running the tests

| Command | What it runs |
|---|---|
| `pytest` | All 16 tests, headless Chromium |
| `pytest -m smoke` | The 3 happy-path tests: login, add to cart, complete order |
| `pytest -m regression` | Every test (smoke tests are part of regression) |
| `pytest -k login -v` | Only the login tests, each case listed by name |
| `pytest --headed --slowmo 500` | Watch the browser while the tests run |
| `pytest --browser firefox` | Another browser (run `python -m playwright install firefox` first) |
| `pytest --count=3` | Stability check: whole suite three times (`pip install -r requirements-dev.txt`) |

## When a test fails

Failed tests leave a screenshot and a Playwright trace in `test-results/<test name>/`. Passing tests leave nothing. Open a trace with:

```bash
python -m playwright show-trace test-results/<test name>/trace.zip
```

The trace replays each step with the DOM, network calls and console output. In CI the same folder is uploaded as the `test-results` artifact on the workflow run.

## How it is built

```
ui-test-framework/
  pages/                       one class per page, owns all locators
    base_page.py               shared header (cart badge), open(), money() price parser
    login_page.py  inventory_page.py  cart_page.py  checkout_page.py
  tests/                       assertions only, no locators
    test_login.py  test_products.py  test_cart.py  test_checkout.py
  data/users.json              demo users, password, expected messages, test items
  conftest.py                  fixtures and the data-test ID setting
  pytest.ini                   base URL, markers, trace and screenshot options
  .github/workflows/tests.yml  CI: install, run, upload test-results/
```

**Page objects** hold the locators and expose actions (`login()`, `sort_by()`, `add_to_cart()`, `fill_details()`) and reads (`names()`, `prices()`, `badge_count()`, `total()`). They never assert; the tests do.

**Locators** use the site's `data-test` attributes. `conftest.py` sets Playwright's test ID attribute to `data-test`, so a locator reads `page.get_by_test_id("login-button")`. Nothing depends on CSS classes or layout.

**Fixtures** build on each other, and each test gets a fresh browser context, so no cart or session leaks between tests:

| Fixture | Gives the test |
|---|---|
| `users` | parsed `data/users.json` (once per session) |
| `login_page` | `LoginPage` opened at `/` |
| `logged_in_page` | `InventoryPage` after logging in as `standard_user` |
| `cart_with_items` | `CartPage` holding the two items listed in `users.json` |

**No fixed sleeps.** Assertions use Playwright's `expect(...)`, which retries until the condition holds or a timeout passes. Tests are not retried automatically, so a flaky test shows up as a failure instead of being hidden.

**Checks use the data, not hard-coded answers.** Sorting tests read the names or prices off the page and compare them with `sorted(...)`. Each sort test first switches to the opposite order, because the page already loads sorted A-Z. The checkout total is calculated from the cart prices with `Decimal`, and must match to the cent.

## Test data

`data/users.json` holds the demo usernames and the shared password `secret_sauce`. These are **public demo credentials**, printed on the saucedemo.com login page, so they are not a leaked secret.

## Notes

- saucedemo.com is a public demo run by someone else. If CI fails with no code change, check that the site is up and has not changed.
- To test the tests, run a suite as a deliberately broken user. For example, with `problem_user` in the `logged_in_page` fixture the four sort tests fail, as they should.
