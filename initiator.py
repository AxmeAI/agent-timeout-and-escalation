"""Initiator - sends a stuck task intent and observes escalation.

Usage:
    export AXME_API_KEY="your-key"
    python initiator.py
"""

from __future__ import annotations
import json, os, sys
from axme import AxmeClient, AxmeClientConfig

STUCK_TASK = {
    "task_id": "OPS-2026-0712",
    "operation": "sync_inventory",
    "target_api": "https://api.vendor.com/v2/inventory",
    "error": "connection_timeout",
    "retry_count": 3,
    "first_failure_at": "2026-03-26T07:15:00Z",
}


def main() -> None:
    api_key = os.environ.get("AXME_API_KEY")
    if not api_key:
        print("Error: AXME_API_KEY required", file=sys.stderr)
        sys.exit(1)
    client = AxmeClient(AxmeClientConfig(api_key=api_key))
    print("Sending stuck task intent...")
    intent_id = client.send_intent({
        "intent_type": "intent.ops.stuck_task.v1",
        "to_agent": "agent://myorg/production/timeout-agent",
        "payload": STUCK_TASK,
    })
    print(f"Intent created: {intent_id}")
    print("Observing lifecycle (watch for timeout + escalation)...\n")
    for event in client.observe(intent_id):
        event_type = event.get("event_type", "unknown")
        data = event.get("data", {})
        print(f"  [{event_type}] {json.dumps(data, indent=2)[:200]}")
        if event_type in ("intent.completed", "intent.failed", "intent.cancelled"):
            break
        if data.get("status") == "pending_human_approval":
            print("\n  >>> Escalated to on-call engineer.")
            print(f"  >>> To resolve: axme tasks approve {intent_id}")
            print()
    final = client.get_intent(intent_id)
    print(f"\nFinal status: {final.get('status')}")


if __name__ == "__main__":
    main()
