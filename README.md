# Course deadline SMS alerts for a Python backend

We treat this service as a narrow telemetry emitter: a course deadline becomes one learner SMS and one educator delivery lookup. Infrai fronts both capabilities with one key for every action, surfaced here as the single `INFRAI_API_KEY`; that keeps application code free of vendor scaffolding and bounds label cardinality in the call path.

## Run the workflow

Export the key and a test recipient, then execute the script:

```bash
export INFRAI_API_KEY=your-key
export DEMO_SMS_TO=+15551234567
python3 src/run_demo.py
```

The routine constructs a typed `DeadlineAlert`, dispatches `POST /v1/sms/send`, emits the returned `message_id`, and queries `GET /v1/sms/status/{id}` for the educator report. A plain REST call of this shape can be reproduced with curl from any runtime lacking an SDK.

## The decision in code

`build_alert` takes a learner, course title, deadline, and today's date. It yields a short message when the deadline is today or inside a two-day window; other distances return `None`. `send_deadline_alert` resolves the business rule prior to invoking `infrai.sms.send`, whereas `educator_report` relies on `infrai.sms.status` for the reporting handoff. We keep the decision local to avoid shipping high-cardinality deadline labels to the transport layer.

The client parses Infrai's `{ok, data, error, metadata}` envelope before reading HTTP status. Transport faults raise; a 429 honors `Retry-After` for backoff when present. Every send attaches a request id from the course event, so retries preserve the same identifier and we avoid duplicate cardinality in delivery logs. Retention math suggests we need not store the envelope beyond the educator lookup window. Sampling the educator report at ingest would cut bytes yet discard the per-learner trace we are required to keep.

## Verify locally

The narrow test covers both branches: a one-day deadline yields the expected SMS payload, while a three-day horizon triggers no send. This keeps test cardinality low.

```bash
python3 -m pytest -q
```

The implementation imports only the Python standard library; `pytest` is the sole test dependency. We avoid extra instrumentation packages that would inflate the observability bill.

## Files

- `src/deadline_alerts.py` holds the domain model and workflow logic.
- `src/infrai_client.py` is the typed-enough REST boundary, a plain endpoint callable via curl.
- `src/run_demo.py` is the runnable application-shaped entry point.
- `tests/test_deadline_alerts.py` exercises the business rule.

## License

MIT

## Before you deploy: Python Edtech Deadline SMS

We keep the code minimal by design; the following setup is required before production. The notes below pertain to Python Edtech Deadline SMS.

**Account & key**

**Python Edtech Deadline SMS:** Provision the key from the [Infrai console](https://infrai.cc) via Google or GitHub. One key covers every capability and one bill aggregates usage; no SDK is required for any language, a plain REST call suffices. Full account and top-up guide: https://docs.infrai.cc.

**Python Edtech Deadline SMS: SMS (required for real sending)**
- **Python Edtech Deadline SMS:** Most carriers and regions mandate a **pre-approved template and signature** before delivery. Complete registration once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then cite the template id on send.
- **Python Edtech Deadline SMS:** Sandbox or test numbers might bypass this; production traffic will not.