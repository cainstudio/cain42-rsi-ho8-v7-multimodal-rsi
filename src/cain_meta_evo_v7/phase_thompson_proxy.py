"""Thompson-aware proxy, out-of-sample (fresh pool + fresh dev seeds).

DISCLOSURE: the Thompson feature was added after the HO-8 oracle showed
`R9` (thompson_bandit=True) as the unique top.  This is therefore a
*feature-rule validation*, not a blind discovery: the question is whether the
rule generalizes to 10 new architectures and fresh oracle seeds.

Proxy rule: prefer thompson_bandit, then agnostic_synergy, then higher
max_arity, then lower cand_cap, then lower screen_k, then name.
"""
from __future__ import annotations

import hashlib
import json
import multiprocessing as mp
import pathlib
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.hda2_rsi.phase1_2_forensics import paired_stats
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp
from cain.meta_evo_v5.phase_rsi_ho7_cm_confirm import _run as run_cm_arm
from cain.meta_evo_v7.phase_graded_tiebreak import graded, oracle_one

OUT = REPO / "CAIN42_RSI_HO8_2026-12-12"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SEEDS = [3801, 3802, 3803, 3804, 3805, 3806, 3807, 3808, 3809, 3810, 3811, 3812]


def arch(name, sk, mode, race, arity, syn, ts, cap=10):
    return {"name": name, "level": 4, "mechanism": name.lower(), "screen_mode": mode,
            "screen_k": sk, "sequential_racing": race, "max_arity": arity,
            "agnostic_synergy": syn, "cumulative_refine": True,
            "thompson_bandit": ts, "plateau_early_stop": True, "cand_cap": cap}


POOL = {
    "S1_TS_RS_C12_A3_S5": arch("S1_TS_RS_C12_A3_S5", 5, "entropy_strata", True, 3, True, True, 12),
    "S2_TS_RS_C10_A2_S4": arch("S2_TS_RS_C10_A2_S4", 4, "entropy_strata", True, 2, True, True, 10),
    "S3_TS_RS_C8_A2_S3": arch("S3_TS_RS_C8_A2_S3", 3, "entropy_strata", True, 2, True, True, 8),
    "S4_TS_S_C12_A3_S5": arch("S4_TS_S_C12_A3_S5", 5, "interleaved_fixed", False, 3, True, True, 12),
    "S5_TS_C10_A2_S4": arch("S5_TS_C10_A2_S4", 4, "entropy_strata", True, 2, False, True, 10),
    "S6_RS_C8_A3_S3": arch("S6_RS_C8_A3_S3", 3, "entropy_strata", True, 3, True, False, 8),
    "S7_RS_C10_A2_S4": arch("S7_RS_C10_A2_S4", 4, "entropy_strata", True, 2, True, False, 10),
    "S8_N_C8_A2_S3": arch("S8_N_C8_A2_S3", 3, "interleaved_fixed", False, 2, False, False, 8),
    "S9_TS_RS_C14_A3_S6": arch("S9_TS_RS_C14_A3_S6", 6, "entropy_strata", True, 3, True, True, 14),
    "S10_TS_RS_C6_A1_S2": arch("S10_TS_RS_C6_A1_S2", 2, "entropy_strata", True, 1, True, True, 6),
}


def proxy_key(name, a):
    return (1 if a["thompson_bandit"] else 0, 1 if a["agnostic_synergy"] else 0,
            int(a["max_arity"]), -int(a["cand_cap"]), -int(a["screen_k"]))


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
    pre = {"schema": "cain42.rsi_ho8.thompson_proxy.preregistration.v1",
           "organization": "FIRME AI CORPORATION", "status_line": STATUS,
           "study_id": "RSI-HO-8-THOMPSON-PROXY",
           "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "disclosure": "Thompson feature learned from HO-8 oracle; this is a feature-rule validation on a fresh pool.",
           "pool": POOL, "proxy_order": proxy_order, "proxy_top1": proxy_top,
           "oracle": {"family": "graded 8 cnt + 8 deep_composition", "dev_seeds": SEEDS, "generations": 3},
           "pass_rule": "THOMPSON_PROXY_VALIDATED iff proxy_top1 == oracle_top1 AND confirm beats CM (mean>=+0.03, CI low>0, ops<=1.10x, 0 FP).",
           "code_hashes": {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest()
                           for f in ("cain/meta_evo_v7/phase_thompson_proxy.py",
                                     "cain/meta_evo_v7/phase_graded_tiebreak.py",
                                     "cain/meta_evo_v7/hard_family.py")}}
    pre_p = OUT / "RSI_HO8_THOMPSON_PREREGISTRATION.json"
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
    print("proxy", proxy_order, flush=True)
    print("oracle", oracle_order, "tier", tier, "exact", exact, "rho", round(rho, 3), flush=True)

    dr = get_drand_beacon()
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < 24:
        s = int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big") % 90000 + 1500000
        if s not in seeds:
            seeds.append(s)
        i += 1
    jobs = [("THOMPSON_SELECTED_2GEN", sd, POOL[proxy_top], 2) for sd in seeds] + \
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
    h1 = paired_stats(val("THOMPSON_SELECTED_2GEN", "unseen_5dom_solve"),
                      val("COMPUTE_MATCHED_UNIVERSAL_NONREC", "unseen_5dom_solve"))
    ratio = summ["THOMPSON_SELECTED_2GEN"]["full_ops_mean"] / summ["COMPUTE_MATCHED_UNIVERSAL_NONREC"]["full_ops_mean"]
    fp = summ["THOMPSON_SELECTED_2GEN"]["false_positives"]
    confirm = bool(h1["mean"] >= 0.03 and h1["ci95_t"][0] > 0 and ratio <= 1.10 and fp == 0)
    passed = bool(exact and confirm)
    verdict = "THOMPSON_PROXY_VALIDATED" if passed else "THOMPSON_PROXY_NOT_SUPPORTED"
    res = {"schema": "cain42.rsi_ho8.thompson_proxy.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-HO-8-THOMPSON-PROXY",
           "prereg_sha256": pre_sha, "rfc3161_verified": ts_ok, "rfc3161_tsa": tsa,
           "wall_seconds": round(time.perf_counter() - t0, 2),
           "proxy_order": proxy_order, "proxy_top1": proxy_top,
           "oracle_order": oracle_order, "oracle_top1": oracle_top,
           "oracle_max_tier": tier, "exact_top1_match": exact, "spearman": round(rho, 4),
           "oracle_board": board, "confirm_arms": summ, "confirm_h1": h1,
           "confirm_ops_ratio": round(ratio, 4), "confirm_fp": fp,
           "confirm_pass": confirm, "verdict": verdict, "raw_rows": rows}
    (OUT / "RSI_HO8_THOMPSON_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n=== VERDICT:", verdict, "===")
    for n, v in sorted(board.items(), key=lambda kv: kv[1]["final_mean"], reverse=True):
        print(f"  {n:22s} {v['final_mean']:.4f} lev={v['levers_mean']:.2f}")
    print("confirm", summ.get("THOMPSON_SELECTED_2GEN"), "vs", summ.get("COMPUTE_MATCHED_UNIVERSAL_NONREC"))
    print("H1", h1, "ratio", round(ratio, 4))


if __name__ == "__main__":
    main()
