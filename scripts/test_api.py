import json
import sys
import urllib.request

BASE_URL = "http://127.0.0.1:8000"


def request(method: str, path: str, data: dict | None = None):
    url = f"{BASE_URL}{path}"
    body = json.dumps(data).encode("utf-8") if data is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def main() -> None:
    status, health = request("GET", "/api/health")
    assert status == 200 and health["status"] == "ok"
    print("PASS: GET /api/health")

    status, created = request(
        "POST",
        "/api/tasks",
        {
            "title": "Smoke test task",
            "description": "Created by scripts/test_api.py",
            "priority": "high",
        },
    )
    assert status == 201 and created["title"] == "Smoke test task"
    task_id = created["id"]
    print(f"PASS: POST /api/tasks (id={task_id})")

    status, filtered = request("GET", "/api/tasks?priority=high&q=Smoke")
    assert status == 200 and any(t["id"] == task_id for t in filtered)
    print("PASS: GET /api/tasks?priority=high&q=Smoke")

    status, updated = request("PUT", f"/api/tasks/{task_id}", {"completed": True})
    assert status == 200 and updated["completed"] is True
    print(f"PASS: PUT /api/tasks/{task_id}")

    status, stats = request("GET", "/api/stats")
    assert status == 200 and stats["total"] >= 1 and stats["completed"] >= 1
    print(f"PASS: GET /api/stats -> {stats}")

    status, deleted = request("DELETE", f"/api/tasks/{task_id}")
    assert status == 200 and deleted["deleted"] is True
    print(f"PASS: DELETE /api/tasks/{task_id}")

    print("\nAll API verification checks passed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
