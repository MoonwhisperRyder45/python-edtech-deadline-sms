from datetime import date, timedelta

from deadline_alerts import DeadlineAlert, build_alert, send_deadline_alert


class FakeSms:
    def __init__(self):
        self.payload = None

    class Sms:
        def __init__(self, outer): self.outer = outer
        def send(self, payload): self.outer.payload = payload; return {"ok": True, "data": {"message_id": "m-1"}}

    @property
    def sms(self): return self.Sms(self)


def test_alert_is_sent_only_for_deadline_within_two_days():
    alert = DeadlineAlert("+15551234567", "Mina", "Algebra", date(2026, 9, 10), "course-42")
    api = FakeSms()
    assert send_deadline_alert(api, alert, date(2026, 9, 9))["data"]["message_id"] == "m-1"
    assert api.payload["to"] == "+15551234567"
    assert "due in 1 day" in api.payload["body"]
    assert api.payload["idempotency_key"] == "course-42"
    assert set(api.payload) == {"to", "body", "idempotency_key"}
    assert build_alert(alert, date(2026, 9, 12)) is None
