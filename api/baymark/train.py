"""Train, calibrate, evaluate and emit two independently selectable offline versions."""

import argparse
import csv
import io
import json
import sys
import time
import urllib.request
import zipfile
from importlib.metadata import version
from pathlib import Path

import lightgbm as lgb
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .allocation import allocate
from .forest import Forest, export
from .model import CONTRACT, FIELDS, ROOT, metrics, predict, sha, views

URL = "https://archive.ics.uci.edu/static/public/421/aps+failure+at+scania+trucks.zip"
DIGEST = "5504d0402f54faaf97ac0ca085a621645763f5cfea2eb29c592b057d43d4db89"
SEED = 417


def read_split(z, name):
    raw = z.read(f"aps_failure_{name}_set.csv")
    raw = raw[raw.index(b"class,aa_000") :]
    arr = list(csv.reader(io.StringIO(raw.decode())))
    if arr.pop(0) != ["class", *FIELDS]:
        raise ValueError("Unexpected columns")
    labels = np.array([r.pop(0) == "pos" for r in arr], dtype=int)
    x = np.array([[float(v) if v != "na" else np.nan for v in row] for row in arr])
    return raw, x, labels


def replay(scores, y):
    results = []
    for j in range(0, len(y), 200):
        batch = scores[j : j + 200]
        start = time.perf_counter()
        a, b, ra, rb, status = allocate(batch, 6)
        results.append(
            [
                float(max(ra)),
                float(max(rb)),
                len(set(a) - set(b)),
                int(y[j + a].sum()),
                int(y[j + b].sum()),
                int(status == "optimal"),
                1000 * (time.perf_counter() - start),
            ]
        )
    r = np.asarray(results)
    return dict(
        batches=len(r),
        cases=200,
        slots=6,
        nominal_regret=float(r[:, 0].mean()),
        robust_regret=float(r[:, 1].mean()),
        swaps=int(r[:, 2].sum()),
        optimal=int(r[:, 5].sum()),
        nominal_hits=int(r[:, 3].sum()),
        robust_hits=int(r[:, 4].sum()),
        wins=int((r[:, 4] > r[:, 3]).sum()),
        losses=int((r[:, 4] < r[:, 3]).sum()),
        ties=int((r[:, 4] == r[:, 3]).sum()),
        p95_solve_ms=float(np.percentile(r[:, 6], 95)),
    )


def train(path, out):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL, timeout=120) as res:
            path.write_bytes(res.read())
    if sha(path.read_bytes()) != DIGEST:
        raise ValueError("Wrong UCI archive sha256")
    with zipfile.ZipFile(path) as z:
        _, x, y = read_split(z, "training")
        raw, test, yt = read_split(z, "test")
    if (len(y), sum(y), len(yt)) != (60000, 1000, 16000):
        raise ValueError("Unexpected training or test data")
    out.mkdir(parents=True, exist_ok=True)
    (out / "demo.csv").write_bytes(b"\n".join(raw.splitlines()[:201]) + b"\n")
    xf, xc, yf, yc = train_test_split(x, y, test_size=0.2, stratify=y, random_state=SEED)
    lin = make_pipeline(
        SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000)
    )
    lin.fit(np.log1p(xf), yf)
    baseline = {
        "prior": metrics(yt, np.full(len(yt), yf.mean())),
        "linear": metrics(yt, lin.predict_proba(np.log1p(test))[:, 1]),
    }
    print(baseline, flush=True)
    for name, rounds in [("aps-0.9", 65), ("aps-1.0", 145)]:
        dest = out / name
        dest.mkdir()
        params = dict(
            objective="binary",
            num_leaves=24,
            min_data_in_leaf=35,
            learning_rate=0.065,
            seed=SEED,
            num_threads=1,
            force_col_wise=True,
            deterministic=True,
            verbosity=-1,
        )
        booster = lgb.train(
            params, lgb.Dataset(xf, label=yf, feature_name=FIELDS), num_boost_round=rounds
        )
        margins = booster.predict(xc, raw_score=True, num_threads=1)
        clf = LogisticRegression().fit(margins[:, None], yc)
        cal = [float(clf.coef_[0, 0]), float(clf.intercept_[0])]
        text = export(booster)
        forest = Forest(text, FIELDS)
        validation = metrics(yc, predict(forest, cal, xc))
        eligible = validation["ap"] > float(yc.mean()) and validation["brier"] < float(yc.var())
        start = time.perf_counter()
        scores = np.column_stack([predict(forest, cal, v) for v in views(test)])
        elapsed = time.perf_counter() - start
        result = metrics(yt, scores[:, 0])
        stress = replay(scores, yt)
        native = np.column_stack(
            [booster.predict(v, raw_score=True, num_threads=1) for v in views(test)]
        )
        from scipy.special import expit

        err = float(np.abs(scores - expit(cal[0] * native + cal[1])).max())
        if err > 1e-10:
            raise ValueError(f"Native replay mismatch {err}")
        stress["max_export_error"] = err
        (dest / "forest.json").write_bytes(text)
        record = dict(
            version=name,
            contract=CONTRACT,
            sha256=sha(text),
            fields=FIELDS,
            cal=cal,
            missing=np.isnan(xf).mean(axis=0).tolist(),
            canary=float(predict(forest, cal, np.zeros((1, 170)))[0]),
            dataset=DIGEST,
            params=params,
            rounds=rounds,
            validation=validation,
            eligible=bool(eligible),
            test=result,
            baselines=baseline,
            stress=stress,
            seconds_all_views=elapsed,
            software={k: version(k) for k in ("lightgbm", "scikit-learn", "scipy", "numpy")},
            python=sys.version.split()[0],
        )
        (dest / "manifest.json").write_text(json.dumps(record, indent=2, allow_nan=False))
        print(name, result, stress, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=Path("data/aps.zip"))
    parser.add_argument("--out", type=Path, default=ROOT)
    args = parser.parse_args()
    train(args.archive, args.out)
