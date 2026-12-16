"""Small helper around the Automation Exercise REST API.

Note: this API always answers with HTTP status 200. The real result code
is inside the JSON body as "responseCode", so tests check that field.
The body is also sent as text/html, so we parse it with json.loads().
"""
import json
import uuid

import requests

from utils.config import API_URL


class ApiClient:
    def __init__(self):
        self.session = requests.Session()

    def _parse(self, response):
        return json.loads(response.text)

    # ---------- products ----------
    def get_products(self):
        return self._parse(self.session.get(f"{API_URL}/productsList"))

    def post_products(self):
        return self._parse(self.session.post(f"{API_URL}/productsList"))

    def get_brands(self):
        return self._parse(self.session.get(f"{API_URL}/brandsList"))

    def search_product(self, term=None):
        data = {"search_product": term} if term is not None else {}
        return self._parse(self.session.post(f"{API_URL}/searchProduct", data=data))

    # ---------- accounts ----------
    def create_account(self, user):
        return self._parse(self.session.post(f"{API_URL}/createAccount", data=user))

    def verify_login(self, email, password):
        data = {"email": email, "password": password}
        return self._parse(self.session.post(f"{API_URL}/verifyLogin", data=data))

    def delete_account(self, email, password):
        data = {"email": email, "password": password}
        return self._parse(self.session.delete(f"{API_URL}/deleteAccount", data=data))

    def get_user_by_email(self, email):
        return self._parse(
            self.session.get(f"{API_URL}/getUserDetailByEmail", params={"email": email})
        )

    def update_account(self, user):
        return self._parse(self.session.put(f"{API_URL}/updateAccount", data=user))

    # ---------- negative cases ----------
    def verify_login_with_data(self, data):
        """Send any form data to verifyLogin, e.g. with a missing field."""
        return self._parse(self.session.post(f"{API_URL}/verifyLogin", data=data))

    def delete_verify_login(self):
        return self._parse(self.session.delete(f"{API_URL}/verifyLogin"))

    def put_brands(self):
        return self._parse(self.session.put(f"{API_URL}/brandsList"))

    # ---------- raw response (for timing checks) ----------
    def get_products_response(self):
        return self.session.get(f"{API_URL}/productsList")


def new_test_user():
    """Return data for a brand-new user with a unique email address."""
    unique = uuid.uuid4().hex[:8]
    return {
        "name": f"QA Tester {unique}",
        "email": f"qa.tester.{unique}@example.com",
        "password": "Test1234!",
        "title": "Mrs",
        "birth_date": "15",
        "birth_month": "7",
        "birth_year": "1996",
        "firstname": "QA",
        "lastname": "Tester",
        "company": "Test GmbH",
        "address1": "Teststrasse 1",
        "address2": "",
        "country": "Germany",
        "zipcode": "30455",
        "state": "Niedersachsen",
        "city": "Hannover",
        "mobile_number": "0123456789",
    }
