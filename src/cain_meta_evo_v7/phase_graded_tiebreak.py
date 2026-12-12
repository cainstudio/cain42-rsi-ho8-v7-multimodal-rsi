"""Graded-oracle tie-break cycle.

The saturation family could not resolve the tie.  This cycle uses a calibrated
graded family (8 combinatorial_number_theory + 8 deep_composition tasks) that
shows real headroom, applies the structural proxy blind to a fresh 10-architecture
pool, and tests EXACT Top-1 (not tie-aware) plus a fresh CM confirmation.
"""
from __future__ import annotations

import copy
import hashlib
import json
import multiprocessing as mp
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.hda2_rsi.phase1_2_forensics import paired_stats
from cain.meta_evo_v3.meta_discovery_v3 import GovernanceGate
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import M0_EL_WEAK
from cain.meta_evo_v5.lodo_meta_evolver_v5 import run_v5_meta_step
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import build_cnt_validation_tasks, eval_mech_v5_crn
from cain.meta_evo_v5.phase_rsi_ho7_cm_confirm import _run as run_cm_arm
from cain.meta_evo_v7.hard_family import build_hard_tasks

OUT = REPO / "CAIN42_RSI_HO8_2026-12-12"
OUT.mkdir(exist_ok=True)
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SEEDS = [3701, 3702, 3703, 3704, 3705, 3706, 3707, 3708, 3709, 3710, 3711, 3712]


def arch(name, sk, mode, race, arity, syn, ts=False, cap=10):
    return {"name": name, "level": 4, "mechanism": name.lower(), "screen_mode": mode,
            "screen_k": sk, "sequential_racing": race, "max_arity": arity,
            "agnostic_synergy": syn, "cumulative_refine": True,
            "thompson_bandit": ts, "plateau_early_stop": True, "cand_cap": cap}


POOL = {
    "R1_RS_C8_A2_S3": arch("R1_RS_C8_A2_S3", 3, "entropy_strata", True, 2, True, cap=8),
    "R2_RS_C10_A2_S4": arch("R2_RS_C10_A2_S4", 4, "entropy_strata", True, 2, True, cap=10),
    "R3_RS_C8_A3_S3": arch("R3_RS_C8_A3_S3", 3, "entropy_strata", True, 3, True, cap=8),
    "R4_RS_C12_A3_S5": arch("R4_RS_C12_A3_S5", 5, "entropy_strata", True, 3, True, cap=12),
    "R5_RS_C6_A1_S2": arch("R5_RS_C6_A1_S2", 2, "entropy_strata", True, 1, True, cap=6),
    "R6_S_C14_A3_S2": arch("R6_S_C14_A3_S2", 2, "interleaved_fixed", False, 3, True, cap=14),
    "R7_R_C10_A2_S4": arch("R7_R_C10_A2_S4", 4, "entropy_strata", True, 2, False, cap=10),
    "R8_N_C8_A2_S3": arch("R8_N_C8_A2_S3", 3, "interleaved_fixed", False, 2, False, cap=8),
    "R9_RS_TS_C12_A3_S5": arch("R9_RS_TS_C12_A3_S5", 5, "entropy_strata", True, 3, True, ts=True, cap=12),
    "R10_RS_C10_A2_S6": arch("R10_RS_C10_A2_S6", 6, "interleaved_fixed", True, 2, True, cap=10),
}


def proxy_key(name, a):
    return (1 if a["sequential_racing"] else 0, 1 if a["agnostic_synergy"] else 0,
            -int(a["cand_cap"]), -int(a["screen_k"]))


def graded(seed):
    ts = build_cnt_validation_tasks(seed) + build_hard_tasks(seed)
    for i, t in enumerate(ts):
        if i >= 8:
            t["task_id"] = t["task_id"] + "_h"
    return ts


def oracle_one(name, a, sd):
    ev = IndependentBlindedEvaluatorV4()
    gate = GovernanceGate()
    bid = ev.blind_arm_id(f"GT_{name}")
    cur = copy.deepcopy(M0_EL_WEAK)
    bs = {}
    meta = fp = 0
    for g in range(1, 4):
        rec = run_v5_meta_step(a, cur, graded(sd + g * 1000), 850, 5200, sd, g,
                               random.Random(f"gt|{name}|{sd}|g{g}"),
                               gate=gate, evaluator=ev, blind_id=bid, bayes_state=bs)
        meta += rec["meta_ops"]; fp += rec["false_positives"]
        if rec["adopted"] is not None:
            cur = rec["adopted"]
    er = eval_mech_v5_crn(cur, graded(sd + 424242), 850, sd + 424242, "gt_eval", ev, bid)
    return {"name": name, "seed": sd, "final": er["solve_rate"], "meta": meta,
            "fp": fp + er["false_positives"], "levers": sum(1 for v in cur.values() if v)}


def cm_job(a):
    return run_cm_arm(*a)


def main():
    ranked = sorted(POOL.items(), key=lambda kv: (proxy_key(kv[0], kv[1]), kv[0]), reverse=True)
    proxy_order = [n for n, _ in ranked]
    proxy_top = proxy_order[0]
    pre = {"schema": "cain42.rsi_ho8.graded.preregistration.v1",
           "organization": "FIRME AI CORPORATION", "status_line": STATUS,
           "study_id": "RSI-HO-8-GRADED-TIEBREAK",
           "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "pool": POOL, "proxy_order": proxy_order, "proxy_top1": proxy_top,
           "oracle": {"family": "8 cnt + 8 deep_composition", "dev_seeds": SEEDS, "generations": 3},
           "pass_rule": "GRADED_TIEBREAK_VALIDATED iff proxy_top1 == oracle_top1 AND confirm beats CM (mean>=+0.03, CI low>0, ops<=1.10x, 0 FP).",
           "code_hashes": {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest()
                           for f in ("cain/meta_evo_v7/phase_graded_tiebreak.py",
                                     "cain/meta_evo_v7/hard_family.py")}}
    pre_p = OUT / "RSI_HO8_PREREGISTRATION.json"
    pre_p.write_text(json.dumps(pre, indent=1) + "\n")
    ts_ok, tsa = tsr_stamp(pre_p)
    pre_sha = hashlib.sha256(pre_p.read_bytes()).hexdigest()

    t0 = time.perf_counter()
    board = {}
    for name, a in POOL.items():
        rs = [oracle_one(name, a, sd) for sd in SEEDS]
        board[name] = {"final_mean": round(st.fmean(r["final"] for r in rs), 6),
                       "levers_mean": round(st.fmean(r["levers"] for r in rs), 2),
                       "meta_ops_mean": round(st.fmean(r["meta"] for r in rs), 0)}
    oracle_order = [n for n, _ in sorted(board.items(), key=lambda kv: kv[1]["final_mean"], reverse=True)]
    oracle_top = oracle_order[0]
    top = board[oracle_top]["final_mean"]
    tier = sorted(n for n, v in board.items() if abs(v["final_mean"] - top) <= 1e-9)
    exact = proxy_top == oracle_top
    print("proxy", proxy_order, flush=True)
    print("oracle", oracle_order, "tier", tier, "exact", exact, flush=True)

    dr = get_drand_beacon()
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < 24:
        s = int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big") % 90000 + 1450000
        if s not in seeds:
            seeds.append(s)
        i += 1
    jobs = [("GRADED_SELECTED_2GEN", sd, POOL[proxy_top], 2) for sd in seeds] + \
           [("COMPUTE_MATCHED_UNIVERSAL_NONREC", sd, None, 0) for sd in seeds]
    with mp.get_context("fork").Pool(4, maxtasksperchild=12) as pool:
        rows = pool.map(cm_job, jobs, chunksize=1)
    by = {}
    for r in rows:
        if "error" not in r:
            by.setdefault(r["arm"], {})[r["seed"]] = r
    val = lambda a, k: [by[a][s][k] for s in seeds]
    summ = {a: {"n": len(val(a, "unseen_5dom_solve")),
                "unseen_5dom_mean": round(st.fmean(val(a, "unseen_5dom_solve")), 6),
                "full_ops_mean": round(st.fmean(val(a, "full_ops")), 1),
                "false_positives": sum(val(a, "false_positives"))} for a in by}
    h1 = paired_stats(val("GRADED_SELECTED_2GEN", "unseen_5dom_solve"),
                      val("COMPUTE_MATCHED_UNIVERSAL_NONREC", "unseen_5dom_solve"))
    ratio = summ["GRADED_SELECTED_2GEN"]["full_ops_mean"] / summ["COMPUTE_MATCHED_UNIVERSAL_NONREC"]["full_ops_mean"]
    fp = summ["GRADED_SELECTED_2GEN"]["false_positives"]
    confirm = bool(h1["mean"] >= 0.03 and h1["ci95_t"][0] > 0 and ratio <= 1.10 and fp == 0)
    passed = bool(exact and confirm)
    verdict = "GRADED_TIEBREAK_VALIDATED" if passed else "GRADED_TIEBREAK_NOT_SUPPORTED"
    res = {"schema": "cain42.rsi_ho8.graded.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-HO-8-GRADED-TIEBREAK",
           "prereg_sha256": pre_sha, "rfc3161_verified": ts_ok, "rfc3161_tsa": tsa,
           "wall_seconds": round(time.perf_counter() - t0, 2),
           "proxy_order": proxy_order, "proxy_top1": proxy_top,
           "oracle_order": oracle_order, "oracle_top1": oracle_top,
           "oracle_max_tier": tier, "exact_top1_match": exact,
           "oracle_board": board, "confirm_arms": summ, "confirm_h1": h1,
           "confirm_ops_ratio": round(ratio, 4), "confirm_fp": fp,
           "confirm_pass": confirm, "verdict": verdict, "raw_rows": rows}
    (OUT / "RSI_HO8_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n=== VERDICT:", verdict, "===")
    for n, v in sorted(board.items(), key=lambda kv: kv[1]["final_mean"], reverse=True):
        print(f"  {n:22s} {v['final_mean']:.4f} lev={v['levers_mean']:.2f}")
    print("confirm", summ.get("GRADED_SELECTED_2GEN"), "vs", summ.get("COMPUTE_MATCHED_UNIVERSAL_NONREC"))
    print("H1", h1, "ratio", round(ratio, 4))


if __name__ == "__main__":
    main()
