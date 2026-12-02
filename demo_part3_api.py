import json
import os
from fastapi.testclient import TestClient
from app.main import app, LOG_PATH


def run_part3_api_demo() -> None:
    if os.path.exists(LOG_PATH):
        os.remove(LOG_PATH)

    client = TestClient(app)

    print("=== TASK 11: FastAPI Endpoints (/ask and /add-document) ===")
    r1 = client.post(
        "/ask",
        json={
            "query": "Call me at +91-9123456789 regarding referral bonus policy.",
            "session_id": "api-test-1",
        },
    )
    print("POST /ask (Policy + Phone PII):", r1.status_code)
    print(json.dumps(r1.json(), indent=2))

    r2 = client.post(
        "/ask",
        json={
            "query": "Check status of NKR-1003",
            "session_id": "api-test-1",
        },
    )
    print("\nPOST /ask (Status Lookup):", r2.status_code)
    print(json.dumps(r2.json(), indent=2))

    r3 = client.post(
        "/add-document",
        json={
            "doc_id": "13_relocation_allowance_policy.md",
            "text": (
                "Relocating employees moving more than 300 kilometers for an approved role receive a one-time relocation allowance of INR 40,000. "
                "Claims must be submitted with valid travel and moving receipts within 30 days of joining."
            ),
        },
    )
    print("\nPOST /add-document:", r3.status_code)
    print(json.dumps(r3.json(), indent=2))

    r4 = client.post(
        "/ask",
        json={
            "query": "What is the relocation allowance for moving more than 300 kilometers?",
            "session_id": "api-test-2",
        },
    )
    print("\nPOST /ask (Querying Newly Added Doc):", r4.status_code)
    print(json.dumps(r4.json(), indent=2))

    print("\n=== TASK 12: Structured JSON-Lines Logs (logs/requests.jsonl) ===")
    with open(LOG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            assert "9123456789" not in line, "RAW PII LEAKED TO LOGS!"
            print(line.strip())


if __name__ == "__main__":
    run_part3_api_demo()