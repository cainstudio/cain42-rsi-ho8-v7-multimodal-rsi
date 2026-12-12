"""V7 structural-diversity family: dynamic / nonstationary streams.

Graph tasks floored because the empty-library engine does not express them.
Dynamic streams exercise LATCH / TRIPLE_SCAN / window levers instead, and the V5
architectures already solve the `dynamic` domain at ~0.5, so there is headroom.
"""
from __future__ import annotations

import random

from cain.ksr81r import domains as D

DOMAIN = "dynamic"


def _regime(stream, p):
    s, out = 0, []
    for x in stream:
        if x >= p:
            s = 1
        elif x <= -p:
            s = 0
        out.append(s)
    return out


def _transitions(stream, p):
    r = _regime(stream, p)
    return sum(1 for i in range(1, len(r)) if r[i] != r[i - 1])


def _longest_above(stream, p):
    best = cur = 0
    for x in stream:
        if x >= p:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def _drawdown(stream):
    pk, dd = stream[0], 0
    for x in stream:
        if x > pk:
            pk = x
        if pk - x > dd:
            dd = pk - x
    return dd


TASKS = [
    {"id": "ds_regime_transitions", "tier": 4, "fn": lambda inp: _transitions(inp[0], inp[1])},
    {"id": "ds_above_persistence", "tier": 3, "fn": lambda inp: _longest_above(inp[0], inp[1])},
    {"id": "ds_drawdown", "tier": 3, "fn": lambda inp: _drawdown(inp[0])},
    {"id": "ds_abs_sum", "tier": 2, "fn": lambda inp: sum(abs(x) for x in inp[0])},
    {"id": "ds_residual_max", "tier": 2, "fn": lambda inp: max(abs(x - inp[1]) for x in inp[0])},
    {"id": "ds_shock_count", "tier": 3, "fn": lambda inp: sum(1 for x in inp[0] if abs(x) > inp[1])},
    {"id": "ds_range", "tier": 2, "fn": lambda inp: max(inp[0]) - min(inp[0])},
    {"id": "ds_regime_above_count", "tier": 4, "fn": lambda inp: sum(_regime(inp[0], inp[1]))},
]


def build_dynamic_tasks(seed: int) -> list[dict]:
    tasks = []
    for sp in TASKS:
        r_tr = random.Random(f"ds|tr|{sp['id']}|{seed}")
        r_va = random.Random(f"ds|va|{sp['id']}|{seed}")
        r_te = random.Random(f"ds|te|{sp['id']}|{seed}")
        r_hi = random.Random(f"ds|hi|{sp['id']}|{seed + 77777}")
        tr_in = [D.gen_input("dynamic", r_tr, "train") for _ in range(6)]
        va_in = [D.gen_input("dynamic", r_va, "val") for _ in range(5)]
        te_in = [D.gen_input("dynamic", r_te, "test") for _ in range(6)]
        hi_in = [D.gen_input("dynamic", r_hi, "test") for _ in range(8)]
        adv_in = D.gen_adversarial_inputs("dynamic")
        tasks.append({
            "task_id": sp["id"], "domain": DOMAIN, "tier": sp["tier"], "out_type": "int",
            "train": [(x, sp["fn"](x)) for x in tr_in],
            "val": [(x, sp["fn"](x)) for x in va_in],
            "adv": [(x, sp["fn"](x)) for x in adv_in],
            "test": [(x, sp["fn"](x)) for x in te_in],
            "hidden_eval": [(x, sp["fn"](x)) for x in hi_in],
        })
    return tasks


if __name__ == "__main__":
    for t in build_dynamic_tasks(1):
        print(t["task_id"], t["train"][0][1])
