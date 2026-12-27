"""Small data-only interpreter for the numeric binary trees produced by the trainer."""

import json

import numpy as np


def export(booster):
    def pack(node):
        if "leaf_value" in node:
            return float(node["leaf_value"])
        if node["decision_type"] != "<=" or node["missing_type"] not in ("NaN", "None"):
            raise ValueError("Unsupported split")
        threshold = float(node["threshold"])
        # With no missing values during fitting, a future NaN is compared as zero.
        missing = node["default_left"] if node["missing_type"] == "NaN" else threshold >= 0
        return [
            node["split_feature"],
            threshold,
            missing,
            pack(node["left_child"]),
            pack(node["right_child"]),
        ]

    data = booster.dump_model()
    return json.dumps(
        {
            "fields": data["feature_names"],
            "trees": [pack(t["tree_structure"]) for t in data["tree_info"]],
        },
        allow_nan=False,
        separators=(",", ":"),
    ).encode()


class Forest:
    def __init__(self, body, fields):
        data = json.loads(body)
        self.trees = data["trees"]
        if data["fields"] != fields or not 1 <= len(self.trees) <= 500:
            raise ValueError("Invalid forest contract")

        def check(node, depth=0):
            if type(node) is float and np.isfinite(node):
                return
            if type(node) is not list or len(node) != 5 or depth >= 32:
                raise ValueError("Invalid node")
            i, t, d, lhs, rhs = node
            if (
                type(i) is not int
                or not 0 <= i < len(fields)
                or type(t) is not float
                or not np.isfinite(t)
                or type(d) is not bool
            ):
                raise ValueError("Invalid split")
            check(lhs, depth + 1)
            check(rhs, depth + 1)

        for tree in self.trees:
            check(tree)

    def margin(self, x):
        total = np.zeros(len(x))

        def add(node, rows):
            if not len(rows):
                return
            if type(node) is float:
                total[rows] += node
                return
            i, t, missing, lhs, rhs = node
            v = x[rows, i]
            left = np.where(np.isnan(v), missing, v <= t)
            add(lhs, rows[left])
            add(rhs, rows[~left])

        indices = np.arange(len(x))
        for tree in self.trees:
            add(tree, indices)
        return total
