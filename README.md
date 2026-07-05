# Loan Notice Automation — Camunda BPM + Python

A business process automation demo built on a real Camunda 7 BPM engine, modeling a
loan-repayment notice workflow: check a loan's Days Past Due (DPD), and if it crosses
a threshold, dispatch a notice across multiple channels.

This mirrors loan repayment / DPD-based notice automation built in production at a
previous role, re-implemented here on top of Camunda BPM to learn and demonstrate
BPMN-based workflow orchestration.

## Architecture

- **`process/loan-notice-automation.bpmn`** — the BPMN 2.0 process definition,
  designed in Camunda Modeler. Models: start → check DPD (external task) →
  exclusive gateway (DPD >= threshold?) → send notice (external task) → end.
- **`worker/worker.py`** — a Python external task worker. Polls the Camunda engine's
  REST API for pending work on the `check-dpd` and `send-notice` topics, executes
  the corresponding business logic, and reports completion back to the engine.
- **`worker/app.py`** — a Flask API to start new process instances and query their
  status via Camunda's REST API.

The engine itself (Camunda Platform Run, a Java-based server) is treated as
infrastructure — no Java code is written; all business logic is Python, integrated
via Camunda's External Task pattern, the same integration approach used for
polyglot services in production Camunda deployments.

## Running it locally

Requires a JDK 17+ and the [Camunda Platform Run](https://downloads.camunda.cloud/release/camunda-bpm/run/)
distribution (not included in this repo — see `.gitignore`).

1. Start the Camunda engine (from the extracted `camunda-bpm-run` distribution),
   with `loan-notice-automation.bpmn` copied into its `configuration/resources/` folder.
2. Install dependencies: `pip install flask requests camunda-external-task-client-python3 pydantic`
3. Run the worker: `python worker/worker.py`
4. Run the API: `python worker/app.py`
5. Trigger a case:
   ```bash
   curl -X POST http://localhost:5000/loans/LOAN-1001/start \
     -H "Content-Type: application/json" \
     -d '{"dpd": 45, "dpdThreshold": 30}'
   ```
6. Check status:
   ```bash
   curl http://localhost:5000/loans/instances/<instance-id>/status
   ```

The notification step (`send_notice`) currently logs simulated SMS/Email/WhatsApp
dispatches rather than calling real providers — the focus of this project is the
workflow orchestration layer, not rebuilding a notification service.

## Stack

Python, Flask, Camunda BPM 7 (BPMN 2.0, External Task pattern), REST.
