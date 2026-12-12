"""Acquisition pilot: are the new schema levers adopted from failure?

Control runs the frozen V5 engine (no new levers). Treatment installs the two
schema levers and the expanded call site. Same candidate (M2), same budget,
mixed sequential/graph/dynamic probes.
"""
from __future__ import annotations

import copy
import json
import pathlib
import random
import statistics as st
import sys

sys.path.insert(0, "/root/cain-studio-platform")
from cain.meta_evo_v3.meta_discovery_v3 import GovernanceGate
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import M0_EL_WEAK
from cain.meta_evo_v5.lodo_meta_evolver_v5 import V5_BASE_ARCHITECTURES, run_v5_meta_step
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import build_cnt_validation_tasks, eval_mech_v5_crn
from cain.meta_evo_v7.dynamic_family import build_dynamic_tasks
from cain.meta_evo_v7.structural_family import build_graph_tasks

OUT = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO11_2026-12-12")
SEEDS = [4501, 4502, 4503]
ARCH = V5_BASE_ARCHITECTURES["L4_M2_CURRICULUM_RACING"]


def mixed(seed):
    ts = build_cnt_validation_tasks(seed) + build_graph_tasks(seed) + build_dynamic_tasks(seed)
    return ts


def run_once(arm):
    solved, levers, meta_ops, fp = [], [], [], 0
    for sd in SEEDS:
        ev = IndependentBlindedEvaluatorV4()
        gate = GovernanceGate()
        bid = ev.blind_arm_id(f"ACQ_{arm}")
        cur = copy.deepcopy(M0_EL_WEAK)
        bs = {}
        ops = 0
        for g in range(1, 4):
            rec = run_v5_meta_step(ARCH, cur, mixed(sd + g * 1000), 850, 5200, sd, g,
                                   random.Random(f"acq|{arm}|{sd}|g{g}"),
                                   gate=gate, evaluator=ev, blind_id=bid, bayes_state=bs)
            ops += rec["meta_ops"]; fp += rec["false_positives"]
            if rec["adopted"] is not None:
                cur = rec["adopted"]
        er = eval_mech_v5_crn(cur, mixed(sd + 99999), 850, sd + 99999, "acq_eval", ev, bid)
        solved.append(er["solve_rate"]); levers.append({k: bool(v) for k, v in cur.items() if v})
        meta_ops.append(ops); fp += er["false_positives"]
    return {"arm": arm,
            "solve_mean": round(st.fmean(solved), 4),
            "ops_mean": round(st.fmean(meta_ops), 1),
            "false_positives": fp,
            "graph_lever_rate": round(st.fmean(1.0 if lv.get("el_graph_bfs") else 0.0 for lv in levers), 3),
            "dyn_lever_rate": round(st.fmean(1.0 if lv.get("el_dynamic_schema") else 0.0 for lv in levers), 3),
            "levers": levers}


def main():
    control = run_once("control")
    from cain.meta_evo_v7 import expanded_engine
    expanded_engine.install()
    treatment = run_once("expanded")
    out = {"schema": "cain42.rsi_ho11.acquisition.v1",
           "seeds": SEEDS, "control": control, "treatment": treatment}
    (OUT / "ACQUISITION_PILOT.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "schema"}, indent=1))


if __name__ == "__main__":
    main()
