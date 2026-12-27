"""Fixed feature contract and non-executable, versioned LightGBM bundles."""

import csv
import hashlib
import io
import json
import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.special import expit
from sklearn.metrics import average_precision_score, roc_auc_score

from .forest import Forest

ROOT = Path(os.getenv("MODEL_DIR", "models"))
FIELDS = Path(__file__).with_name("schema.csv").read_text().strip().split(",")
# Split by prefix, never split bins of a single histogram between scenarios.
GROUPS = [
    np.array([lo <= f[:2] < hi for f in FIELDS])
    for lo, hi in [("aa", "ba"), ("ba", "ca"), ("ca", "da"), ("da", "zz")]
]
SCENARIOS = ["Observed", "A offline", "B offline", "C offline", "D–E offline"]
CONTRACT = "aps-v1"
DEFAULT = "aps-1.0"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parse_csv(data: bytes, limit=500):
    try:
        reader = csv.reader(io.StringIO(data.decode("utf-8-sig")), strict=True)
        head = next(reader, [])
        labelled = head == ["class", *FIELDS]
        if not labelled and head != FIELDS:
            raise ValueError(
                "Use the exact 170 APS fields in sample order, optionally preceded by class."
            )
        rows, labels = [], []
        for n, row in enumerate(reader, 1):
            if n > limit:
                raise ValueError(f"Limit is {limit} cases per batch.")
            if len(row) != len(head):
                raise ValueError(f"Wrong column count on case {n}.")
            if labelled:
                label = row.pop(0)
                if label not in ("neg", "pos"):
                    raise ValueError(f"Invalid class on case {n}.")
                labels.append(int(label == "pos"))
            try:
                vals = [np.nan if v == "na" else float(v) for v in row]
            except (ValueError, OverflowError):
                raise ValueError(f"Use numeric readings or na on case {n}.") from None
            if any(not (0 <= v <= 1e15) and raw != "na" for raw, v in zip(row, vals, strict=True)):
                raise ValueError(f"Nonfinite or out-of-range reading on case {n}.")
            if row.count("na") == len(row):
                raise ValueError(f"No data for case {n}.")
            rows.append(vals)
        if not rows:
            raise ValueError("Include at least one case.")
        return np.array(rows, dtype=float), np.array(labels, dtype=int) if labelled else None
    except (UnicodeError, csv.Error) as e:
        raise ValueError("Expected a valid UTF-8 CSV.") from e


def views(x):
    yield x
    for g in GROUPS:
        v = x.copy()
        v[:, g] = np.nan
        yield v


def predict(booster, cal, x):
    return expit(cal[0] * booster.margin(x) + cal[1])


def metrics(y, p):
    hit = p >= 10 / 510
    pos = y == 1
    tp = int((hit & pos).sum())
    fp = int((hit & ~pos).sum())
    fn = int((~hit & pos).sum())
    both = np.unique(y).size == 2
    return dict(
        ap=float(average_precision_score(y, p)) if both else None,
        auc=float(roc_auc_score(y, p)) if both else None,
        brier=float(np.mean((p - y) ** 2)),
        prevalence=float(y.mean()),
        fp=fp,
        fn=fn,
        precision=tp / (tp + fp) if tp + fp else None,
        recall=tp / (tp + fn) if tp + fn else None,
        cost=10 * fp + 500 * fn,
    )


def manifest(version):
    if not re.fullmatch(r"aps-[0-9]+\.[0-9]+", version):
        raise ValueError("Unknown version")
    m = json.loads((ROOT / version / "manifest.json").read_text())
    if (
        m["version"] != version
        or m["fields"] != FIELDS
        or m["contract"] != CONTRACT
        or not m["eligible"]
    ):
        raise ValueError("Incompatible bundle")
    return m


@lru_cache(maxsize=4)
def load(version):
    m = manifest(version)
    raw = (ROOT / version / "forest.json").read_bytes()
    if sha(raw) != m["sha256"]:
        raise ValueError("Booster checksum mismatch")
    booster = Forest(raw, FIELDS)
    check = predict(booster, m["cal"], np.zeros((1, len(FIELDS))))
    if not np.isfinite(check).all() or abs(float(check[0]) - m["canary"]) > 1e-6:
        raise ValueError("Invalid canary")
    return booster, m


def snapshot(version, x, y):
    booster, m = load(version)
    scores = predict(booster, m["cal"], np.concatenate(list(views(x)))).reshape(5, len(x)).T
    if not np.isfinite(scores).all():
        raise RuntimeError("Invalid score")
    missing = np.isnan(x)
    change = np.abs(missing.mean(axis=0) - m["missing"])
    watch = float(change.max())
    outcomes = metrics(y, scores[:, 0]) if y is not None else None
    return dict(
        scores=scores.tolist(),
        labels=y.tolist() if y is not None else None,
        counts=missing.sum(axis=1).tolist(),
        booster=m["sha256"],
        contract=CONTRACT,
        monitoring=dict(
            missing=float(missing.mean()),
            max_shift=watch,
            field=FIELDS[int(change.argmax())],
            watch=bool(len(x) >= 100 and watch > 0.15),
            observations=len(x),
            outcomes=outcomes,
            mean_score=float(scores[:, 0].mean()),
            loss_watch=bool(
                len(x) >= 100 and outcomes and outcomes["brier"] > m["validation"]["brier"] + 0.02
            ),
        ),
    )
