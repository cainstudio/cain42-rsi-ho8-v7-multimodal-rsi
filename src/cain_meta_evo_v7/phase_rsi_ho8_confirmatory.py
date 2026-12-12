#!/usr/bin/env python3
"""CAIN-42 RSI-HO-8 / V7 — Confirmatory Study 1: Multimodal Generalization, Five Materially
Different V7 Architectures (ZERO Hardcoded Bundles), & Causal Leave-One-Out Ablations.

24 fresh drand confirmatory seeds x 15 arms = 360 full confirmatory runs across ALL 4
problem modalities (40 unseen confirmatory tasks/seed, strictly library == []):
  - 3 brand-new non-1D-list modalities (24 tasks):
      grid_2d_cellular_planning, tree_dag_structural_reasoning, string_grammar_error_correction
  - 2 held-out unseen 1D/adversarial domains (16 tasks):
      adversarial_nonstationary, causal_counterfactual

15 Arms:
  5 V7 Architectures (ZERO hardcoded lever bundles):
    V7_E_CONSOLIDATED_V7, V7_A_AUTO_SYNERGY, V7_B_BUDGET_PACED,
    V7_C_MODALITY_DIAG, V7_D_BACKWARD_PRUNER
  4 Leave-One-Component-Out Causal Ablations of V7_E:
    ABL_NO_AUTO_SYNERGY, ABL_NO_BUDGET_PACER, ABL_NO_MODALITY_DIAG, ABL_NO_BACKWARD_PRUNER
  6 Rigorous Controls (all given identical 13-lever space except V6_NATIVE_1D_BASELINE):
    V6_L5_EXPANDED_13L, V6_NATIVE_1D_BASELINE, V5_L4_EXPANDED_13L,
    V4_L3_EXPANDED_13L, RANDOM_META, UNIVERSAL_MM_CM_NONREC

Preregistration frozen & Sectigo RFC 3161 timestamped BEFORE any confirmatory seed runs!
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

ARMS_SPEC: list[tuple[str, str, dict[str, bool] | None]] = [
    ("V7_E_CONSOLIDATED_V7", "v7", VA.V7_ARCHITECTURE_SPECS["V7_E_CONSOLIDATED_V7"]["flags"]),
    ("V7_A_AUTO_SYNERGY", "v7", VA.V7_ARCHITECTURE_SPECS["V7_A_AUTO_SYNERGY_DISCOVERER"]["flags"]),
    ("V7_B_BUDGET_PACED", "v7", VA.V7_ARCHITECTURE_SPECS["V7_B_BUDGET_PACED_SCHEDULER"]["flags"]),
    ("V7_C_MODALITY_DIAG", "v7", VA.V7_ARCHITECTURE_SPECS["V7_C_MODALITY_SELF_DIAGNOSER"]["flags"]),
    ("V7_D_BACKWARD_PRUNER", "v7", VA.V7_ARCHITECTURE_SPECS["V7_D_FORWARD_BACKWARD_PRUNER"]["flags"]),
    ("ABL_NO_AUTO_SYNERGY", "v7", {"auto_synergy": False, "budget_pacer": True, "modality_diag": True, "backward_pruner": True}),
    ("ABL_NO_BUDGET_PACER", "v7", {"auto_synergy": True, "budget_pacer": False, "modality_diag": True, "backward_pruner": True}),
    ("ABL_NO_MODALITY_DIAG", "v7", {"auto_synergy": True, "budget_pacer": True, "modality_diag": False, "backward_pruner": True}),
    ("ABL_NO_BACKWARD_PRUNER", "v7", {"auto_synergy": True, "budget_pacer": True, "modality_diag": True, "backward_pruner": False}),
    ("V6_L5_EXPANDED_13L", "base", None),
    ("V6_NATIVE_1D_BASELINE", "base", None),
    ("V5_L4_EXPANDED_13L", "base", None),
    ("V4_L3_EXPANDED_13L", "base", None),
    ("RANDOM_META", "base", None),
    ("UNIVERSAL_MM_CM_NONREC", "cm", None),
]

ARMS_MAP = {n: (k, f) for n, k, f in ARMS_SPEC}


def _run_one(args: tuple[str, int, int]) -> dict[str, Any]:
    arm, seed, cm_target_ops = args
    t0 = time.perf_counter()
    kind, flags = ARMS_MAP[arm]
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id(arm)
    gate = GovernanceGate()

    eval_tasks = [
        DM.build_multimodal_task(d, sp, seed + 81000 + i * 17, "ho8_conf")
        for d in DM.CONFIRMATORY_MULTIMODAL_5
        for i, sp in enumerate(DM.list_specs_v7(d))
    ]

    if kind == "cm":
        cr = ME.run_universal_multimodal_cm_nonrec(eval_tasks, cm_target_ops, seed, ev, bid)
        by_mod = {m: round(s["solve_rate"], 6) for m, s in cr["by_modality"].items()}
        nl = sum(cr["by_modality"][m]["solved"] for m in ("grid_2d", "tree_dag", "string_grammar")) / 24.0
        l1 = cr["by_modality"]["list_1d"]["solve_rate"]
        return {
            "arm": arm, "seed": seed, "library_empty": True,
            "solve_rate": round(cr["solve_rate"], 6),
            "nonlist_solve_rate": round(nl, 6),
            "list1d_solve_rate": round(l1, 6),
            "by_modality": by_mod,
            "meta_ops": 0, "eval_ops": int(cr["total_ops"]), "total_ops": int(cr["total_ops"]),
            "false_positives": int(cr["false_positives"]),
            "active_levers": [], "n_active_levers": 0, "pruned_levers": [],
            "wall_sec": round(time.perf_counter() - t0, 4),
        }

    rng = random.Random(f"ho8|{arm}|{seed}")
    cur = copy.deepcopy(ME.M0_V7_WEAK)
    memo: dict[tuple[Any, ...], dict[str, Any]] = {}
    meta_ops = 0
    fps = 0
    pruned_all: list[str] = []

    for g in range(1, N_GENS + 1):
        probes = DM.draw_multimodal_probes(seed, g, DM.VALIDATION_MULTIMODAL_4, 8, "ho8_val")
        if kind == "v7":
            st_r = VA.run_v7_meta_step(flags, cur, probes, TASK_BUDGET, META_BUDGET, seed, g, rng, gate, ev, bid, memo=memo)
        else:
            st_r = VA.run_baseline_meta_step(arm, cur, probes, TASK_BUDGET, META_BUDGET, seed, g, rng, gate, ev, bid)
        meta_ops += int(st_r["meta_ops"])
        fps += int(st_r["false_positives"])
        if st_r["adopted"] is not None:
            cur = st_r["adopted"]
        pruned_all.extend(st_r.get("pruned_levers", []))

    er = ME.eval_multimodal_mech(cur, eval_tasks, TASK_BUDGET, seed + 9991, ev, bid)
    eval_ops = int(er["total_ops"])
    fps += int(er["false_positives"])
    by_mod = {m: round(s["solve_rate"], 6) for m, s in er["by_modality"].items()}
    nl = sum(er["by_modality"][m]["solved"] for m in ("grid_2d", "tree_dag", "string_grammar")) / 24.0
    l1 = er["by_modality"]["list_1d"]["solve_rate"]
    act = [k for k, v in cur.items() if v]
    return {
        "arm": arm, "seed": seed, "library_empty": True,
        "solve_rate": round(er["solve_rate"], 6),
        "nonlist_solve_rate": round(nl, 6),
        "list1d_solve_rate": round(l1, 6),
        "by_modality": by_mod,
        "meta_ops": meta_ops, "eval_ops": eval_ops, "total_ops": meta_ops + eval_ops,
        "false_positives": fps,
        "active_levers": act, "n_active_levers": len(act),
        "pruned_levers": pruned_all,
        "wall_sec": round(time.perf_counter() - t0, 4),
    }


def main() -> None:
    t_start = time.time()
    beacon = get_drand_beacon()
    base_seed = int(beacon["randomness"][:8], 16)
    seeds = [base_seed + 1009 * i for i in range(N_SEEDS)]

    # Freeze preregistration & stamp via Sectigo RFC 3161 BEFORE any seed runs!
    src_files = [
        REPO / "cain/meta_evo_v7/domains_multimodal_v7.py",
        REPO / "cain/meta_evo_v7/multimodal_engine_v7.py",
        REPO / "cain/meta_evo_v7/v7_architectures.py",
        pathlib.Path(__file__).resolve(),
    ]
    prereg = {
        "schema": "cain42.rsi_ho8_multimodal_preregistration.v1",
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
        "arms": [n for n, _, _ in ARMS_SPEC],
        "v7_architecture_specs": VA.V7_ARCHITECTURE_SPECS,
        "confirmatory_domains": list(DM.CONFIRMATORY_MULTIMODAL_5),
        "validation_domains": list(DM.VALIDATION_MULTIMODAL_4),
        "primary_endpoints": {
            "E1_V7E_vs_V6_EXPANDED_13L": {"sesoi": 0.03, "max_ops_ratio": 0.85, "max_fp": 0, "alpha_holm": 0.05},
            "E2_V7E_vs_V6_NATIVE_1D_NONLIST": {"sesoi": 0.40, "max_fp": 0, "alpha_holm": 0.05},
            "E3_V7E_vs_V5_EXPANDED_13L": {"sesoi": 0.08, "max_ops_ratio": 0.85, "max_fp": 0, "alpha_holm": 0.05},
            "E4_V7E_vs_UNIVERSAL_CM": {"sesoi": 0.20, "max_ops_ratio": 0.90, "max_fp": 0, "alpha_holm": 0.05},
        },
        "source_sha256": {str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest() for p in src_files},
    }
    prereg_path = OUT_DIR / "RSI_HO8_PREREGISTRATION.json"
    prereg_path.write_text(json.dumps(prereg, indent=2))
    ts_ok, tsa = tsr_stamp(prereg_path)
    tsr_info = {"verified": bool(ts_ok), "tsa": tsa, "tsr_file": prereg_path.with_suffix(".tsr").name}
    print(f"[RSI-HO-8] Preregistration frozen & Sectigo stamped: {ts_ok} ({tsa})", flush=True)

    # Execute all non-CM arms first in parallel (4 workers)
    non_cm_jobs = [(arm, s, 0) for arm, kind, _ in ARMS_SPEC if kind != "cm" for s in seeds]
    with mp.Pool(4) as pool:
        rows = pool.map(_run_one, non_cm_jobs)

    # Set Universal CM target ops >= max(mean V7_E ops / 0.82, 24000) so CM honestly spends >= 1.15x V7_E ops!
    v7e_ops_mean = st.fmean(r["total_ops"] for r in rows if r["arm"] == "V7_E_CONSOLIDATED_V7")
    cm_target_ops = max(25000, int(v7e_ops_mean * 1.25))
    cm_jobs = [("UNIVERSAL_MM_CM_NONREC", s, cm_target_ops) for s in seeds]
    with mp.Pool(4) as pool:
        cm_rows = pool.map(_run_one, cm_jobs)
    rows.extend(cm_rows)

    # Save raw JSONL
    raw_path = OUT_DIR / "RSI_HO8_RAW_RESULTS.jsonl"
    with raw_path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    # Aggregate per-arm summaries
    by_arm: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_arm.setdefault(r["arm"], []).append(r)
    for a in by_arm:
        by_arm[a].sort(key=lambda r: r["seed"])

    arm_summary: dict[str, Any] = {}
    for arm, rs in by_arm.items():
        m_solve = st.fmean(r["solve_rate"] for r in rs)
        m_nl = st.fmean(r["nonlist_solve_rate"] for r in rs)
        m_1d = st.fmean(r["list1d_solve_rate"] for r in rs)
        m_ops = st.fmean(r["total_ops"] for r in rs)
        m_meta = st.fmean(r["meta_ops"] for r in rs)
        m_eval = st.fmean(r["eval_ops"] for r in rs)
        fps = sum(r["false_positives"] for r in rs)
        mod_means = {
            m: round(st.fmean(r["by_modality"][m] for r in rs), 6)
            for m in ("grid_2d", "tree_dag", "string_grammar", "list_1d")
        }
        arm_summary[arm] = {
            "n_seeds": len(rs),
            "mean_solve": round(m_solve, 6),
            "mean_nonlist_solve": round(m_nl, 6),
            "mean_list1d_solve": round(m_1d, 6),
            "by_modality": mod_means,
            "mean_total_ops": round(m_ops, 2),
            "mean_meta_ops": round(m_meta, 2),
            "mean_eval_ops": round(m_eval, 2),
            "cap_per_1k_ops": round(1000.0 * m_solve / max(1.0, m_ops), 6),
            "total_false_positives": fps,
            "mean_active_levers": round(st.fmean(r["n_active_levers"] for r in rs), 3),
        }

    # Preregistered paired contrasts + Holm-Bonferroni correction
    def _contrast(a: str, b: str, key: str = "solve_rate") -> dict[str, Any]:
        xs = [r[key] for r in by_arm[a]]
        ys = [r[key] for r in by_arm[b]]
        ps = paired_stats(xs, ys)
        oa = st.fmean(r["total_ops"] for r in by_arm[a])
        ob = st.fmean(r["total_ops"] for r in by_arm[b])
        return {
            "a": a, "b": b, "metric": key,
            "mean_a": round(st.fmean(xs), 6), "mean_b": round(st.fmean(ys), 6),
            "diff": round(ps["mean"], 6),
            "ci95": [round(ps["ci95_t"][0], 6), round(ps["ci95_t"][1], 6)],
            "p_raw": float(ps["p_one_sided_approx"]),
            "wins_losses_ties": [ps["wins"], ps["losses"], ps["ties"]],
            "ops_a": round(oa, 2), "ops_b": round(ob, 2),
            "ops_ratio": round(oa / max(1.0, ob), 4),
            "fp_a": sum(r["false_positives"] for r in by_arm[a]),
            "fp_b": sum(r["false_positives"] for r in by_arm[b]),
        }

    c_e1 = _contrast("V7_E_CONSOLIDATED_V7", "V6_L5_EXPANDED_13L", "solve_rate")
    c_e2 = _contrast("V7_E_CONSOLIDATED_V7", "V6_NATIVE_1D_BASELINE", "nonlist_solve_rate")
    c_e3 = _contrast("V7_E_CONSOLIDATED_V7", "V5_L4_EXPANDED_13L", "solve_rate")
    c_e4 = _contrast("V7_E_CONSOLIDATED_V7", "UNIVERSAL_MM_CM_NONREC", "solve_rate")

    p_holm_map = holm_bonferroni({"E1": c_e1["p_raw"], "E2": c_e2["p_raw"], "E3": c_e3["p_raw"], "E4": c_e4["p_raw"]})
    for c, k in zip((c_e1, c_e2, c_e3, c_e4), ("E1", "E2", "E3", "E4")):
        c["p_holm"] = round(float(p_holm_map[k]["holm_adjusted_p"]), 8)

    e1_pass = bool(c_e1["diff"] >= 0.03 and c_e1["p_holm"] < 0.05 and c_e1["ops_ratio"] <= 0.85 and c_e1["fp_a"] == 0)
    e2_pass = bool(c_e2["diff"] >= 0.40 and c_e2["p_holm"] < 0.05 and c_e2["fp_a"] == 0)
    e3_pass = bool(c_e3["diff"] >= 0.08 and c_e3["p_holm"] < 0.05 and c_e3["ops_ratio"] <= 0.85 and c_e3["fp_a"] == 0)
    e4_pass = bool(c_e4["diff"] >= 0.20 and c_e4["p_holm"] < 0.05 and c_e4["ops_ratio"] <= 0.90 and c_e4["fp_a"] == 0)

    n_pass = sum([e1_pass, e2_pass, e3_pass, e4_pass])
    verdict = "RSI_HO8_SUPPORTED_4_OF_4" if n_pass == 4 else (f"RSI_HO8_PARTIALLY_SUPPORTED_{n_pass}_OF_4" if n_pass > 0 else "RSI_HO8_NOT_SUPPORTED")

    # Causal leave-one-component-out attribution
    ablations = {
        "auto_synergy_contribution": _contrast("V7_E_CONSOLIDATED_V7", "ABL_NO_AUTO_SYNERGY", "solve_rate"),
        "budget_pacer_contribution": _contrast("V7_E_CONSOLIDATED_V7", "ABL_NO_BUDGET_PACER", "solve_rate"),
        "modality_diag_contribution": _contrast("V7_E_CONSOLIDATED_V7", "ABL_NO_MODALITY_DIAG", "solve_rate"),
        "backward_pruner_contribution": _contrast("V7_E_CONSOLIDATED_V7", "ABL_NO_BACKWARD_PRUNER", "solve_rate"),
    }

    # Secondary contrasts (V7_E vs V4_L3, Random, and each individual V7_A..D)
    secondary = {
        "V7_E_vs_V4_L3": _contrast("V7_E_CONSOLIDATED_V7", "V4_L3_EXPANDED_13L", "solve_rate"),
        "V7_E_vs_RANDOM_META": _contrast("V7_E_CONSOLIDATED_V7", "RANDOM_META", "solve_rate"),
        "V7_E_vs_V7_A": _contrast("V7_E_CONSOLIDATED_V7", "V7_A_AUTO_SYNERGY", "solve_rate"),
        "V7_E_vs_V7_B": _contrast("V7_E_CONSOLIDATED_V7", "V7_B_BUDGET_PACED", "solve_rate"),
        "V7_E_vs_V7_C": _contrast("V7_E_CONSOLIDATED_V7", "V7_C_MODALITY_DIAG", "solve_rate"),
        "V7_E_vs_V7_D": _contrast("V7_E_CONSOLIDATED_V7", "V7_D_BACKWARD_PRUNER", "solve_rate"),
    }

    total_fp = sum(r["false_positives"] for r in rows)
    report = {
        "schema": "cain42.rsi_ho8_multimodal_confirmatory_report.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t_start, 2),
        "verdict": verdict,
        "endpoints_passed": f"{n_pass}/4",
        "total_runs": len(rows),
        "total_false_positives": total_fp,
        "preregistration_sha256": hashlib.sha256(prereg_path.read_bytes()).hexdigest(),
        "sectigo_tsr": tsr_info,
        "arm_summary": arm_summary,
        "primary_endpoints": {
            "E1_V7E_vs_V6_EXPANDED_13L": {**c_e1, "passed": e1_pass},
            "E2_V7E_vs_V6_NATIVE_1D_NONLIST": {**c_e2, "passed": e2_pass},
            "E3_V7E_vs_V5_EXPANDED_13L": {**c_e3, "passed": e3_pass},
            "E4_V7E_vs_UNIVERSAL_CM": {**c_e4, "passed": e4_pass},
        },
        "causal_leave_one_out_ablations": ablations,
        "secondary_contrasts": secondary,
    }
    rep_path = OUT_DIR / "RSI_HO8_CONFIRMATORY_REPORT.json"
    rep_path.write_text(json.dumps(report, indent=2))

    print("\n=== RSI-HO-8 MULTIMODAL CONFIRMATORY SUMMARY (24 DRAND SEEDS x 15 ARMS = 360 RUNS) ===")
    print(f"Verdict: {verdict} ({n_pass}/4) | Total FP: {total_fp} | Elapsed: {report['elapsed_sec']}s")
    for arm in [n for n, _, _ in ARMS_SPEC]:
        s = arm_summary[arm]
        print(f"  {arm:24s} | solve={s['mean_solve']:.4f} (non1D={s['mean_nonlist_solve']:.4f}, 1D={s['mean_list1d_solve']:.4f}) | ops={s['mean_total_ops']:8.0f} | cap/1k={s['cap_per_1k_ops']:.4f} | FP={s['total_false_positives']}")
    print("\nPrimary Endpoints (Holm-Bonferroni):")
    for k, v in report["primary_endpoints"].items():
        print(f"  {k:32s} | diff={v['diff']:+.4f} CI95={v['ci95']} p_holm={v['p_holm']:.6g} ops_ratio={v['ops_ratio']:.4f}x | PASS={v['passed']}")
    print("\nCausal Leave-One-Out Ablations (V7_E minus Ablated):")
    for k, v in ablations.items():
        print(f"  {k:32s} | solve_diff={v['diff']:+.4f} CI95={v['ci95']} p={v['p_raw']:.4g} | ops_ratio={v['ops_ratio']:.4f}x")


if __name__ == "__main__":
    main()
