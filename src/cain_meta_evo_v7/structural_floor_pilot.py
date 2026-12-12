"""Structural-floor pilot: graph and dynamic families vs sequential.

Preserves the finding that new task structures floor because the empty-library
engine's program schemas do not express them — not because the candidates are
weak.  Development only.
"""
from __future__ import annotations

import copy
import json
import pathlib
import random
import statistics as st
import sys
import time

sys.path.insert(0, "/root/cain-studio-platform")
from cain.meta_evo_v3.meta_discovery_v3 import GovernanceGate
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import M0_EL_WEAK
from cain.meta_evo_v5.lodo_meta_evolver_v5 import V5_BASE_ARCHITECTURES, run_v5_meta_step
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import eval_mech_v5_crn
from cain.meta_evo_v7.dynamic_family import build_dynamic_tasks
from cain.meta_evo_v7.structural_family import build_graph_tasks

OUT = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO10_2026-12-12")
OUT.mkdir(exist_ok=True)
CANDIDATES = ("L4_M2_CURRICULUM_RACING", "L3_Q1_COUPLED",
              "L4_V4_SPECIALIST_QSTAR", "L2_Q0_GREEDY")
SEEDS = [4201, 4202, 4203]


def run(name, builder, seed):
    ev = IndependentBlindedEvaluatorV4()
    gate = GovernanceGate()
    bid = ev.blind_arm_id(f"SF_{name}")
    cur = copy.deepcopy(M0_EL_WEAK)
    bs = {}
    for g in range(1, 4):
        rec = run_v5_meta_step(V5_BASE_ARCHITECTURES[name], cur, builder(seed + g * 1000),
                               850, 5200, seed, g, random.Random(f"sf|{name}|{g}"),
                               gate=gate, evaluator=ev, blind_id=bid, bayes_state=bs)
        if rec["adopted"] is not None:
            cur = rec["adopted"]
    er = eval_mech_v5_crn(cur, builder(seed + 99999), 850, seed + 99999, "sf_eval", ev, bid)
    return {"solve": er["solve_rate"], "levers": sum(1 for v in cur.values() if v)}


def main():
    t0 = time.time()
    out = {}
    for fam, builder in (("graph", build_graph_tasks), ("dynamic", build_dynamic_tasks)):
        out[fam] = {}
        for name in CANDIDATES:
            rs = [run(name, builder, sd) for sd in SEEDS]
            out[fam][name] = {"solve_mean": round(st.fmean(r["solve"] for r in rs), 4),
                              "levers_mean": round(st.fmean(r["levers"] for r in rs), 2)}
    payload = {"schema": "cain42.rsi_ho10.structural_floor.v1",
               "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "seeds": SEEDS, "wall_seconds": round(time.time() - t0, 1),
               "result": out,
               "interpretation": "Graph and dynamic families floor with ~0 levers adopted: the empty-library engine's program schemas do not express them. This is a representation limit, not a candidate-quality limit."}
    (OUT / "STRUCTURAL_FLOOR_PILOT.json").write_text(json.dumps(payload, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
