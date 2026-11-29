# UI Test Framework: Build Plan

Source brief: [`../02_python_ui_test_framework.md`](../02_python_ui_test_framework.md) (about 10 hours).

**Goal:** a Playwright and pytest framework for saucedemo.com, built on the Page Object Model and run by GitHub Actions on every push.

## Design decisions

These fill gaps in the brief. Confirm or change them before Step 2.

### Tooling

- `pytest-playwright` (the official plugin). It provides the `page` fixture plus the `--browser`, `--headed`, `--tracing` and `--screenshot` options, so no custom browser setup is needed
- Chromium only, headless by default. Firefox and WebKit are one flag away (`--browser firefox`) but stay out of CI to keep runs fast
- `base_url = https://www.saucedemo.com` in `pytest.ini`, so page objects use relative paths
- Test ID attribute set to `data-test` once, in `conftest.py` (`playwright.selectors.set_test_id_attribute("data-test")`), so locators read `page.get_by_test_id("login-button")`
- Assertions use Playwright's `expect(...)`, which retries until a timeout. This is what removes the need for any `sleep`

### Test data

- `data/users.json` holds the demo users shown on the login page (`standard_user`, `locked_out_user`, `problem_user`, ...) and the shared password `secret_sauce`, plus the expected error messages
- These are public demo credentials, so committing them is fine. Say so in the README so it does not look like a leaked secret

### Page objects

- One class per page: `LoginPage`, `InventoryPage`, `CartPage`, `CheckoutPage`
- Each class owns its locators and exposes actions (`login(user, pw)`, `sort_by("lohi")`, `add_to_cart(name)`) and simple reads (`error_text()`, `badge_count()`, `prices()`)
- Page objects never assert. Tests assert. This keeps one reason to change per file
- Checkout steps one, two and complete are three URLs but one flow, so they share `CheckoutPage`

### Fixtures

| Fixture | Gives the test | Scope |
|---|---|---|
| `users` | Parsed `users.json` | session |
| `login_page` | `LoginPage` opened at `/` | function |
| `logged_in_page` | `InventoryPage` after logging in as `standard_user` | function |
| `cart_with_items` | `CartPage` with two known items added | function |

Function scope means each test starts with a fresh browser context: no shared cart or session between tests.

### Tests (16 cases)

| File | Cases | Markers |
|---|---|---|
| `test_login.py` | success; locked user; wrong password; empty fields parametrized (no username, no password, both empty) | `smoke` on success, rest `regression` |
| `test_products.py` | sort parametrized: A-Z, Z-A, price low-high, price high-low | `regression` |
| `test_cart.py` | add item; remove item; badge count after add and remove | `smoke` on add |
| `test_checkout.py` | complete order; missing details shows error; item total + tax = total | `smoke` on complete order |

The brief's layout has no file for sorting. `test_products.py` is added for it rather than mixing sorting into the cart tests.

Sorting is checked against the data, not a hard-coded list: read the names or prices off the page, then assert they equal `sorted(...)` of themselves.

## Layout

```
ui-test-framework/
  pages/    __init__.py  base_page.py  login_page.py  inventory_page.py  cart_page.py  checkout_page.py
  tests/    test_login.py  test_products.py  test_cart.py  test_checkout.py
  data/     users.json
  docs/     (CI screenshot for the README)
  .github/workflows/tests.yml
  conftest.py  pytest.ini  requirements.txt  .gitignore  README.md
```

## Steps

Each step ends with something you can run. Commit after each one.

| # | Hours | Build | Finished when |
|---|---|---|---|
| 1 | 1 | `git init`, virtual environment, folders, `requirements.txt` (pytest, pytest-playwright), `playwright install chromium`, `pytest.ini` with `base_url`, one throwaway test that opens the site and checks the title | `pytest` passes with one green test |
| 2 | 1 | `base_page.py` and `login_page.py`; set the `data-test` test ID attribute in `conftest.py`; rewrite the first test to log in through `LoginPage` | Successful login test passes and contains no locators |
| 3 | 1 | `data/users.json`, the `users`, `login_page` and `logged_in_page` fixtures | A test can start already logged in with one argument |
| 4 | 1 | Locked user, wrong password and parametrized empty-field tests, each checking the exact error message | All login cases pass; `pytest -k login -v` shows each case by name |
| 5 | 1 | `inventory_page.py` (sort dropdown, names, prices, add buttons) and the parametrized sorting test | All four sort orders pass |
| 6 | 1 | `cart_page.py` and `test_cart.py`: add, remove, badge count | Badge shows the right number after each action, and disappears at zero |
| 7 | 1 | `checkout_page.py`, `cart_with_items` fixture and `test_checkout.py`: complete order, missing details, total check | Order reaches "Thank you for your order!"; total = item total + tax |
| 8 | 1 | Register `smoke` and `regression` markers in `pytest.ini` (with `--strict-markers`); add `--tracing retain-on-failure --screenshot only-on-failure` to the default options; force one failure to check the trace opens with `playwright show-trace` | `pytest -m smoke` runs only smoke tests; a failing test leaves a trace in `test-results/` |
| 9 | 1 | `.github/workflows/tests.yml`: Python setup, pip cache, `playwright install --with-deps chromium`, run pytest, upload `test-results/` as an artifact (`if: always()`) | Push to GitHub and the workflow goes green; a forced failure uploads its trace |
| 10 | 1 | `README.md`: what it tests, setup, run commands (all, smoke, headed, other browser), how to open a trace, project layout, status badge | A fresh clone works by following only the README; badge shows passing |

## Stability check (part of steps 9 and 10)

- Locally: `pytest --count=3` with `pytest-repeat` (dev-only dependency), or run `pytest` three times by hand
- CI: re-run the workflow twice from the Actions tab, or add a temporary matrix of three runs. Record the three green runs before calling it done
- Do **not** add `pytest-rerunfailures`. Automatic retries hide flaky tests instead of fixing them

## Risks

- **Public site:** saucedemo.com is someone else's demo and can change or go down. If CI fails with no code change, check the site first. Rely only on `data-test` IDs, never on layout or CSS classes
- **Item names in tests:** product names and prices are fixed on the site today. Keep the two items used by `cart_with_items` in one place (a `products` section in `users.json`) so a site change means one edit
- **Tax rate:** the site charges 8%. Compute the expected total from the item prices on the page and assert tax and total to the cent, rather than hard-coding a final number
- **Badge at zero:** the cart badge is removed from the page, not set to "0". `badge_count()` should return 0 when the element is absent, and the test should use `expect(...).to_have_count(0)` rather than a text check
- **Login speed:** every test logs in through the UI. With 16 tests that is fine. If the suite grows, set the `session-username` cookie in the fixture instead, and keep one real UI login test
- **OneDrive:** this folder syncs, which can slow or lock `.venv`, `.git` and `test-results/`. If that happens, move the project outside OneDrive. Add `test-results/` to `.gitignore`

## Done when

- [x] Locators live in page objects, not in tests
- [x] No fixed sleeps (`grep -rnE "sleep|wait_for_timeout" tests pages` finds nothing)
- [ ] Tests pass three times in a row, locally and in CI (local: done, 48/48 with `--count=3`; CI: waiting on first push)
- [ ] Failed runs upload a trace as a CI artifact (workflow written; locally a failure leaves `trace.zip`; CI: waiting on first push)
- [ ] README has setup steps and a passing status badge (setup verified on a fresh clone; badge goes live after first push)
