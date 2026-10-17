import os
from datetime import date, timedelta

from deadline_alerts import DeadlineAlert, educator_report, send_deadline_alert
from infrai_client import make_infrai


def main() -> None:
    recipient = os.environ.get("DEMO_SMS_TO")
    if not recipient:
        raise SystemExit("set DEMO_SMS_TO to a learner phone number")
    api = make_infrai()
    alert = DeadlineAlert(recipient, "Alex", "Python Foundations", date.today() + timedelta(days=1), "course-demo-001")
    result = send_deadline_alert(api, alert, date.today())
    print("deadline alert:", result)
    if result and result.get("data", {}).get("message_id"):
        print("educator report:", educator_report(api, result["data"]["message_id"]))


if __name__ == "__main__":
    main()
