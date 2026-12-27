"""Minimax-regret equal-slot assignment. Rows are cases, columns are stress views."""

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def allocate(scores, k):
    n = len(scores)
    if not 1 <= k <= n:
        raise ValueError("Slots must be between 1 and the number of cases.")
    gains = 510 * np.asarray(scores) - 10
    ranks = np.argsort(-gains, axis=0, kind="stable")
    ideal = np.take_along_axis(gains, ranks[:k], axis=0).sum(axis=0)
    nominal = ranks[:k, 0]

    def regret(idx):
        return np.maximum(0, ideal - gains[idx].sum(axis=0))

    base = regret(nominal)
    chosen = nominal
    status = "optimal"
    if base.max() > 1e-7:
        # Only candidates not dominated by k other cases can enter a strict improvement.
        # Solve the full matrix to preserve equivalent choices and deterministic row IDs.
        result = milp(
            c=np.r_[np.zeros(n), 1.0],
            integrality=np.r_[np.ones(n), 0],
            bounds=Bounds(0, np.r_[np.ones(n), np.inf]),
            constraints=[
                LinearConstraint(np.r_[np.ones(n), 0], k, k),
                LinearConstraint(np.c_[gains.T, np.ones(len(ideal))], ideal, np.inf),
            ],
            options={"time_limit": 1.5, "mip_rel_gap": 1e-8},
        )
        status = "fallback"
        if result.x is not None:
            idx = np.flatnonzero(result.x[:-1] > 0.5)
            if len(idx) == k and regret(idx).max() <= base.max() + 1e-7:
                chosen = idx
                status = "optimal" if result.success else "feasible"
    return nominal, chosen, base, regret(chosen), status


def plan(snap, k, policy):
    scores = np.asarray(snap["scores"])
    nominal, robust, base, stress, status = allocate(scores, k)
    selected = set(robust if policy == "robust" else nominal)
    vanilla = set(nominal)
    rows = []
    for i, vector in enumerate(scores):
        rows.append(
            dict(
                case=f"APS-{i + 1:04d}",
                scores=vector.tolist(),
                missing=snap["counts"][i],
                selected=i in selected,
                nominal=i in vanilla,
                robust=i in robust,
                label=snap["labels"][i] if snap["labels"] is not None else None,
            )
        )
    rows.sort(key=lambda r: (not r["selected"], -r["scores"][0]))

    def cost(idx):
        if snap["labels"] is None:
            return None
        y = np.array(snap["labels"])
        tp = int(y[idx].sum())
        return int(10 * (k - tp) + 500 * (y.sum() - tp))

    return dict(
        rows=rows,
        slots=k,
        policy=policy,
        baseline=base.tolist(),
        stress=stress.tolist(),
        status=status,
        swaps=len(set(robust) - vanilla),
        monitoring=snap["monitoring"],
        observed_cost=cost(nominal),
        robust_cost=cost(robust),
    )
