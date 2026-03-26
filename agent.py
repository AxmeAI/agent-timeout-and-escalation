"""Task agent - processes stuck task and escalates to human if needed.

Demonstrates timeout and escalation: agent detects an unresponsive API,
reports the issue, and AXME escalates to on-call engineer with reminders.

Usage:
    export AXME_API_KEY="<agent-key>"
    python agent.py
"""

import os, sys, time
sys.stdout.reconfigure(line_buffering=True)
from axme import AxmeClient, AxmeClientConfig

AGENT_ADDRESS = "timeout-agent-demo"


def handle_intent(client, intent_id):
    intent_data = client.get_intent(intent_id)
    intent = intent_data.get("intent", intent_data)
    payload = intent.get("payload", {})
    if "parent_payload" in payload:
        payload = payload["parent_payload"]

    task_id = payload.get("task_id", "unknown")
    operation = payload.get("operation", "unknown")
    target_api = payload.get("target_api", "unknown")
    error = payload.get("error", "unknown")
    retry_count = payload.get("retry_count", 0)

    print(f"  Task {task_id}: {operation}")
    print(f"  Target: {target_api}")
    print(f"  Error: {error} (after {retry_count} retries)")

    print(f"  Attempting connection...")
    time.sleep(1)
    print(f"  Still timing out... checking alternatives...")
    time.sleep(1)
    print(f"  No alternative available. Escalating to on-call.")
    time.sleep(1)

    result = {
        "action": "complete",
        "task_id": task_id,
        "status": "escalated",
        "diagnosis": {
            "error": error,
            "retries_attempted": retry_count + 1,
            "api_status": "unresponsive",
            "last_successful_sync": "2026-03-25T23:00:00Z",
            "affected_records": 3400,
        },
        "recommended_action": "contact_vendor_support",
        "diagnosed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    client.resume_intent(intent_id, result)
    print(f"  Diagnosis complete. Escalated to on-call engineer.")
    print(f"  Reminder in 3 min, timeout in 30 min.")


def main():
    api_key = os.environ.get("AXME_API_KEY", "")
    if not api_key:
        print("Error: AXME_API_KEY not set.")
        sys.exit(1)
    client = AxmeClient(AxmeClientConfig(api_key=api_key))
    print(f"Agent listening on {AGENT_ADDRESS}...")
    print("Waiting for intents (Ctrl+C to stop)\n")
    for delivery in client.listen(AGENT_ADDRESS):
        intent_id = delivery.get("intent_id", "")
        status = delivery.get("status", "")
        if intent_id and status in ("DELIVERED", "CREATED", "IN_PROGRESS"):
            print(f"[{status}] Intent received: {intent_id}")
            try:
                handle_intent(client, intent_id)
            except Exception as e:
                print(f"  Error: {e}")


if __name__ == "__main__":
    main()
