import os
import tempfile
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

work = tempfile.TemporaryDirectory()
os.environ.update(
    DATABASE_URL="sqlite:///" + work.name + "/test.db",
    ADMIN_PASSWORD="local-admin-for-tests-only",
    OPERATOR_PASSWORD="local-operator-for-tests-only",
    SECURE_COOKIE="1",
    BAYMARK_PREVIEW="0",
)
from baymark import access, allocation, model  # noqa: E402
from baymark.main import app  # noqa: E402

head = {"x-baymark": "1"}
sample = Path("models/demo.csv").read_bytes()


@pytest.fixture
def client():
    access.limiter.buckets.clear()
    with TestClient(app, base_url="https://testserver") as c:
        yield c


def sign(c, name="operator"):
    r = c.post(
        "/api/login",
        headers=head,
        json={"role": name, "password": os.environ[name.upper() + "_PASSWORD"]},
    )
    assert r.status_code == 200
    assert all(
        f in r.headers["set-cookie"].lower() for f in ["secure", "httponly", "samesite=strict"]
    )
    return r


def test_auth(client):
    assert client.get("/api/health/ready").json()["status"] == "ready"
    assert client.get("/api/models").status_code == 401
    assert client.post("/api/preview", headers=head).status_code == 404
    assert client.post("/api/login", json={}).status_code == 403
    assert (
        client.post(
            "/api/login", headers=head, json={"role": "admin", "password": "wrong"}
        ).status_code
        == 401
    )
    sign(client)
    assert client.post("/api/models/aps-0.9/activate", headers=head).status_code == 403
    assert client.post("/api/retention", headers=head).status_code == 403
    assert client.get("/api/metrics").status_code == 403
    assert client.post("/api/logout", headers=head).status_code == 200
    assert client.get("/api/batches").status_code == 401


def test_rate_limit(client):
    for _ in range(10):
        assert client.post("/api/preview", headers=head).status_code == 404
    assert client.post("/api/preview", headers=head).status_code == 429


def test_full_inference(client):
    sign(client)
    resp = client.post("/api/batches", headers={**head, "content-type": "text/csv"}, content=sample)
    assert resp.status_code == 201
    b = resp.json()
    assert b["digest"] == model.sha(sample)
    path = f"/api/batches/{b['id']}/plan"
    assert client.get(path + "?slots=201").status_code == 422
    plan = client.get(path + "?policy=robust&slots=8").json()
    assert sum(r["selected"] for r in plan["rows"]) == 8
    assert len(plan["rows"]) == 200
    assert max(plan["stress"]) <= max(plan["baseline"]) + 1e-6
    assert client.get("/api/models").json()["active"] == b["model"]
    assert client.get("/api/audit").json()[0]["action"] == "Batch scored"


def test_promotion_and_persistence():
    access.limiter.buckets.clear()
    with TestClient(app, base_url="https://testserver") as c:
        sign(c, "admin")
        assert c.post("/api/models/aps-404.0/activate", headers=head).status_code == 422
        assert c.post("/api/models/aps-0.9/activate", headers=head).status_code == 200
        batch = c.post("/api/example", headers=head).json()
        assert batch["model"] == "aps-0.9"
    with TestClient(app, base_url="https://testserver") as c:
        sign(c, "admin")
        assert c.get("/api/models").json()["active"] == "aps-0.9"
        assert c.post("/api/models/aps-1.0/activate", headers=head).status_code == 200
        p = c.get(f"/api/batches/{batch['id']}/plan").json()
        assert p["batch"]["model"] == "aps-0.9"
        assert c.post("/api/retention?days=1", headers=head).json()["removed"] == 0


@pytest.mark.parametrize("bad", [b"NaN", b"inf", b"-1", b"=SUM(1)", b"na", b"", b"1e500"])
def test_schema(bad):
    with pytest.raises(ValueError):
        model.parse_csv((",".join(model.FIELDS) + "\n").encode() + b",".join([bad] * 170))


def test_invalid_upload(client):
    sign(client)
    assert client.post("/api/batches", headers=head, content=b"bad").status_code == 415
    h = {**head, "content-type": "text/csv"}
    assert client.post("/api/batches", headers=h, content=b"bad").status_code == 422
    assert client.post("/api/batches", headers=h, content=b" " * 2100000).status_code == 413
    with pytest.raises(ValueError):
        model.parse_csv(sample, 10)


def test_labels_never_enter_prediction():
    x, y = model.parse_csv(sample)
    a = model.snapshot(model.DEFAULT, x, y)
    b = model.snapshot(model.DEFAULT, x, None)
    assert a["scores"] == b["scores"]
    assert b["monitoring"]["outcomes"] is None
    assert len(model.FIELDS) == 170 and (np.sum(model.GROUPS, axis=0) == 1).all()
    assert np.isfinite(a["scores"]).all()
    assert np.ptp(np.array(a["scores"])[:, 0]) > 0.2
    m = model.manifest(model.DEFAULT)
    assert m["test"]["ap"] > m["baselines"]["linear"]["ap"]
    assert m["test"]["cost"] < m["baselines"]["linear"]["cost"]


def test_exact_solver():
    scores = np.random.default_rng(42).random((8, 5))
    g = scores * 510 - 10
    for k in (1, 3, 7, 8):
        _, sel, _, regret, status = allocation.allocate(scores, k)
        choices = np.asarray([g[list(c)].sum(axis=0) for c in combinations(range(8), k)])
        expected = (choices.max(axis=0) - choices).max(axis=1).min()
        assert status == "optimal" and len(sel) == k
        assert max(regret) == pytest.approx(expected, abs=1e-6)


def test_corrupt_bundle(tmp_path, monkeypatch):
    folder = tmp_path / model.DEFAULT
    folder.mkdir()
    (folder / "manifest.json").write_bytes(
        (model.ROOT / model.DEFAULT / "manifest.json").read_bytes()
    )
    (folder / "forest.json").write_text("bad")
    monkeypatch.setattr(model, "ROOT", tmp_path)
    model.load.cache_clear()
    with pytest.raises(ValueError, match="checksum"):
        model.load(model.DEFAULT)
