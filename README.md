# E-commerce Test Automation Framework

Automated UI and API tests for [Automation Exercise](https://automationexercise.com), a practice online shop.
Built with **Python, pytest, Selenium WebDriver and requests**, using the **Page Object Model**, plus a **Postman collection** for manual and exploratory API testing.

## What is tested

| Area | Test | Type | Suite |
| --- | --- | --- | --- |
| Login | Login with valid email and password | UI | – |
| Login | Login with wrong password shows an error | UI | – |
| Products | Products page lists products | UI | smoke |
| Products | Search returns matching products | UI | regression |
| Cart | Added product appears in the cart | UI | smoke |
| Products API | Get all products (fields checked) | API | – |
| Products API | POST to products list returns 405 | API | – |
| Brands API | Get all brands | API | – |
| Search API | Search returns results (3 search terms) | API | – |
| Search API | Search without parameter returns 400 | API | – |
| Account API | Create account, verify login, delete account | API | – |
| Account API | Login with unknown user returns 404 | API | – |

Test cases are based on the site's official [test case list](https://automationexercise.com/test_cases) and [API list](https://automationexercise.com/api_list).

## Postman collection

The `postman/` folder contains a Postman collection with **14 requests** for the Automation Exercise API, saved in Postman's local file format (one YAML file per request):

| Folder | Requests |
| --- | --- |
| Products | Get all products, get all brands, search product |
| Account lifecycle | Create account → verify login → get user details → update account → delete account |
| Negative tests | Wrong HTTP methods (405), missing parameters (400), unknown user (404) |

- **Environment:** `Automation Exercise` holds `baseUrl` and `password`.
- **Request chaining:** a pre-request script in *Create account* generates a unique email and stores it in a collection variable, so the whole account lifecycle runs with one fresh test user and leaves no data behind.
- **Note:** this API always returns HTTP 200. The real result is in the JSON body as `responseCode`.

To use it: open the project folder in Postman, select the **Automation Exercise** environment, then right-click the collection → **Run collection**.

## Project structure

```
pages/            Page objects: locators and actions for each page
  base_page.py    Shared actions: waits, clicks, typing, cookie pop-up
  login_page.py
  products_page.py
  cart_page.py
tests/
  ui/             Selenium browser tests
  api/            REST API tests with requests
utils/
  api_client.py   Helper for calling the API + test user generator
  config.py       Base URL, headless mode, timeouts
postman/
  collections/    Postman collection (one YAML file per request)
  environments/   Postman environment (baseUrl, password)
conftest.py       pytest fixtures: browser, API client, temporary test user
```

## Design decisions

- **Page Object Model:** locators live in one place, so when the site changes only the page class needs updating, not every test.
- **Explicit waits:** `WebDriverWait` waits for each element to be visible or clickable instead of using fixed `sleep()` calls, which makes tests faster and less flaky.
- **API for test setup:** UI login tests create their own user through the API and delete it afterwards. Each test is independent and leaves no test data behind.
- **Smoke vs regression:** pytest markers separate a quick smoke suite from wider regression checks.
- **Screenshots on failure:** a failed UI test saves a screenshot to `screenshots/`.

## How to run

Requirements: Python 3.9+ and Google Chrome (Firefox optional).

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt

pytest                         # all tests
pytest -m api                  # only API tests
pytest -m ui                   # only UI tests
pytest -m smoke                # quick smoke suite
pytest -m ui --browser firefox # UI tests in Firefox
pytest --html=report.html --self-contained-html   # with HTML report
```

To run the browser without a window, set `HEADLESS=1` (macOS/Linux: `HEADLESS=1 pytest -m ui`).

## Planned next steps

- Automated test scripts in the Postman collection (with Postbot, Postman's AI assistant)
- GitHub Actions: run pytest and the Postman collection on every push
- More UI test cases: register user, contact form, product quantity
- More API tests: user CRUD and JSON schema validation
