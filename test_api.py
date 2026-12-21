import unittest
from fastapi.testclient import TestClient
from api import app, bookings, history

client = TestClient(app)





def send(e, b, a):
    return client.post("/events", json=dict(event_id=e, booking_id=b, action=a,
                                             slot_id="north-noor-1600"))


class EventTests(unittest.TestCase):
    def setUp(self):
        bookings.clear()
        history.clear()

    def test_retry_and_conflicting_reuse(self):
        first = send("1", "A", "hold")
        assert first.status_code == 200
        assert send("1", "A", "hold").json() == first.json()
        assert send("1", "B", "hold").status_code == 409


    def test_decline_releases_slot(self):
        send("1", "A", "hold")
        assert send("2", "B", "hold").status_code == 409
        assert send("3", "A", "decline").json()["status"] == "declined"
        assert send("4", "B", "hold").status_code == 200


    def test_late_expiry_cannot_cancel_a_confirmed_booking(self):
        send("1", "A", "hold")
        send("2", "A", "confirm")
        assert send("3", "A", "expire").status_code == 409
        assert send("4", "B", "hold").status_code == 409
        assert send("5", "A", "cancel").status_code == 200
        assert send("6", "B", "hold").status_code == 200


    def test_expired_hold(self):
        send("1", "A", "hold")
        assert send("2", "A", "expire").json()["status"] == "expired"
        assert send("3", "A", "confirm").status_code == 409
        assert send("4", "B", "hold").status_code == 200
