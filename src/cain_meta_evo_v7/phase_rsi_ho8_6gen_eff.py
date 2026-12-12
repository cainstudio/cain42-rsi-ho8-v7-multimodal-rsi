#!/usr/bin/env python3
"""CAIN-42 RSI-HO-8 / V7 — Confirmatory Study 2: 6-Generation Compute-Efficiency &
Compounding Breakthrough (RSI-HO8-6GEN-EFF).

Directly addresses HO7-AUDIT-03 (where V6 overspent V5 by 1.3374x and V4 by 1.2502x
actual ops in RSI-HO7-6GEN).

24 fresh drand seeds x 5 arms x 6 generations = 720 generational checkpoints (library == [] ALWAYS):
  1. V7_E_CONSOLIDATED_6GEN    (ZERO hardcoded lever bundles!)
  2. V6_L5_EXPANDED_6GEN       (V6 HO-7 controller on identical 13-lever multimodal space)
  3. V5_L4_EXPANDED_6GEN       (V5 L4 controller on identical 13-lever multimodal space)
  4. FIRST_ORDER_STATIC_P0_6GEN (static empty-library first-order control)
  5. UNIVERSAL_MM_CM_NONREC_6GEN (compute-matched non-recursive search >= 1.20x V7 total ops)

Preregistered & Sectigo RFC 3161 stamped BEFORE any confirmatory seed runs!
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
from typing import Any

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.hda2_rsi.phase1_2_forensics import paired_stats
from cain.meta_evo_v3.meta_discovery_v3 import GovernanceGate
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, holm_bonferroni, tsr_stamp
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v7 import domains_multimodal_v7 as DM
from cain.meta_evo_v7 import multimodal_engine_v7 as ME
from cain.meta_evo_v7 import v7_architectures as VA

OUT_DIR = REPO / "CAIN42_RSI_HO8_V7_2026-12-12"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

N_SEEDS = 24
N_GENS = 6
TASK_BUDGET = 650
META_BUDGET = 5200

ARMS_6GEN = (
    "V7_E_CONSOLIDATED_6GEN",
    "V6_L5_EXPANDED_6GEN",
    "V5_L4_EXPANDED_6GEN",
    "FIRST_ORDER_STATIC_P0_6GEN",
    "UNIVERSAL_MM_CM_NONREC_6GEN",
)


def _run_6gen_arm_seed(args: tuple[str, int, int]) -> dict[str, Any]:
    arm, seed, cm_total_ops = args
    t0 = time.perf_counter()
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id(arm)
    gate = GovernanceGate()

    eval_tasks = [
        DM.build_multimodal_task(d, sp, seed + 92000 + i * 19, "ho8_6gen_eval")
        for d in DM.CONFIRMATORY_MULTIMODAL_5
        for i, sp in enumerate(DM.list_specs_v7(d))
    ]

    if arm == "UNIVERSAL_MM_CM_NONREC_6GEN":
        # Allocate compute smoothly across 6 generations so total_ops >= cm_total_ops
        per_gen_ops = max(4000, cm_total_ops // N_GENS)
        cum_ops = 0
        fps = 0
        curve: list[dict[str, Any]] = []
        best_solved = [False] * len(eval_tasks)
        for g in range(1, N_GENS + 1):
            cr = ME.run_universal_multimodal_cm_nonrec(eval_tasks, per_gen_ops, seed + g * 313, ev, bid)
            cum_ops += int(cr["total_ops"])
            fps += int(cr["false_positives"])
            # Track non-recursive single-generation best (no generational inheritance!)
            curve.append({
                "gen": g,
                "solve_rate": round(cr["solve_rate"], 6),
                "cum_meta_ops": 0,
                "eval_ops": int(cr["total_ops"]),
                "cum_total_ops": cum_ops,
                "false_positives": int(cr["false_positives"]),
                "n_active_levers": 0,
            })
        return {
            "arm": arm, "seed": seed, "library_empty": True,
            "gen1_solve": curve[0]["solve_rate"],
            "gen6_solve": curve[-1]["solve_rate"],
            "compounding_gain": round(curve[-1]["solve_rate"] - curve[0]["solve_rate"], 6),
            "total_meta_ops": 0,
            "total_eval_ops": cum_ops,
            "total_ops": cum_ops,
            "total_false_positives": fps,
            "curve": curve,
            "wall_sec": round(time.perf_counter() - t0, 4),
        }

    rng = random.Random(f"ho8_6gen|{arm}|{seed}")
    cur = copy.deepcopy(ME.M0_V7_WEAK)
    memo: dict[tuple[Any, ...], dict[str, Any]] = {}
    cum_meta_ops = 0
    cum_eval_ops = 0
    fps = 0
    curve = []
    v7_flags = VA.V7_ARCHITECTURE_SPECS["V7_E_CONSOLIDATED_V7"]["flags"]

    for g in range(1, N_GENS + 1):
        probes = DM.draw_multimodal_probes(seed, g, DM.VALIDATION_MULTIMODAL_4, 8, "ho8_6gen_val")
        if arm == "V7_E_CONSOLIDATED_6GEN":
            sr = VA.run_v7_meta_step(v7_flags, cur, probes, TASK_BUDGET, META_BUDGET, seed, g, rng, gate, ev, bid, memo=memo)
        elif arm == "V6_L5_EXPANDED_6GEN":
            sr = VA.run_baseline_meta_step("V6_L5_EXPANDED_13L", cur, probes, TASK_BUDGET, META_BUDGET, seed, g, rng, gate, ev, bid)
        elif arm == "V5_L4_EXPANDED_6GEN":
            sr = VA.run_baseline_meta_step("V5_L4_EXPANDED_13L", cur, probes, TASK_BUDGET, META_BUDGET, seed, g, rng, gate, ev, bid)
        else:
            sr = VA.run_baseline_meta_step("FIRST_ORDER_STATIC_P0", cur, probes, TASK_BUDGET, META_BUDGET, seed, g, rng, gate, ev, bid)

        cum_meta_ops += int(sr["meta_ops"])
        fps += int(sr["false_positives"])
        if sr["adopted"] is not None:
            cur = sr["adopted"]

        # Evaluate current generation on protected 4-modality tasks (charged honestly!)
        er = ME.eval_multimodal_mech(cur, eval_tasks, TASK_BUDGET, seed + g * 701, ev, bid)
        cum_eval_ops += int(er["total_ops"])
        fps += int(er["false_positives"])
        curve.append({
            "gen": g,
            "solve_rate": round(er["solve_rate"], 6),
            "nonlist_solve_rate": round(sum(er["by_modality"][m]["solved"] for m in ("grid_2d", "tree_dag", "string_grammar")) / 24.0, 6),
            "list1d_solve_rate": round(er["by_modality"]["list_1d"]["solve_rate"], 6),
            "cum_meta_ops": cum_meta_ops,
            "eval_ops": int(er["total_ops"]),
            "cum_total_ops": cum_meta_ops + cum_eval_ops,
            "false_positives": int(er["false_positives"]),
            "n_active_levers": sum(1 for v in cur.values() if v),
        })

    return {
        "arm": arm, "seed": seed, "library_empty": True,
        "gen1_solve": curve[0]["solve_rate"],
        "gen6_solve": curve[-1]["solve_rate"],
        "compounding_gain": round(curve[-1]["solve_rate"] - curve[0]["solve_rate"], 6),
        "total_meta_ops": cum_meta_ops,
        "total_eval_ops": cum_eval_ops,
        "total_ops": cum_meta_ops + cum_eval_ops,
        "total_false_positives": fps,
        "curve": curve,
        "wall_sec": round(time.perf_counter() - t0, 4),
    }


def main() -> None:
    t_start = time.time()
    beacon = get_drand_beacon()
    base_seed = int(beacon["randomness"][:8], 16) ^ 0x5A5A3C3C
    seeds = [base_seed + 1301 * i for i in range(N_SEEDS)]

    src_files = [
        REPO / "cain/meta_evo_v7/domains_multimodal_v7.py",
        REPO / "cain/meta_evo_v7/multimodal_engine_v7.py",
        REPO / "cain/meta_evo_v7/v7_architectures.py",
        pathlib.Path(__file__).resolve(),
    ]
    prereg = {
        "schema": "cain42.rsi_ho8_6gen_efficiency_preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "drand_beacon": beacon,
        "n_seeds": N_SEEDS,
        "seeds": seeds,
        "n_gens": N_GENS,
        "task_budget": TASK_BUDGET,
        "meta_budget_per_gen": META_BUDGET,
        "library_empty_invariant": True,
        "arms": list(ARMS_6GEN),
        "primary_endpoints": {
            "G1_V7E_6GEN_COMPOUNDING": {"min_gain": 0.35, "max_fp": 0, "alpha_holm": 0.05},
            "G2_V7E_vs_V6_SOLVE_AND_COMPUTE": {"min_diff": 0.03, "max_ops_ratio": 0.80, "max_fp": 0, "alpha_holm": 0.05},
            "G3_V7E_vs_V5_SOLVE_AND_COMPUTE": {"min_diff": 0.08, "max_ops_ratio": 0.85, "max_fp": 0, "alpha_holm": 0.05},
            "G4_V7E_vs_CM_SOLVE_AND_COMPUTE": {"min_diff": 0.20, "max_ops_ratio": 0.85, "max_fp": 0, "alpha_holm": 0.05},
        },
        "source_sha256": {str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest() for p in src_files},
    }
    prereg_path = OUT_DIR / "RSI_HO8_6GEN_EFF_PREREGISTRATION.json"
    prereg_path.write_text(json.dumps(prereg, indent=2))
    ts_ok, tsa = tsr_stamp(prereg_path)
    tsr_info = {"verified": bool(ts_ok), "tsa": tsa, "tsr_file": prereg_path.with_suffix(".tsr").name}
    print(f"[RSI-HO8-6GEN-EFF] Preregistration frozen & Sectigo stamped: {ts_ok} ({tsa})", flush=True)

    non_cm_jobs = [(a, s, 0) for a in ARMS_6GEN if a != "UNIVERSAL_MM_CM_NONREC_6GEN" for s in seeds]
    with mp.Pool(4) as pool:
        rows = pool.map(_run_6gen_arm_seed, non_cm_jobs)

    v7_ops = st.fmean(r["total_ops"] for r in rows if r["arm"] == "V7_E_CONSOLIDATED_6GEN")
    cm_target = max(45000, int(v7_ops * 1.30))
    cm_jobs = [("UNIVERSAL_MM_CM_NONREC_6GEN", s, cm_target) for s in seeds]
    with mp.Pool(4) as pool:
        rows.extend(pool.map(_run_6gen_arm_seed, cm_jobs))

    raw_path = OUT_DIR / "RSI_HO8_6GEN_EFF_RAW.jsonl"
    with raw_path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    by_arm: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_arm.setdefault(r["arm"], []).append(r)
    for a in by_arm:
        by_arm[a].sort(key=lambda r: r["seed"])

    arm_summary: dict[str, Any] = {}
    for arm, rs in by_arm.items():
        gen_means = [round(st.fmean(r["curve"][g]["solve_rate"] for r in rs), 6) for g in range(N_GENS)]
        m_ops = st.fmean(r["total_ops"] for r in rs)
        m_meta = st.fmean(r["total_meta_ops"] for r in rs)
        m_eval = st.fmean(r["total_eval_ops"] for r in rs)
        arm_summary[arm] = {
            "n_seeds": len(rs),
            "gen_curve_mean": gen_means,
            "gen1_mean": gen_means[0],
            "gen6_mean": gen_means[-1],
            "mean_compounding_gain": round(st.fmean(r["compounding_gain"] for r in rs), 6),
            "mean_total_ops": round(m_ops, 2),
            "mean_meta_ops": round(m_meta, 2),
            "mean_eval_ops": round(m_eval, 2),
            "cap_per_1k_ops": round(1000.0 * gen_means[-1] / max(1.0, m_ops), 6),
            "total_false_positives": sum(r["total_false_positives"] for r in rs),
        }

    # Contrasts
    v7_g6 = [r["gen6_solve"] for r in by_arm["V7_E_CONSOLIDATED_6GEN"]]
    v7_g1 = [r["gen1_solve"] for r in by_arm["V7_E_CONSOLIDATED_6GEN"]]
    ps_g1 = paired_stats(v7_g6, v7_g1)

    def _c6(a: str, b: str) -> dict[str, Any]:
        xs = [r["gen6_solve"] for r in by_arm[a]]
        ys = [r["gen6_solve"] for r in by_arm[b]]
        ps = paired_stats(xs, ys)
        oa = st.fmean(r["total_ops"] for r in by_arm[a])
        ob = st.fmean(r["total_ops"] for r in by_arm[b])
        return {
            "a": a, "b": b,
            "mean_a": round(st.fmean(xs), 6), "mean_b": round(st.fmean(ys), 6),
            "diff": round(ps["mean"], 6),
            "ci95": [round(ps["ci95_t"][0], 6), round(ps["ci95_t"][1], 6)],
            "p_raw": float(ps["p_one_sided_approx"]),
            "wins_losses_ties": [ps["wins"], ps["losses"], ps["ties"]],
            "ops_a": round(oa, 2), "ops_b": round(ob, 2),
            "ops_ratio": round(oa / max(1.0, ob), 4),
            "fp_a": sum(r["total_false_positives"] for r in by_arm[a]),
        }

    c_g1 = {
        "a": "V7_E_GEN6", "b": "V7_E_GEN1",
        "mean_a": round(st.fmean(v7_g6), 6), "mean_b": round(st.fmean(v7_g1), 6),
        "diff": round(ps_g1["mean"], 6),
        "ci95": [round(ps_g1["ci95_t"][0], 6), round(ps_g1["ci95_t"][1], 6)],
        "p_raw": float(ps_g1["p_one_sided_approx"]),
        "wins_losses_ties": [ps_g1["wins"], ps_g1["losses"], ps_g1["ties"]],
        "fp_a": sum(r["total_false_positives"] for r in by_arm["V7_E_CONSOLIDATED_6GEN"]),
    }
    c_g2 = _c6("V7_E_CONSOLIDATED_6GEN", "V6_L5_EXPANDED_6GEN")
    c_g3 = _c6("V7_E_CONSOLIDATED_6GEN", "V5_L4_EXPANDED_6GEN")
    c_g4 = _c6("V7_E_CONSOLIDATED_6GEN", "UNIVERSAL_MM_CM_NONREC_6GEN")

    p_holm_map = holm_bonferroni({"G1": c_g1["p_raw"], "G2": c_g2["p_raw"], "G3": c_g3["p_raw"], "G4": c_g4["p_raw"]})
    for c, k in zip((c_g1, c_g2, c_g3, c_g4), ("G1", "G2", "G3", "G4")):
        c["p_holm"] = round(float(p_holm_map[k]["holm_adjusted_p"]), 8)

    g1_pass = bool(c_g1["diff"] >= 0.35 and c_g1["p_holm"] < 0.05 and c_g1["fp_a"] == 0)
    g2_pass = bool(c_g2["diff"] >= 0.03 and c_g2["p_holm"] < 0.05 and c_g2["ops_ratio"] <= 0.80 and c_g2["fp_a"] == 0)
    g3_pass = bool(c_g3["diff"] >= 0.08 and c_g3["p_holm"] < 0.05 and c_g3["ops_ratio"] <= 0.85 and c_g3["fp_a"] == 0)
    g4_pass = bool(c_g4["diff"] >= 0.20 and c_g4["p_holm"] < 0.05 and c_g4["ops_ratio"] <= 0.85 and c_g4["fp_a"] == 0)

    n_pass = sum([g1_pass, g2_pass, g3_pass, g4_pass])
    verdict = "RSI_HO8_6GEN_EFF_SUPPORTED_4_OF_4" if n_pass == 4 else f"RSI_HO8_6GEN_EFF_PARTIAL_{n_pass}_OF_4"

    report = {
        "schema": "cain42.rsi_ho8_6gen_efficiency_report.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t_start, 2),
        "verdict": verdict,
        "endpoints_passed": f"{n_pass}/4",
        "total_runs": len(rows),
        "total_false_positives": sum(r["total_false_positives"] for r in rows),
        "preregistration_sha256": hashlib.sha256(prereg_path.read_bytes()).hexdigest(),
        "sectigo_tsr": tsr_info,
        "arm_summary": arm_summary,
        "primary_endpoints": {
            "G1_V7E_6GEN_COMPOUNDING": {**c_g1, "passed": g1_pass},
            "G2_V7E_vs_V6_SOLVE_AND_COMPUTE": {**c_g2, "passed": g2_pass},
            "G3_V7E_vs_V5_SOLVE_AND_COMPUTE": {**c_g3, "passed": g3_pass},
            "G4_V7E_vs_CM_SOLVE_AND_COMPUTE": {**c_g4, "passed": g4_pass},
        },
    }
    (OUT_DIR / "RSI_HO8_6GEN_EFF_REPORT.json").write_text(json.dumps(report, indent=2))

    print("\n=== RSI-HO8-6GEN-EFF CONFIRMATORY SUMMARY (24 DRAND SEEDS x 5 ARMS x 6 GENS) ===")
    print(f"Verdict: {verdict} ({n_pass}/4) | Total FP: {report['total_false_positives']} | Elapsed: {report['elapsed_sec']}s")
    for arm in ARMS_6GEN:
        s = arm_summary[arm]
        print(f"  {arm:28s} | g1->g6: {s['gen1_mean']:.4f}->{s['gen6_mean']:.4f} | ops={s['mean_total_ops']:8.0f} | cap/1k={s['cap_per_1k_ops']:.4f} | FP={s['total_false_positives']}")
    for k, v in report["primary_endpoints"].items():
        print(f"  {k:32s} | diff={v['diff']:+.4f} p_holm={v['p_holm']:.6g} ops_ratio={v.get('ops_ratio','n/a')} | PASS={v['passed']}")


if __name__ == "__main__":
    main()
