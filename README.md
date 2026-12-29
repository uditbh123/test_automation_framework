# 🧪 Test Automation Framework
### Playwright · PyTest · Robot Framework · API testing · CI/CD

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat&logo=python)
![Playwright](https://img.shields.io/badge/Playwright-1.58-green?style=flat&logo=playwright)
![PyTest](https://img.shields.io/badge/PyTest-9.0-orange?style=flat&logo=pytest)
![CI](https://img.shields.io/badge/CI-GitHub_Actions-black?style=flat&logo=githubactions)
[![Test Suite](https://github.com/uditbh123/test_automation_framework/actions/workflows/tests.yml/badge.svg)](https://github.com/uditbh123/test_automation_framework/actions/workflows/tests.yml)

---

## 📌 What Is This Project?

This is a **production-style UI test automation framework** built from scratch using Python, Playwright, and PyTest.

The goal is not just to write test scripts — it's to build the kind of **scalable, maintainable testing infrastructure** used by real QA teams at software companies. Every design decision (folder structure, fixtures, page objects, CI pipeline) mirrors real-world industry practices.

> **Target application:** [SauceDemo](https://www.saucedemo.com/) — a practice e-commerce app designed for QA automation training.

---

## 🚀 Tech Stack

| Tool | Purpose |
|---|---|
| **Python 3.11** | Core programming language |
| **Playwright** | Browser automation (Chromium) |
| **PyTest** | Test runner and assertion framework |
| **Requests** | API tests |
| **Robot Framework** | Business-readable tests on top of the same page objects |
| **pytest-html** | HTML test report generation |
| **GitHub Actions** | CI/CD — runs tests automatically on every push |

---

## 🏗️ Framework Architecture

This framework is built around the **Page Object Model (POM)** design pattern — separating *what to test* from *how to interact with the UI*.

```
test_automation_framework/
│
├── .github/
│   └── workflows/
│       └── tests.yml              → CI/CD pipeline (GitHub Actions)
│
├── pages/                         → UI interaction logic (HOW to test)
│   ├── __init__.py
│   ├── login_page.py              → LoginPage class with locators & methods
│   ├── inventory_page.py          → InventoryPage class with locators & methods
│   ├── cart_page.py               → CartPage class with locators & methods
│   └── checkout_page.py           → CheckoutPage class covering all 3 checkout steps
│
├── tests/                         → Test cases (WHAT to test)
│   ├── __init__.py
│   ├── test_login.py              → 4 parametrized login scenarios
│   ├── login_test_data.py         → Login test data (credentials & expected results)
│   ├── test_inventory.py          → 6 inventory page scenarios
│   ├── test_cart.py               → 7 cart page scenarios
│   ├── test_checkout.py           → 8 checkout flow scenarios
│   ├── test_e2e.py                → 1 complete end-to-end user journey
│   └── api/test_booking.py        → 14 API tests
│
├── api/
│   └── booking_client.py          → Client for the Restful Booker API
│
├── robot/
│   ├── shop.robot                 → 3 business-readable scenarios
│   └── ShopLibrary.py             → Keywords built on the page objects
│
├── utils/                         → Reusable helper functions
│   ├── __init__.py
│   ├── waits.py                   → Waits until a page is really on screen
│   └── screenshot.py              → Auto screenshot capture on failure
│
├── reports/                       → Generated after test run (gitignored)
│   ├── report.html                → Full HTML test report
│   └── screenshots/               → Failure screenshots
│
├── tests/conftest.py              → PyTest fixtures, logging, failure hooks
├── pytest.ini                     → PyTest configuration
├── requirements.txt               → Project dependencies
└── README.md
```

---

## 🧠 How It Works — The Full Flow

```
pytest -v
  │
  ├── pytest.ini             → sets testpaths, auto-generates HTML report
  ├── conftest.py            → manages browser lifecycle per test
  │     ├── saucedemo_page      → browser at saucedemo.com (login + e2e tests)
  │     ├── logged_in_page      → browser logged in (inventory tests)
  │     ├── cart_page_ready     → logged in + item in cart (cart tests)
  │     └── checkout_ready      → logged in + item in cart + on checkout (checkout tests)
  │
  ├── test_login.py          → 4 parametrized login scenarios
  │     └── login_page.py    → fills form, clicks login, verifies result
  │
  ├── test_inventory.py      → 6 inventory scenarios
  │     └── inventory_page.py → sorts, counts products, adds to cart
  │
  ├── test_cart.py           → 7 cart scenarios
  │     └── cart_page.py     → reads items, removes products, navigates
  │
  ├── test_checkout.py       → 8 checkout scenarios
  │     └── checkout_page.py → fills form, verifies summary, completes order
  │
  ├── test_e2e.py            → 1 complete user journey (all 4 page objects)
  │     └── Login → Inventory → Cart → Checkout → Confirmation
  │
  └── on failure → screenshot captured automatically → saved to reports/
```

**Key design decisions:**
- `scope="function"` on fixtures — every test gets a **fresh browser** with clean state, preventing test pollution
- **Fixture chaining** — each fixture builds on the previous one, no setup code ever appears inside test files:
  ```
  saucedemo_page → logged_in_page → cart_page_ready → checkout_ready
  ```
- `wait_for_page()` after every navigation — waits for the URL **and** the page title. The shop is a single-page app, so its URL changes before the new page is drawn. Waiting for the URL alone made 8 of the 26 UI tests fail against a fast local copy of the shop
- **Single CheckoutPage class** covers all 3 checkout steps — tests flow naturally step 1 → step 2 → step 3
- **E2E data flow** — product name and price captured in inventory are verified again in cart, checkout summary and order total
- `pytest_runtest_makereport` hook — automatically captures screenshots on failure without any extra code in test files

---

## ✅ Implemented Test Scenarios

### 🔐 Login Tests — `test_login.py` (4 tests)

All 4 scenarios driven by a single parametrized test function:

| # | Scenario | Credentials | Expected Outcome |
|---|---|---|---|
| 1 | Valid login | `standard_user` / `secret_sauce` | Redirected to inventory page |
| 2 | Invalid credentials | `invalid_user` / `wrong_password` | Error: "Username and password do not match" |
| 3 | Empty fields | ` ` / ` ` | Error: "Username is required" |
| 4 | Locked out user | `locked_out_user` / `secret_sauce` | Error: "Sorry, this user has been locked out" |

---

### 🛍️ Inventory Tests — `test_inventory.py` (6 tests)

All tests start already logged in via the `logged_in_page` fixture:

| # | Scenario | What It Verifies |
|---|---|---|
| 1 | Page loads correctly | URL contains `/inventory.html` and title is "Products" |
| 2 | Six products displayed | Exactly 6 product cards are visible |
| 3 | Products are complete | Every card has a name, price and Add to Cart button |
| 4 | Sort by name A→Z | Product names appear in alphabetical order |
| 5 | Sort by price low→high | Prices appear in ascending order |
| 6 | Add to cart updates badge | Cart badge changes from 0 to 1 after adding a product |

---

### 🛒 Cart Tests — `test_cart.py` (7 tests)

All tests start with a product already in the cart via the `cart_page_ready` fixture:

| # | Scenario | What It Verifies |
|---|---|---|
| 1 | Cart page loads | URL contains `/cart.html` and title is "Your Cart" |
| 2 | Added product appears | Product added from inventory is visible in cart |
| 3 | Correct item count | Cart shows exactly 1 item after adding one product |
| 4 | Valid product price | Price in cart is a positive number |
| 5 | Remove empties cart | Clicking Remove clears cart and hides badge |
| 6 | Continue Shopping | Button navigates back to `/inventory.html` |
| 7 | Checkout navigation | Checkout button navigates to `/checkout-step-one.html` |

---

### 💳 Checkout Tests — `test_checkout.py` (8 tests)

All tests start on checkout step 1 via the `checkout_ready` fixture:

| # | Scenario | What It Verifies |
|---|---|---|
| 1 | Checkout page loads | URL contains `/checkout-step-one.html` and title is correct |
| 2 | Empty fields show error | Clicking Continue with no input shows "First Name is required" |
| 3 | Missing last name error | Partial input shows specific "Last Name is required" error |
| 4 | Valid info → step 2 | Correct form data navigates to `/checkout-step-two.html` |
| 5 | Order summary correct | Product added to cart appears in order summary |
| 6 | Price total is correct | Item total + tax = total price shown on summary page |
| 7 | Finish completes order | Clicking Finish lands on confirmation with success message |
| 8 | Cancel returns to cart | Clicking Cancel navigates back to `/cart.html` |

---

### 🎯 End-to-End Test — `test_e2e.py` (1 test)

Uses only the bare `saucedemo_page` fixture — no pre-setup, no isolation. Simulates a complete real user journey in a single test, verifying data flows correctly through every page:

| Step | Action | Assertion |
|---|---|---|
| 1 | Login as standard_user | Successfully lands on inventory page |
| 2 | Sort products by price low→high | Cheapest product name and price captured |
| 3 | Add cheapest product to cart | Cart badge updates to 1 |
| 4 | Navigate to cart | Correct product name and price appear in cart |
| 5 | Fill checkout information | Navigates to order summary page |
| 6 | Review order summary | Product matches, item total + tax = total |
| 7 | Click Finish | Confirmation page shows "Thank you for your order!" |

---

### 🔌 API Tests — `tests/api/test_booking.py` (14 tests)

Target: [Restful Booker](https://github.com/mwinteringham/restful-booker), a practice booking API. The tests cover login, create, read, search, update and delete, requests without a valid token, unknown bookings and missing fields.

Each test creates its own booking and removes it afterwards, so tests do not depend on each other.

### 🤖 Robot Framework — `robot/shop.robot` (3 scenarios)

A customer buys the cheapest product, a locked-out customer is refused, and a wrong password is refused. The keywords reuse the page objects, so a changed button is fixed in one place for both suites.

### 🐞 Bugs found

| Where | Expected | Actual |
|---|---|---|
| `POST /booking` with a required field missing | `400 Bad Request` | `500 Internal Server Error` |

The API test records the current behaviour, so it will fail if the API starts answering correctly.

---

## 📊 Test Reports & Screenshots

Every test run automatically generates:

- **`reports/report.html`** — full HTML report with test names, pass/fail status, logs and duration
- **`reports/screenshots/`** — screenshot of the browser at the exact moment a test fails

The HTML report is also uploaded as a **downloadable artifact** on every GitHub Actions run.

---

## ⚙️ Setup & Running Locally

### 1. Clone the repository
```bash
git clone https://github.com/uditbh123/test_automation_framework.git
cd test_automation_framework
```

### 2. Create and activate virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Playwright browser
```bash
python -m playwright install chromium
```

### 5. Run the tests
```bash
pytest --ignore=tests/api -v     # UI tests
pytest tests/api -v              # API tests
robot --outputdir reports/robot robot
```

By default these use the public practice sites. Optional environment variables:

| Variable | Use |
|---|---|
| `UI_BASE_URL` | Another copy of the shop, for example `http://localhost:3000` |
| `API_BASE_URL` | Another copy of the booking API |
| `BROWSER_CHANNEL` | An installed browser, for example `chrome` |
| `CI=true` | Run without a visible browser window |

### 6. Run only E2E test with live step output
```bash
pytest tests/test_e2e.py -v -s
```

The HTML report is automatically generated at `reports/report.html`.

---

## 🔁 CI/CD Pipeline

This project uses **GitHub Actions** to run the full test suite automatically on every push to `main` and on every pull request.

Three jobs run side by side: UI tests, API tests and Robot Framework. If any test fails, its job fails, so a green check means every test passed. Each job uploads its report even when tests fail.

The API job starts its own copy of Restful Booker at a fixed version, so its results do not depend on a shared public server.

> Tests run headless in CI automatically — the `conftest.py` checks for the `CI` environment variable and switches mode accordingly.

---

## 🗺️ Roadmap

| Phase | Feature | Status |
|---|---|---|
| 1 | Login tests — 4 scenarios | ✅ Complete |
| 2 | Inventory page tests — 6 scenarios | ✅ Complete |
| 3 | Cart functionality tests — 7 scenarios | ✅ Complete |
| 4 | Checkout flow tests — 8 scenarios | ✅ Complete |
| 5 | End-to-end user journey test | ✅ Complete |
| 6 | API tests — 14 tests | ✅ Complete |
| 7 | Robot Framework — 3 scenarios | ✅ Complete |
| — | Cross-browser testing (Firefox, WebKit) | 🔜 Planned |
| — | Docker support | 🔜 Planned |

---

## 📁 Key Files Explained

**`conftest.py`** — The backbone of the framework. Contains four chained fixtures covering every stage of the user journey. Also handles session logging and the failure screenshot hook.

**`pages/login_page.py`** — Page Object for the login page. All locators and interactions live here. Tests never touch Playwright directly.

**`pages/inventory_page.py`** — Page Object for the inventory page. Handles product counting, sorting, price extraction and cart interactions. Converts price strings like `"$9.99"` to floats for reliable numeric comparison.

**`pages/cart_page.py`** — Page Object for the cart page. Handles reading cart items, verifying prices, removing products and navigating to checkout or back to inventory.

**`pages/checkout_page.py`** — Page Object covering all 3 checkout steps in a single class. Step 1 handles form filling and error validation. Step 2 handles order summary and price verification. Step 3 handles the confirmation message.

**`tests/test_e2e.py`** — The most complete test in the project. Uses all 4 page objects together to simulate a real user journey from login to order confirmation. Data captured in one step is verified in subsequent steps, ensuring the entire system works end to end.

**`tests/login_test_data.py`** — Pure data file. No test logic, just the list of login scenarios. Keeping data separate from logic makes adding new scenarios trivial.

**`pytest.ini`** — Central configuration. Defines test discovery path, default CLI options, and live logging. Ensures `pytest` works correctly for everyone who clones the repo.

**`.github/workflows/tests.yml`** — The CI pipeline. Defines every step the GitHub Actions robot follows to install, run and report tests on every push.

---

## 👨‍💻 Author

**Udit** — building real-world QA automation skills through hands-on projects.
