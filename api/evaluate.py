"""Reproduce the matched-capacity analysis and illustrative paired resampling."""

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from baymark.allocation import allocate
from baymark.model import DEFAULT, load, predict, sha, views
from baymark.train import DIGEST, SEED, read_split


def study(path):
    if sha(path.read_bytes()) != DIGEST:
        raise ValueError("Check dataset sha256")
    with ZipFile(path) as file:
        _, x, y = read_split(file, "training")
        _, test, truth = read_split(file, "test")
    xf, _, yf, _ = train_test_split(x, y, test_size=0.2, stratify=y, random_state=SEED)
    challenger = make_pipeline(
        SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000)
    )
    challenger.fit(np.log1p(xf), yf)
    prob = challenger.predict_proba(np.log1p(test))[:, 1]
    forest, m = load(DEFAULT)
    scores = np.column_stack([predict(forest, m["cal"], v) for v in views(test)])
    rng = np.random.default_rng(SEED)
    results = {}
    for k in (3, 6, 12):
        counts = []
        for j in range(0, len(test), 200):
            a, b, _, _, status = allocate(scores[j : j + 200], k)
            if status != "optimal":
                raise RuntimeError("Repeat on a less busy CPU")
            cases = truth[j : j + 200]
            choices = [np.arange(k), np.argsort(-prob[j : j + 200], kind="stable")[:k], a, b]
            counts.append([int(cases[indices].sum()) for indices in choices])
        values = np.asarray(counts)
        total = values.sum(axis=0)
        diff = values[:, 3] - values[:, 2]
        boot = rng.choice(diff, (10000, len(diff))).sum(axis=1)
        results[k] = {
            "hits": dict(
                zip(["file_order", "linear", "risk", "robust"], total.tolist(), strict=True)
            ),
            "robust_minus_risk_95pct_batch_bootstrap": np.percentile(boot, [2.5, 97.5]).tolist(),
            "positives": int(truth.sum()),
            "reviews": k * len(diff),
        }
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=Path("data/aps.zip"))
    print(json.dumps(study(parser.parse_args().archive), indent=2))
