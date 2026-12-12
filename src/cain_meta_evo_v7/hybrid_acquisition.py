"""Hybrid targeted acquisition pilot.

Extends the HO-11 targeted rule to sequential: a greedy forward search over the
known sequential levers, plus direct graph/dynamic schema acquisition.  Final
evaluation on a mixed held-out set, compared with a compute-matched universal
nonrecursive control.
"""
from __future__ import annotations

import copy
import json
import pathlib
import random
import statistics as st
import sys

sys.path.insert(0, "/root/cain-studio-platform")
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import M0_EL_WEAK
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import build_cnt_validation_tasks, eval_mech_v5_crn
from cain.meta_evo_v5.universal_nonrec_control_v5 import run_universal_nonrecursive_search
from cain.meta_evo_v7 import expanded_engine
from cain.meta_evo_v7.dynamic_family import build_dynamic_tasks
from cain.meta_evo_v7.structural_family import build_graph_tasks

OUT = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO11_2026-12-12")
SEEDS = [4701, 4702, 4703]
SEQ_LEVERS = [
    "el_fail_fast", "el_semantic_dedup", "el_io_signature_prior",
    "el_stage1_beam_abstraction", "el_two_stage_compositional_synth",
    "el_cegis_residual_repair", "el_dual_register_grammar",
    "el_three_stage_pipeline_synth", "el_adaptive_budget_allocator",
]


def mixed(seed):
    return build_cnt_validation_tasks(seed) + build_graph_tasks(seed) + build_dynamic_tasks(seed)


def eval_mixed(cur, seed, ev, bid):
    er = eval_mech_v5_crn(cur, mixed(seed), 850, seed, "hyb_eval", ev, bid)
    by = {}
    for t in er["per_task"]:
        d = "sequential" if t["domain"] == "combinatorial_number_theory" else t["domain"]
        by.setdefault(d, []).append(1 if t["solved"] else 0)
    return er, {d: sum(v) / max(1, len(v)) for d, v in by.items()}


def acquire(seed):
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id("HYBRID")
    cur = copy.deepcopy(M0_EL_WEAK)
    acq_ops = 0

    # Sequential: greedy forward selection on a sequential probe set.
    seq_tasks = build_cnt_validation_tasks(seed + 2000)
    _r = eval_mech_v5_crn(cur, seq_tasks, 850, seed + 2000, "hyb_seq", ev, bid)
    acq_ops += _r["total_ops"]
    base = _r["solve_rate"]
    for _ in range(4):
        best = None
        for lv in SEQ_LEVERS:
            if cur.get(lv):
                continue
            cand = copy.deepcopy(cur); cand[lv] = True
            _r = eval_mech_v5_crn(cand, seq_tasks, 850, seed + 2000, "hyb_seq", ev, bid)
            acq_ops += _r["total_ops"]
            sr = _r["solve_rate"]
            if sr > base and (best is None or sr > best[0]):
                best = (sr, lv)
        if best is None:
            break
        base, lv = best
        cur[lv] = True

    # Graph / dynamic: targeted schema levers.
    for dom, lever, builder in (("graph", "el_graph_bfs", build_graph_tasks),
                                ("dynamic", "el_dynamic_schema", build_dynamic_tasks)):
        tasks = builder(seed + 3000)
        er0 = eval_mech_v5_crn(cur, tasks, 850, seed + 3000, f"hyb_{dom}_b", ev, bid)
        acq_ops += er0["total_ops"]
        cand = copy.deepcopy(cur); cand[lever] = True
        er1 = eval_mech_v5_crn(cand, tasks, 850, seed + 3000, f"hyb_{dom}_c", ev, bid)
        acq_ops += er1["total_ops"]
        if er1["solve_rate"] > er0["solve_rate"]:
            cur = cand

    er, per = eval_mixed(cur, seed + 99999, ev, bid)
    return {"seed": seed, "solve": er["solve_rate"], "per_domain": per,
            "eval_ops": er["total_ops"], "acq_ops": acq_ops,
            "ops": acq_ops + er["total_ops"], "fp": er["false_positives"],
            "levers": [k for k, v in cur.items() if v]}


def cm_arm(seed):
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id("HYBRID_CM")
    solved = ops = fp = n = 0
    for t in mixed(seed + 99999):
        r = run_universal_nonrecursive_search(t, budget_ops=760,
                                              rng=random.Random(f"hybcm|{seed}|{t['task_id']}"),
                                              evaluator=ev, blind_id=bid)
        solved += int(r["solved"]); ops += r["total_ops"]; fp += r["false_positives"]; n += 1
    return {"solve": solved / max(1, n), "ops": ops, "fp": fp}


def main():
    expanded_engine.install()
    rows = [acquire(sd) for sd in SEEDS]
    cm = [cm_arm(sd) for sd in SEEDS]
    board = {
        "hybrid": {"solve": round(st.fmean(r["solve"] for r in rows), 4),
                   "acq_ops": round(st.fmean(r["acq_ops"] for r in rows), 1),
                   "eval_ops": round(st.fmean(r["eval_ops"] for r in rows), 1),
                   "ops": round(st.fmean(r["ops"] for r in rows), 1),
                   "fp": sum(r["fp"] for r in rows),
                   "per_domain": {d: round(st.fmean(r["per_domain"].get(d, 0.0) for r in rows), 4)
                                  for d in ("sequential", "graph", "dynamic")},
                   "levers": rows[0]["levers"]},
        "cm": {"solve": round(st.fmean(r["solve"] for r in cm), 4),
               "ops": round(st.fmean(r["ops"] for r in cm), 1),
               "fp": sum(r["fp"] for r in cm)},
    }
    board["diff"] = round(board["hybrid"]["solve"] - board["cm"]["solve"], 4)
    board["ops_ratio"] = round(board["hybrid"]["ops"] / max(1.0, board["cm"]["ops"]), 4)
    out = {"schema": "cain42.rsi_ho11.hybrid_acq.v1", "seeds": SEEDS,
           "board": board, "rows": rows, "cm_rows": cm}
    (OUT / "HYBRID_ACQUISITION_PILOT.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(board, indent=1))


if __name__ == "__main__":
    main()
