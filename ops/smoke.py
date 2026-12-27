"""Authenticated Docker smoke check including persistent state after restart."""

import http.cookiejar
import json
import os
import subprocess
import urllib.request

base = os.getenv("TEST_URL", "http://127.0.0.1:3100") + "/api/"
agent = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
)


def call(path, body=None):
    req = urllib.request.Request(
        base + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json", "X-Baymark": "1"},
    )
    with agent.open(req, timeout=20) as response:
        return json.load(response)


assert call("health/ready")["status"] == "ready"
call("login", {"role": "admin", "password": os.environ["ADMIN_PASSWORD"]})
old = call("models")["active"]
try:
    call("models/aps-0.9/activate", {})
    b = call("example", {})
    assert b["model"] == "aps-0.9"
    path = f"batches/{b['id']}/plan?policy=robust&slots=8"
    before = call(path)
    assert sum(row["selected"] for row in before["rows"]) == 8
    subprocess.run(["docker", "compose", "restart"], check=True)
    subprocess.run(
        [
            "docker",
            "compose",
            "up",
            "-d",
            "--no-build",
            "--wait",
            "--wait-timeout",
            "120",
        ],
        check=True,
    )
    assert call("models")["active"] == "aps-0.9"
    assert call(path) == before
finally:
    call(f"models/{old}/activate", {})
call("logout", {})
print("Restart, authentication, PostgreSQL snapshot and model rollback passed.")
