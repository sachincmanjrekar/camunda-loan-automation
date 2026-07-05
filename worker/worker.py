"""
Camunda external task worker.
Subscribes to the "check-dpd" and "send-notice" topics defined in
loan-notice-automation.bpmn and executes the business logic that Camunda's
engine hands off to this Python service.
"""
from camunda.external_task.external_task import ExternalTask, TaskResult
from camunda.external_task.external_task_worker import ExternalTaskWorker

CAMUNDA_BASE_URL = "http://localhost:8080/engine-rest"

default_config = {
    "maxTasks": 1,
    "lockDuration": 10000,
    "asyncResponseTimeout": 5000,
    "retries": 3,
    "retryTimeout": 5000,
}


def check_dpd(task: ExternalTask) -> TaskResult:
    loan_id = task.get_variable("loanId")
    dpd = task.get_variable("dpd")
    print(f"[check-dpd] loan {loan_id}: DPD = {dpd}")
    return task.complete()


def send_notice(task: ExternalTask) -> TaskResult:
    loan_id = task.get_variable("loanId")
    dpd = task.get_variable("dpd")
    channels = ["SMS", "Email", "WhatsApp"]
    for channel in channels:
        print(f"[send-notice] loan {loan_id} (DPD={dpd}): notice sent via {channel}")
    return task.complete()


TOPIC_HANDLERS = {
    "check-dpd": check_dpd,
    "send-notice": send_notice,
}


def dispatch(task: ExternalTask) -> TaskResult:
    handler = TOPIC_HANDLERS[task.get_topic_name()]
    return handler(task)


def main():
    print("Starting external task worker... listening on check-dpd, send-notice")
    ExternalTaskWorker(
        worker_id="loan-notice-worker-1",
        base_url=CAMUNDA_BASE_URL,
        config=default_config,
    ).subscribe(list(TOPIC_HANDLERS.keys()), dispatch)


if __name__ == "__main__":
    main()
