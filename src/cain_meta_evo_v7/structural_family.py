"""V7 structural-diversity family: graph / fixpoint tasks.

The sequential families tie because the top architectures solve the same subset.
This module adds structurally different graph tasks (BFS distance, component
aggregation, eccentricity, two-hop counts) that require the fixpoint/graph
levers, so candidates can separate by *mechanism* rather than parameter.
"""
from __future__ import annotations

import random

from cain.ksr81r import domains as D

DOMAIN = "graph"


def _dists(adj, src):
    return D._bfs_dists(adj, src)


TASKS = [
    {"id": "gs_bfs_dist", "out_type": "list", "tier": 2,
     "fn": lambda inp: _dists(inp[0], inp[2])},
    {"id": "gs_far_max", "out_type": "int", "tier": 4,
     "fn": lambda inp: (lambda d: max([v for di, v in zip(d, inp[1]) if 3 <= di < 99] or [-999]))(_dists(inp[0], inp[2]))},
    {"id": "gs_reachable_count", "out_type": "int", "tier": 2,
     "fn": lambda inp: sum(1 for x in _dists(inp[0], inp[2]) if x < 99)},
    {"id": "gs_diameter", "out_type": "int", "tier": 3,
     "fn": lambda inp: max([x for x in _dists(inp[0], inp[2]) if x < 99] or [0])},
    {"id": "gs_component_min", "out_type": "int", "tier": 3,
     "fn": lambda inp: min([v for di, v in zip(_dists(inp[0], inp[2]), inp[1]) if di < 99] or [0])},
    {"id": "gs_two_hop_count", "out_type": "int", "tier": 4,
     "fn": lambda inp: sum(1 for x in _dists(inp[0], inp[2]) if x == 2)},
    {"id": "gs_component_max", "out_type": "int", "tier": 3,
     "fn": lambda inp: max([v for di, v in zip(_dists(inp[0], inp[2]), inp[1]) if di < 99] or [0])},
    {"id": "gs_reachable_sum", "out_type": "int", "tier": 4,
     "fn": lambda inp: sum(v for di, v in zip(_dists(inp[0], inp[2]), inp[1]) if di < 99)},
]


def build_graph_tasks(seed: int) -> list[dict]:
    tasks = []
    for sp in TASKS:
        r_tr = random.Random(f"gs|tr|{sp['id']}|{seed}")
        r_va = random.Random(f"gs|va|{sp['id']}|{seed}")
        r_te = random.Random(f"gs|te|{sp['id']}|{seed}")
        r_hi = random.Random(f"gs|hi|{sp['id']}|{seed + 77777}")
        tr_in = [D.gen_input("graph", r_tr, "train") for _ in range(6)]
        va_in = [D.gen_input("graph", r_va, "val") for _ in range(5)]
        te_in = [D.gen_input("graph", r_te, "test") for _ in range(6)]
        hi_in = [D.gen_input("graph", r_hi, "test") for _ in range(8)]
        adv_in = D.gen_adversarial_inputs("graph")
        tasks.append({
            "task_id": sp["id"], "domain": DOMAIN, "tier": sp["tier"],
            "out_type": sp["out_type"],
            "train": [(x, sp["fn"](x)) for x in tr_in],
            "val": [(x, sp["fn"](x)) for x in va_in],
            "adv": [(x, sp["fn"](x)) for x in adv_in],
            "test": [(x, sp["fn"](x)) for x in te_in],
            "hidden_eval": [(x, sp["fn"](x)) for x in hi_in],
        })
    return tasks


if __name__ == "__main__":
    ts = build_graph_tasks(1)
    for t in ts:
        print(t["task_id"], t["out_type"], t["train"][0][1])
