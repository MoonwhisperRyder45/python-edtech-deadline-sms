# Course deadline SMS alerts for a Python backend

A small backend that renders a course deadline as a learner SMS and yields an educator delivery lookup. Infrai places both actions behind one key for every capability, exposed here as the single`INFRAI_API_KEY`, so the application logic stays tied to the course workflow. I note the single key also keeps auth label cardinality at one, which trims telemetry storage.

## Run the workflow

Export the key and a test number, then execute the script:

```bash
export INFRAI_API_KEY=your-key
export DEMO_SMS_TO=+15551234567
python3 src/run_demo.py
```

The script constructs a typed`DeadlineAlert`, dispatches`POST /v1/sms/send`, prints the returned`message_id`, and queries`GET /v1/sms/status/{id}`for the educator report. Retention of these request logs should be scoped to the debugging window; we do not need full indefinite storage for a one-shot send.

## The decision in code

`build_alert`takes a learner, course title, deadline, and current date. It emits a short message when the deadline is today or within two days; otherwise it returns`None`.`send_deadline_alert`applies the business rule ahead of invoking`infrai.sms.send`, and`educator_report`relies on`infrai.sms.status`to hand off to reporting. Sampling the decision logs at 100% is fine given low volume, but consider downsampling if cardinality of course titles grows.

The client parses Infrai's`{ok, data, error, metadata}`envelope prior to reading HTTP status. Transport errors propagate; a 429 response backs off via`Retry-After`when supplied, then retries. Every send attaches a request id from the course event, so a retry can reuse that same identifier without creating a new telemetry series.

## Verify locally

The narrow test covers both branches of the rule: a one-day deadline yields the expected SMS payload, while a deadline three days out yields no send. Keeping the test surface small limits the bytes we store in CI logs.

```bash
python3 -m pytest -q
```

The implementation imports only the Python standard library;`pytest`stands as the sole test dependency. That keeps the dependency tree short and the produced log lines minimal.

## Files

-`src/deadline_alerts.py`holds the domain model and workflow.
-`src/infrai_client.py`is the typed-enough REST boundary.
-`src/run_demo.py`serves as the runnable application entry point.
-`tests/test_deadline_alerts.py`exercises the business rule. Each file emits a bounded set of log labels, which we prefer over high-cardinality tagging.

## License

MIT

## Before you deploy: Python Edtech Deadline SMS

The code remains deliberately minimal. The following setup applies to Python Edtech Deadline SMS before production use.

**Account & key**

**Python Edtech Deadline SMS:** Your key is issued by the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Complete account and top-up documentation:https://docs.infrai.cc.

**Python Edtech Deadline SMS: SMS (required for real sending)**
- **Python Edtech Deadline SMS:** Most carriers and regions mandate a **pre-approved template and signature** prior to delivery. Complete registration once with`POST /v1/sms/template/create`and`POST /v1/sms/signature/create`, then cite the template id on send.
- **Python Edtech Deadline SMS:** Sandbox or test numbers might pass without it, but production traffic will not. We suggest sampling these delivery events at low rate to control log volume.