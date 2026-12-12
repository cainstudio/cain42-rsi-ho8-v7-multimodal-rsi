"""V7 hard validation family: deep 2-3 stage compositions with real headroom.

Each task composes primitives the V5 engine already has (mod-97 prefix, drawdown,
second curvature, clipped scan, window aggregates, running span).  The point is
not new expressivity but *composition depth*, so candidate architectures do not
all saturate at the same ceiling.
"""
from __future__ import annotations

import random

DOMAIN = "deep_composition"


def _mod97(xs):
    out, h = [], 0
    for v in xs:
        h = (h * 3 + v) % 97
        out.append(h)
    return out


def _drawdown(vals):
    if not vals:
        return 0
    pk, dd = vals[0], 0
    for x in vals:
        if x > pk:
            pk = x
        if pk - x > dd:
            dd = pk - x
    return dd


def _drawdown_series(vals):
    if not vals:
        return []
    pk, out = vals[0], []
    for x in vals:
        if x > pk:
            pk = x
        out.append(pk - x)
    return out


def _curv(xs):
    return [abs(xs[i + 2] - 2 * xs[i + 1] + xs[i]) for i in range(max(0, len(xs) - 2))]


def _clipped(xs, p=3):
    s, out = 0, []
    for x in xs:
        s = max(0, s + x - p)
        out.append(s)
    return out


def _span(vals):
    return (max(vals) - min(vals)) if vals else 0


def _win3_sum_max(vals):
    if len(vals) < 3:
        return sum(vals)
    return max(sum(vals[i:i + 3]) for i in range(len(vals) - 2))


TASKS = [
    {"id": "dp_mod97_drawdown", "tier": 4, "fn": lambda xs: _drawdown(_mod97(xs))},
    {"id": "dp_curv_drawdown", "tier": 4, "fn": lambda xs: _drawdown(_curv(xs))},
    {"id": "dp_clip_span", "tier": 4, "fn": lambda xs: _span(_clipped(xs))},
    {"id": "dp_horner_win3", "tier": 4, "fn": lambda xs: _win3_sum_max(_mod97(xs))},
    {"id": "dp_drawdown_win3", "tier": 4, "fn": lambda xs: _win3_sum_max(_drawdown_series(xs))},
    {"id": "dp_prefix_span_max", "tier": 4, "fn": lambda xs: _span(_mod97(xs))},
    {"id": "dp_mod97_curv_max", "tier": 4, "fn": lambda xs: max(_curv(_mod97(xs)) or [0])},
    {"id": "dp_clip_drawdown", "tier": 4, "fn": lambda xs: _drawdown(_clipped(xs))},
]

_POOL = [2, 3, 5, 7, 11, 13, -3, -5, -7, 0, 1, 4, 6, 9, 15, -2]


def build_hard_tasks(seed: int) -> list[dict]:
    tasks = []
    for sp in TASKS:
        fn = sp["fn"]
        r_tr = random.Random(f"dp|tr|{sp['id']}|{seed}")
        r_te = random.Random(f"dp|te|{sp['id']}|{seed}")
        r_hi = random.Random(f"dp|hi|{sp['id']}|{seed + 77777}")
        tr_in = [[r_tr.choice(_POOL) for _ in range(r_tr.randint(8, 12))] for _ in range(6)]
        te_in = [[r_te.choice(_POOL) for _ in range(r_te.randint(9, 13))] for _ in range(6)]
        hi_in = [[r_hi.choice(_POOL) for _ in range(r_hi.randint(10, 15))] for _ in range(8)]
        adv_in = [
            [0] * 10, [3, 0, 3, 0, 3, 0, 3, 0], [2, 3, 5, 7, 11, 13, 17, 19],
            [-5, 5, -5, 5, -5, 5, -5, 5], [1, 1, 2, 2, 3, 3, 5, 5, 7, 7],
        ]
        tasks.append({
            "task_id": sp["id"], "domain": DOMAIN, "tier": sp["tier"], "out_type": "int",
            "train": [(x, fn(x)) for x in tr_in],
            "adv": [(x, fn(x)) for x in adv_in],
            "test": [(x, fn(x)) for x in te_in],
            "hidden_eval": [(x, fn(x)) for x in hi_in],
        })
    return tasks


if __name__ == "__main__":
    ts = build_hard_tasks(1)
    for t in ts:
        print(t["task_id"], t["train"][0][1], t["hidden_eval"][0][1])
