"""
Flask API to start and inspect Camunda loan-notice-automation process instances.
Mirrors the loan repayment / DPD notice automation built at Provakil, but wired
to a real Camunda BPM engine instead of custom in-house logic.
"""
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

CAMUNDA_REST_URL = "http://localhost:8080/engine-rest"
PROCESS_KEY = "loan-notice-automation"


@app.route("/loans/<loan_id>/start", methods=["POST"])
def start_loan_process(loan_id):
    payload = request.get_json(force=True)
    dpd = payload.get("dpd")
    dpd_threshold = payload.get("dpdThreshold", 30)

    if dpd is None:
        return jsonify({"error": "dpd is required"}), 400

    variables = {
        "loanId": {"value": loan_id, "type": "String"},
        "dpd": {"value": dpd, "type": "Integer"},
        "dpdThreshold": {"value": dpd_threshold, "type": "Integer"},
    }

    resp = requests.post(
        f"{CAMUNDA_REST_URL}/process-definition/key/{PROCESS_KEY}/start",
        json={"variables": variables},
    )
    resp.raise_for_status()
    return jsonify(resp.json()), 201


@app.route("/loans/instances/<instance_id>/status", methods=["GET"])
def get_instance_status(instance_id):
    running = requests.get(f"{CAMUNDA_REST_URL}/process-instance/{instance_id}")
    if running.status_code == 200:
        return jsonify({"status": "RUNNING", "details": running.json()})

    history = requests.get(
        f"{CAMUNDA_REST_URL}/history/process-instance/{instance_id}"
    )
    history.raise_for_status()
    return jsonify({"status": "COMPLETED", "details": history.json()})


if __name__ == "__main__":
    app.run(port=5000, debug=True)
