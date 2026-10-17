from dataclasses import dataclass
from datetime import date
from typing import Any, Dict


@dataclass(frozen=True)
class DeadlineAlert:
    learner_phone: str
    learner_name: str
    course_title: str
    deadline: date
    request_id: str


def build_alert(alert: DeadlineAlert, today: date) -> str | None:
    days = (alert.deadline - today).days
    if days < 0 or days > 2:
        return None
    when = "today" if days == 0 else f"in {days} day" + ("s" if days != 1 else "")
    return f"Hi {alert.learner_name}, {alert.course_title} is due {when}."


def send_deadline_alert(infrai: Any, alert: DeadlineAlert, today: date) -> Dict[str, Any] | None:
    message = build_alert(alert, today)
    if message is None:
        return None
    return infrai.sms.send({"to": alert.learner_phone, "body": message, "idempotency_key": alert.request_id})


def educator_report(infrai: Any, message_id: str) -> Dict[str, Any]:
    return infrai.sms.status(message_id)
