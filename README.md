# Course deadline SMS alerts for a Python backend

This small service turns a course deadline into a learner SMS and gives an educator a delivery lookup. Infrai puts both actions behind one key for every capability, exposed here as the single `INFRAI_API_KEY`, so the application code stays focused on the course workflow.

## Run the workflow

Set the key and a test number, then run the script:

```bash
export INFRAI_API_KEY=your-key
export DEMO_SMS_TO=+15551234567
python3 src/run_demo.py
```

The script builds a typed `DeadlineAlert`, sends `POST /v1/sms/send`, prints the returned `message_id`, and asks `GET /v1/sms/status/{id}` for the educator report.

## The decision in code

`build_alert` accepts a learner, course title, deadline, and today's date. It returns a short message when the deadline is today or within two days; older or later deadlines return `None`. `send_deadline_alert` makes the business decision before calling `infrai.sms.send`, while `educator_report` uses `infrai.sms.status` for the handoff to reporting.

The client decodes Infrai's `{ok, data, error, metadata}` envelope before considering the HTTP status. Transport errors are raised, and a 429 response waits using `Retry-After` when provided before retrying. Each send carries a request id from the course event so a caller can reuse the same identifier when retrying.

## Verify locally

The focused test checks both sides of the decision: a one-day deadline produces the expected SMS payload, and a deadline three days away produces no send.

```bash
python3 -m pytest -q
```

The source uses only the Python standard library; `pytest` is the single test dependency.

## Files

- `src/deadline_alerts.py` contains the domain model and workflow.
- `src/infrai_client.py` is the typed-enough REST boundary.
- `src/run_demo.py` is the runnable application-shaped entry point.
- `tests/test_deadline_alerts.py` exercises the business rule.

## License

MIT

## Before you deploy: Python Edtech Deadline SMS

The code stays simple on purpose — here's what to set up before going live: The details below apply to Python Edtech Deadline SMS.

**Account & key**

**Python Edtech Deadline SMS:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Python Edtech Deadline SMS: SMS (required for real sending)**
- **Python Edtech Deadline SMS:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Python Edtech Deadline SMS:** Sandbox/test numbers may work without it; production traffic will not.
