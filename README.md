# E-commerce Test Automation Framework

Automated UI and API tests for [Automation Exercise](https://automationexercise.com), a practice online shop.
Built with **Python, pytest, Selenium WebDriver and requests**, using the **Page Object Model**, plus a **Postman collection with automated assertions**.
All tests run automatically on every push with **GitHub Actions**: pytest API tests, UI tests in Chrome and Firefox, and the Postman collection with **Newman**.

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

## Restful Booker API tests (pytest)

16 pytest tests for [Restful Booker](https://restful-booker.herokuapp.com), a practice hotel booking API made for testing. They run in CI on every push.

| Area | Tests | Suite |
| --- | --- | --- |
| Health | Ping returns 201 | smoke |
| Auth | Valid login returns a token | smoke |
| Auth | Invalid logins return no token (3 cases: wrong password, unknown user, empty values) | regression |
| Booking CRUD | Create booking (response matches JSON schema and sent data) | smoke |
| Booking CRUD | Get booking, search by first name, update (PUT), partial update (PATCH) | regression |
| Booking CRUD | Delete booking (201), then it returns 404 | smoke |
| Negative | Update without token / with invalid token (403), delete without token (403, booking still exists) | regression |
| Negative | Non-existent booking IDs return 404 (2 cases) | regression |

- **Fixtures** (`tests/restful_booker/conftest.py`): one API client and one auth token per test run; a `booking` fixture creates a fresh booking for each test and deletes it afterwards.
- **Real status codes:** unlike Automation Exercise, this API uses HTTP status codes, so the tests check `response.status_code`, including two documented quirks: *ping* and *delete* answer **201**.
- **Run only these tests:** `pytest -m restful_booker`

## Postman collections

The `postman/` folder contains two Postman collections, saved in Postman's local file format (one YAML file per request).

### Automation Exercise API

**14 requests** for the practice shop's API:

| Folder | Requests |
| --- | --- |
| Products | Get all products, get all brands, search product |
| Account lifecycle | Create account → verify login → get user details → update account → delete account |
| Negative tests | Wrong HTTP methods (405), missing parameters (400), unknown user (404) |

- **Environment:** `Automation Exercise` holds `baseUrl` and `password`.
- **Request chaining:** a pre-request script in *Create account* generates a unique email and stores it in a collection variable, so the whole account lifecycle runs with one fresh test user and leaves no data behind.
- **Assertions:** every request has a post-response test script (`pm.test`) that checks `responseCode` and, where useful, the `message`, the returned data or the response time.
- **Note:** this API always returns HTTP 200. The real result is in the JSON body as `responseCode`, so the tests check that field instead of the HTTP status.

### Restful Booker API

**13 requests** for [Restful Booker](https://restful-booker.herokuapp.com), a practice hotel booking API made for testing. It runs in CI on every push.

| Folder | Requests |
| --- | --- |
| Health | Ping |
| Auth | Create token (saved in a collection variable) |
| Booking lifecycle | Create → get → search by name → update (PUT) → partial update (PATCH) → delete → check it's gone (404) |
| Negative tests | Wrong password, update and delete without token (403), non-existent booking (404) |

- **Environment:** `Restful Booker` holds `baseUrl` and the API's public demo login (`admin` / `password123`).
- **Authentication:** *Create token* saves the token; update and delete requests send it as a `Cookie: token=...` header.
- **Request chaining:** the token, booking ID and a unique first name are passed between requests through collection variables.
- **Real status codes:** this API uses HTTP status codes, so the tests check them directly, including two documented quirks: *ping* and *delete* answer **201** instead of 200.

To use either collection: open the project folder in Postman, select the matching environment, then right-click the collection → **Run collection**. The Runner shows each assertion as passed or failed.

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
tests/restful_booker/    Restful Booker API tests (pytest)
utils/
  restful_booker_client.py   Helper for the Restful Booker API
  restful_booker_schemas.py  JSON schemas for Restful Booker responses
  api_client.py   Helper for calling the API + test user generator
  config.py       Base URL, headless mode, timeouts
postman/
  collections/    Postman collection (one YAML file per request)
  environments/   Postman environment (baseUrl, password)
scripts/
  postman_yaml_to_json.py   Converts a YAML collection to JSON for Newman
conftest.py       pytest fixtures: browser, API client, temporary test user
.github/workflows/tests.yml   CI pipeline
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

## Continuous integration

Every push runs these GitHub Actions jobs:

| Job | What it runs |
| --- | --- |
| API tests (pytest) | `pytest -m api`: Restful Booker and Automation Exercise API tests |
| UI tests (Chrome, Firefox) | `pytest -m ui` in headless Chrome and Firefox side by side |
| Postman - Restful Booker (Newman) | Converts the YAML collection to JSON, then runs it with Newman |
| Postman - Automation Exercise (Newman) | Same, allowed to fail (see known issue below) |

Each job uploads an HTML report (and screenshots of failed UI tests) as a downloadable artifact of the run.

Postman stores each collection as one YAML file per request, but Newman only reads Postman's JSON format. `scripts/postman_yaml_to_json.py` converts them during the CI run, so the YAML files stay the single source of truth.

### Known issue: the practice site blocks CI servers

`automationexercise.com` uses bot protection. From GitHub's servers it often returns a challenge page (or **403 Forbidden**) instead of normal responses, while the same tests pass on a normal internet connection.

- **pytest:** an environment availability check (`require_site_available` in `conftest.py`) runs once per test run and is used by the Automation Exercise tests in `tests/ui/` and `tests/api/`. If the site blocks the machine, those tests are **skipped with a clear reason** instead of failing with misleading errors. Locally, the tests run normally.
- **Newman:** the Automation Exercise Postman job is marked as **allowed to fail** (`continue-on-error`), so it doesn't hide the results of the other jobs. Each Postman test checks the HTTP status first, so a blocked request fails with a clear message.

The Restful Booker tests don't depend on this check, so they always run. On GitHub, the Automation Exercise tests may show as *skipped*; run them locally to see real results. A follow-up step is to move the CI practice to a site that allows automated testing from CI servers.

## Use of AI

I used AI assistants (Claude) to help draft parts of the test code, the Postman assertions and the CI setup. I ran, reviewed and debugged everything myself, for example fixing a search assertion that didn't match the site's real search behaviour and a Postman request that failed to load because of an empty body.

## Planned next steps

- More UI test cases: register user, contact form, product quantity
- More API tests: user CRUD and JSON schema validation
