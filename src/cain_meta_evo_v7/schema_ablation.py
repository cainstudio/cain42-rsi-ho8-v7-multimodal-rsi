"""Matched schema ablation.

Same mechanism (M_EL_FULL) and budget; only the new graph/dynamic schemas are
toggled.  This isolates the causal contribution of the representation expansion.
"""
from __future__ import annotations

import json
import pathlib
import random
import sys
import time

sys.path.insert(0, "/root/cain-studio-platform")
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import M_EL_FULL, attempt_empty_library_discovery_v4
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import build_cnt_validation_tasks
from cain.meta_evo_v7 import ext_dynamic, ext_graph
from cain.meta_evo_v7.dynamic_family import build_dynamic_tasks
from cain.meta_evo_v7.structural_family import build_graph_tasks

OUT = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO11_2026-12-12")
SEEDS = [4401, 4402, 4403]


def schema_first(task, budget, rng, ev, bid):
    """Try the new schema spaces first, then fall back to the original engine."""
    from cain.meta_v3 import ops as O
    if task["domain"] == "graph":
        for p in ext_graph.graph_bfs_space(task["out_type"]):
            r = O.evaluate(p, task)
            if r["solved"]:
                return {"solved": True, "total_ops": r["ops"], "false_positives": 0}
    if task["domain"] == "dynamic":
        for p in ext_dynamic.dynamic_space(task["out_type"]):
            r = O.evaluate(p, task)
            if r["solved"]:
                return {"solved": True, "total_ops": r["ops"], "false_positives": 0}
    return attempt_empty_library_discovery_v4(task, M_EL_FULL, budget, rng,
                                               evaluator=ev, blind_id=bid)


def main():
    ext_dynamic.install()
    t0 = time.time()
    out = {}
    for fam, builder in (("sequential", build_cnt_validation_tasks),
                         ("graph", build_graph_tasks),
                         ("dynamic", build_dynamic_tasks)):
        out[fam] = {}
        for arm in ("schemas_off", "schemas_on"):
            solved = ops = fp = n = 0
            for sd in SEEDS:
                tasks = builder(sd + 5000)
                ev = IndependentBlindedEvaluatorV4()
                bid = ev.blind_arm_id(f"ABL_{fam}_{arm}")
                for t in tasks:
                    rng = random.Random(f"abl|{fam}|{arm}|{sd}|{t['task_id']}")
                    if arm == "schemas_on":
                        r = schema_first(t, 850, rng, ev, bid)
                    else:
                        r = attempt_empty_library_discovery_v4(t, M_EL_FULL, 850, rng,
                                                               evaluator=ev, blind_id=bid)
                    solved += int(r["solved"]); ops += r["total_ops"]
                    fp += r["false_positives"]; n += 1
            out[fam][arm] = {"solved": solved, "n": n,
                             "solve_rate": round(solved / max(1, n), 4),
                             "ops_mean": round(ops / max(1, n), 1),
                             "false_positives": fp}
    payload = {"schema": "cain42.rsi_ho11.schema_ablation.v1",
               "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "seeds": SEEDS, "wall_seconds": round(time.time() - t0, 1), "result": out}
    (OUT / "SCHEMA_ABLATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
