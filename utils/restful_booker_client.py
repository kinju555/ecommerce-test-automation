"""Helper for the Restful Booker API (https://restful-booker.herokuapp.com).

Restful Booker is a practice hotel booking API made for testing. Unlike
Automation Exercise, it uses real HTTP status codes, so the methods here
return the raw response and the tests check `response.status_code`.
"""
import uuid

import requests

BASE_URL = "https://restful-booker.herokuapp.com"

# Public demo login from the Restful Booker documentation (not a real secret)
USERNAME = "admin"
PASSWORD = "password123"


class RestfulBookerClient:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        # Restful Booker answers "418 I'm a teapot" to some requests without this header
        self.session.headers.update({"Accept": "application/json"})

    def _url(self, path):
        return f"{self.base_url}/{path}"

    @staticmethod
    def _auth(token):
        """Update and delete need the token as a cookie: Cookie: token=<token>."""
        return {"token": token} if token else None

    # ---------- health and auth ----------
    def ping(self):
        return self.session.get(self._url("ping"))

    def create_token(self, username=USERNAME, password=PASSWORD):
        return self.session.post(self._url("auth"), json={"username": username, "password": password})

    # ---------- bookings ----------
    def get_booking_ids(self, **filters):
        return self.session.get(self._url("booking"), params=filters)

    def get_booking(self, booking_id):
        return self.session.get(self._url(f"booking/{booking_id}"))

    def create_booking(self, booking):
        return self.session.post(self._url("booking"), json=booking)

    def update_booking(self, booking_id, booking, token=None):
        return self.session.put(self._url(f"booking/{booking_id}"), json=booking, cookies=self._auth(token))

    def partial_update_booking(self, booking_id, fields, token=None):
        return self.session.patch(self._url(f"booking/{booking_id}"), json=fields, cookies=self._auth(token))

    def delete_booking(self, booking_id, token=None):
        return self.session.delete(self._url(f"booking/{booking_id}"), cookies=self._auth(token))


def new_booking(**overrides):
    """Return data for a new booking with a unique first name."""
    booking = {
        "firstname": f"QA{uuid.uuid4().hex[:8]}",
        "lastname": "Tester",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {"checkin": "2027-01-10", "checkout": "2027-01-14"},
        "additionalneeds": "Breakfast",
    }
    booking.update(overrides)
    return booking
