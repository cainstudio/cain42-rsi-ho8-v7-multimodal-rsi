"""Finer-grained oracle cycle.

The 16-task graded family tied 8/10 architectures.  This cycle evaluates on
48 tasks (3 fresh instances per type, 1/48 resolution), applies the
Thompson-aware proxy blind to a fresh pool, and requires:
    max tier <= 3  AND  (exact Top-1 OR Spearman >= 0.7)  AND  CM confirmation.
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
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import eval_mech_v5_crn
from cain.meta_evo_v5.phase_rsi_ho7_cm_confirm import _run as run_cm_arm
from cain.meta_evo_v7.phase_graded_tiebreak import graded

OUT = REPO / "CAIN42_RSI_HO9_2026-12-12"
OUT.mkdir(exist_ok=True)
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SEEDS = [3901, 3902, 3903, 3904, 3905, 3906, 3907, 3908]


def arch(name, sk, mode, race, arity, syn, ts, cap=10):
    return {"name": name, "level": 4, "mechanism": name.lower(), "screen_mode": mode,
            "screen_k": sk, "sequential_racing": race, "max_arity": arity,
            "agnostic_synergy": syn, "cumulative_refine": True,
            "thompson_bandit": ts, "plateau_early_stop": True, "cand_cap": cap}


POOL = {
    "T1_TS_RS_C12_A3_S5": arch("T1_TS_RS_C12_A3_S5", 5, "entropy_strata", True, 3, True, True, 12),
    "T2_TS_RS_C10_A2_S4": arch("T2_TS_RS_C10_A2_S4", 4, "entropy_strata", True, 2, True, True, 10),
    "T3_TS_RS_C8_A3_S3": arch("T3_TS_RS_C8_A3_S3", 3, "entropy_strata", True, 3, True, True, 8),
    "T4_TS_S_C12_A3_S5": arch("T4_TS_S_C12_A3_S5", 5, "interleaved_fixed", False, 3, True, True, 12),
    "T5_TS_C10_A2_S4": arch("T5_TS_C10_A2_S4", 4, "entropy_strata", True, 2, False, True, 10),
    "T6_RS_C8_A3_S3": arch("T6_RS_C8_A3_S3", 3, "entropy_strata", True, 3, True, False, 8),
    "T7_RS_C10_A2_S4": arch("T7_RS_C10_A2_S4", 4, "entropy_strata", True, 2, True, False, 10),
    "T8_N_C8_A2_S3": arch("T8_N_C8_A2_S3", 3, "interleaved_fixed", False, 2, False, False, 8),
    "T9_TS_RS_C14_A3_S6": arch("T9_TS_RS_C14_A3_S6", 6, "entropy_strata", True, 3, True, True, 14),
    "T10_TS_RS_C6_A1_S2": arch("T10_TS_RS_C6_A1_S2", 2, "entropy_strata", True, 1, True, True, 6),
}


def proxy_key(name, a):
    return (1 if a["thompson_bandit"] else 0, 1 if a["agnostic_synergy"] else 0,
            int(a["max_arity"]), -int(a["cand_cap"]), -int(a["screen_k"]))


def fine_eval(seed):
    ts = []
    for k in range(3):
        for t in graded(seed + k * 1000):
            t = copy.deepcopy(t)
            t["task_id"] = f"{t['task_id']}_s{k}"
            ts.append(t)
    return ts


def oracle_one(name, a, sd):
    ev = IndependentBlindedEvaluatorV4()
    gate = GovernanceGate()
    bid = ev.blind_arm_id(f"FO_{name}")
    cur = copy.deepcopy(M0_EL_WEAK)
    bs = {}
    for g in range(1, 4):
        rec = run_v5_meta_step(a, cur, graded(sd + g * 1000), 850, 5200, sd, g,
                               random.Random(f"fo|{name}|{sd}|g{g}"),
                               gate=gate, evaluator=ev, blind_id=bid, bayes_state=bs)
        if rec["adopted"] is not None:
            cur = rec["adopted"]
    er = eval_mech_v5_crn(cur, fine_eval(sd + 424242), 850, sd + 424242, "fo_eval", ev, bid)
    return {"name": name, "seed": sd, "final": er["solve_rate"],
            "levers": sum(1 for v in cur.values() if v)}


def cm_job(a):
    return run_cm_arm(*a)


def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = st.fmean(rx), st.fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else 0.0


def main():
    ranked = sorted(POOL.items(), key=lambda kv: (proxy_key(kv[0], kv[1]), kv[0]), reverse=True)
    proxy_order = [n for n, _ in ranked]
    proxy_top = proxy_order[0]
    pre = {"schema": "cain42.rsi_ho9.fine_oracle.preregistration.v1",
           "organization": "FIRME AI CORPORATION", "status_line": STATUS,
           "study_id": "RSI-HO-9-FINE-ORACLE",
           "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "disclosure": "Thompson-aware proxy learned from HO-8; this is a validation on a fresh pool with a finer 48-task oracle.",
           "pool": POOL, "proxy_order": proxy_order, "proxy_top1": proxy_top,
           "oracle": {"family": "48 tasks (3 instances of graded 8+8)", "dev_seeds": SEEDS, "generations": 3},
           "pass_rule": "FINE_ORACLE_SELECTOR_VALIDATED iff oracle max tier <= 3 AND (proxy_top1 == oracle_top1 OR Spearman >= 0.7) AND confirm beats CM (mean>=+0.03, CI low>0, ops<=1.10x, 0 FP).",
           "code_hashes": {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest()
                           for f in ("cain/meta_evo_v7/phase_fine_oracle.py",
                                     "cain/meta_evo_v7/phase_graded_tiebreak.py",
                                     "cain/meta_evo_v7/hard_family.py")}}
    pre_p = OUT / "RSI_HO9_PREREGISTRATION.json"
    pre_p.write_text(json.dumps(pre, indent=1) + "\n")
    ts_ok, tsa = tsr_stamp(pre_p)
    pre_sha = hashlib.sha256(pre_p.read_bytes()).hexdigest()

    t0 = time.perf_counter()
    board = {}
    for name, a in POOL.items():
        rs = [oracle_one(name, a, sd) for sd in SEEDS]
        board[name] = {"final_mean": round(st.fmean(r["final"] for r in rs), 6),
                       "levers_mean": round(st.fmean(r["levers"] for r in rs), 2)}
    oracle_order = [n for n, _ in sorted(board.items(), key=lambda kv: kv[1]["final_mean"], reverse=True)]
    oracle_top = oracle_order[0]
    top = board[oracle_top]["final_mean"]
    tier = sorted(n for n, v in board.items() if abs(v["final_mean"] - top) <= 1e-9)
    exact = proxy_top == oracle_top
    rho = spearman([proxy_order.index(n) for n in POOL], [oracle_order.index(n) for n in POOL])
    fine = len(tier) <= 3
    identified = exact or rho >= 0.7
    print("proxy", proxy_order, flush=True)
    print("oracle", oracle_order, "tier", tier, f"({len(tier)})", "exact", exact, "rho", round(rho, 3), flush=True)

    dr = get_drand_beacon()
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < 24:
        s = int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big") % 90000 + 1550000
        if s not in seeds:
            seeds.append(s)
        i += 1
    jobs = [("FINE_SELECTED_2GEN", sd, POOL[proxy_top], 2) for sd in seeds] + \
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
    h1 = paired_stats(val("FINE_SELECTED_2GEN", "unseen_5dom_solve"),
                      val("COMPUTE_MATCHED_UNIVERSAL_NONREC", "unseen_5dom_solve"))
    ratio = summ["FINE_SELECTED_2GEN"]["full_ops_mean"] / summ["COMPUTE_MATCHED_UNIVERSAL_NONREC"]["full_ops_mean"]
    fp = summ["FINE_SELECTED_2GEN"]["false_positives"]
    confirm = bool(h1["mean"] >= 0.03 and h1["ci95_t"][0] > 0 and ratio <= 1.10 and fp == 0)
    passed = bool(fine and identified and confirm)
    verdict = "FINE_ORACLE_SELECTOR_VALIDATED" if passed else "FINE_ORACLE_SELECTOR_NOT_SUPPORTED"
    res = {"schema": "cain42.rsi_ho9.fine_oracle.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-HO-9-FINE-ORACLE",
           "prereg_sha256": pre_sha, "rfc3161_verified": ts_ok, "rfc3161_tsa": tsa,
           "wall_seconds": round(time.perf_counter() - t0, 2),
           "proxy_order": proxy_order, "proxy_top1": proxy_top,
           "oracle_order": oracle_order, "oracle_top1": oracle_top,
           "oracle_max_tier": tier, "tier_size": len(tier),
           "exact_top1_match": exact, "spearman": round(rho, 4),
           "fine_grain": fine, "identified": identified,
           "oracle_board": board, "confirm_arms": summ, "confirm_h1": h1,
           "confirm_ops_ratio": round(ratio, 4), "confirm_fp": fp,
           "confirm_pass": confirm, "verdict": verdict, "raw_rows": rows}
    (OUT / "RSI_HO9_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n=== VERDICT:", verdict, "===")
    for n, v in sorted(board.items(), key=lambda kv: kv[1]["final_mean"], reverse=True):
        print(f"  {n:22s} {v['final_mean']:.4f} lev={v['levers_mean']:.2f}")
    print("confirm", summ.get("FINE_SELECTED_2GEN"), "vs", summ.get("COMPUTE_MATCHED_UNIVERSAL_NONREC"))
    print("H1", h1, "ratio", round(ratio, 4))


if __name__ == "__main__":
    main()
