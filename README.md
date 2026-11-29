# E-commerce Test Automation Framework

Automated UI and API tests for [Automation Exercise](https://automationexercise.com), a practice online shop.
Built with **Python, pytest, Selenium WebDriver and requests**, using the **Page Object Model**, and run automatically on every push with **GitHub Actions**.

## What is tested

| Area | Test | Type |
| --- | --- | --- |
| Login | Login with valid email and password | UI |
| Login | Login with wrong password shows an error | UI |
| Products | Products page lists products | UI |
| Products | Search returns only matching products | UI |
| Cart | Added product appears in the cart | UI |
| Products API | Get all products (fields checked) | API |
| Products API | POST to products list returns 405 | API |
| Brands API | Get all brands | API |
| Search API | Search returns results (3 search terms) | API |
| Search API | Search without parameter returns 400 | API |
| Account API | Create account, verify login, delete account | API |
| Account API | Login with unknown user returns 404 | API |

Test cases are based on the site's official [test case list](https://automationexercise.com/test_cases) and [API list](https://automationexercise.com/api_list).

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
conftest.py       pytest fixtures: browser, API client, temporary test user
.github/workflows/tests.yml   CI pipeline
```

## Design decisions

- **Page Object Model:** locators live in one place, so when the site changes only the page class needs updating, not every test.
- **Explicit waits:** `WebDriverWait` waits for each element to be visible or clickable instead of using fixed `sleep()` calls, which makes tests faster and less flaky.
- **API for test setup:** UI login tests create their own user through the API and delete it afterwards. Each test is independent and leaves no test data behind.
- **Screenshots on failure:** a failed UI test saves a screenshot to `screenshots/`.

## How to run

Requirements: Python 3.10+ and Google Chrome.

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt

pytest                     # all tests
pytest -m api              # only API tests
pytest -m ui               # only UI tests
pytest --html=report.html --self-contained-html   # with HTML report
```

To run the browser without a window, set `HEADLESS=1` (Windows PowerShell: `$env:HEADLESS="1"`).

## Continuous integration

Every push runs the full suite on GitHub Actions in headless Chrome. The HTML report and any failure screenshots are uploaded as a downloadable artifact of each run.

## Planned next steps

- More UI test cases: register user, checkout, contact form
- Postman collection for the API tests
- Run the same tests in Firefox
