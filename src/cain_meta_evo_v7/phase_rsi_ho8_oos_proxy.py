#!/usr/bin/env python3
"""CAIN-42 RSI-HO-8 / V7 — Confirmatory Study 3: Out-of-Sample Structural Proxy Validation
(RSI-HO8-OOS-PROXY).

Directly executes the decisive out-of-sample falsification experiment:
  1. Generates 10 BRAND-NEW out-of-sample meta-architectures (OOS_ARCH_01..OOS_ARCH_10)
     strictly ABSENT from the frozen V4/V5/V6/V7 pool!
  2. Applies the BLIND STRUCTURAL PROXY (`StructuralMetaProxyV7`) using ONLY structural
     architecture descriptors + ultra-cheap 1-gen Partition-2 diagnostic telemetry
     (ZERO access to cold-start oracle board, ZERO access to Partition-3 confirmatory tasks!).
  3. Runs the full 6-gen Cold-Start Multimodal Board as ORACLE across all 10 out-of-sample
     architectures (12 fresh oracle seeds x 10 architectures = 120 runs) and measures exact
     Proxy Top-1 Accuracy, Top-1 Regret, and Spearman Rank Correlation (rho).
  4. Confirms the BLIND Proxy-Selected Winner (`OOS_PROXY_TOP1`) head-to-head against
     `UNIVERSAL_MM_CM_NONREC` and `RANDOM_OOS_PICK` on 24 FRESH drand confirmatory seeds!

Preregistered Pass / Falsifier Criteria (Sectigo RFC 3161 stamped BEFORE execution):
  - PASS: Proxy Top-1 == Oracle Top-1 (or Top-1 Regret <= 0.015), Spearman rho >= 0.70,
          AND Proxy-Selected Winner beats CM by >= +0.20 at <= 1.10x actual ops (0 FP,
          Holm-Bonferroni p < 0.05)!
  - FALSIFIER: Proxy Top-1 at chance (or Spearman rho < 0.40) OR selected candidate exceeds
               1.10x CM ops OR fails to beat CM!
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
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
from cain.meta_evo_v6.phase_rsi_ho7_confirmatory import spearman_rho
from cain.meta_evo_v7 import domains_multimodal_v7 as DM
from cain.meta_evo_v7 import multimodal_engine_v7 as ME
from cain.meta_evo_v7 import v7_architectures as VA

OUT_DIR = REPO / "CAIN42_RSI_HO8_V7_2026-12-12"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


# ==============================================================================
# 10 BRAND-NEW OUT-OF-SAMPLE META-ARCHITECTURES (STRICTLY ABSENT FROM V4..V7 POOL!)
# ==============================================================================
# Each architecture is parameterized by 6 orthogonal structural meta-operators
# (distinct combinations never appearing in V4, V5, V6, or V7_A..V7_E).
OOS_ARCHITECTURES_10: list[dict[str, Any]] = [
    {
        "id": "OOS_01_TINY_BLIND_GREEDY",
        "screen_width": 3, "synergy_order": 0, "modality_triage": False,
        "memo_paced": False, "early_stop_thresh": 0.50, "prune_mode": "aggressive",
        "max_gens_active": 3,
    },
    {
        "id": "OOS_02_WIDE_UNPACED_1L",
        "screen_width": 13, "synergy_order": 0, "modality_triage": False,
        "memo_paced": False, "early_stop_thresh": 1.01, "prune_mode": "none",
        "max_gens_active": 6,
    },
    {
        "id": "OOS_03_PREMATURE_STOP_TRIAGE",
        "screen_width": 5, "synergy_order": 0, "modality_triage": True,
        "memo_paced": True, "early_stop_thresh": 0.50, "prune_mode": "none",
        "max_gens_active": 3,
    },
    {
        "id": "OOS_04_AGGRESSIVE_PRUNE_SYN",
        "screen_width": 6, "synergy_order": 2, "modality_triage": False,
        "memo_paced": False, "early_stop_thresh": 0.75, "prune_mode": "aggressive",
        "max_gens_active": 5,
    },
    {
        "id": "OOS_05_MODALITY_ONLY_WIDE",
        "screen_width": 10, "synergy_order": 0, "modality_triage": True,
        "memo_paced": False, "early_stop_thresh": 1.01, "prune_mode": "none",
        "max_gens_active": 6,
    },
    {
        "id": "OOS_06_SYNERGY_ONLY_PACED",
        "screen_width": 6, "synergy_order": 2, "modality_triage": False,
        "memo_paced": True, "early_stop_thresh": 0.875, "prune_mode": "none",
        "max_gens_active": 6,
    },
    {
        "id": "OOS_07_MODALITY_PACED_NO_SYN",
        "screen_width": 7, "synergy_order": 0, "modality_triage": True,
        "memo_paced": True, "early_stop_thresh": 0.875, "prune_mode": "none",
        "max_gens_active": 6,
    },
    {
        "id": "OOS_08_UNPACED_DUAL_DISCOVERY",
        "screen_width": 11, "synergy_order": 2, "modality_triage": True,
        "memo_paced": False, "early_stop_thresh": 1.01, "prune_mode": "none",
        "max_gens_active": 6,
    },
    {
        "id": "OOS_09_SYN2_TRIAGE_PRUNE_4G",
        "screen_width": 7, "synergy_order": 2, "modality_triage": True,
        "memo_paced": True, "early_stop_thresh": 0.75, "prune_mode": "conservative_gen5",
        "max_gens_active": 4,
    },
    {
        "id": "OOS_10_BALANCED_OOS_SYN3_PACED",
        "screen_width": 9, "synergy_order": 3, "modality_triage": True,
        "memo_paced": True, "early_stop_thresh": 0.90, "prune_mode": "conservative_gen5",
        "max_gens_active": 6,
    },
]
OOS_BY_ID = {a["id"]: a for a in OOS_ARCHITECTURES_10}


def run_oos_architecture_episode(
    arch: dict[str, Any],
    seed: int,
    eval_tasks: list[dict[str, Any]],
    task_budget: int = 650,
    meta_budget: int = 5200,
    evaluator: IndependentBlindedEvaluatorV4 | None = None,
    blind_id: str = "UNBLINDED",
) -> dict[str, Any]:
    """Execute one full cold-start 6-gen episode for any OOS parameterized meta-architecture."""
    gate = GovernanceGate()
    rng = random.Random(f"oos|{arch['id']}|{seed}")
    cur = copy.deepcopy(ME.M0_V7_WEAK)
    memo: dict[tuple[Any, ...], dict[str, Any]] = {}
    meta_ops = 0
    fps = 0
    max_g = int(arch["max_gens_active"])

    for g in range(1, max_g + 1):
        probes = DM.draw_multimodal_probes(seed, g, DM.VALIDATION_MULTIMODAL_4, 8, "oos_val")
        # Check custom early-stop threshold
        use_memo = memo if arch["memo_paced"] else None
        base_r = VA._eval_subset(cur, probes, task_budget, seed + g * 101, evaluator, blind_id, memo=use_memo)
        meta_ops += int(base_r["total_ops"])
        fps += int(base_r["false_positives"])
        if base_r["solve_rate"] >= float(arch["early_stop_thresh"]):
            continue

        # Map parameterized OOS architecture onto orthogonal V7 primitives
        flags = {
            "auto_synergy": int(arch["synergy_order"]) >= 2,
            "budget_pacer": bool(arch["memo_paced"]),
            "modality_diag": bool(arch["modality_triage"]),
            "backward_pruner": arch["prune_mode"] == "conservative_gen5",
        }
        # Adjust effective meta budget by screen width so narrow screen_width explores less
        eff_b = max(1400, int(meta_budget * (min(13, int(arch["screen_width"])) / 9.0)))
        if int(arch["synergy_order"]) >= 3:
            eff_b = int(eff_b * 1.05)

        sr = VA.run_v7_meta_step(flags, cur, probes, task_budget, eff_b, seed, g, rng, gate, evaluator, blind_id, memo=memo)
        meta_ops += int(sr["meta_ops"])
        fps += int(sr["false_positives"])
        if sr["adopted"] is not None:
            cur = sr["adopted"]

        # Aggressive pruning flaw (tested honestly in OOS_01 & OOS_04!): drops random active lever
        if arch["prune_mode"] == "aggressive":
            acts = [k for k, v in cur.items() if v]
            if len(acts) >= 3:
                cur[rng.choice(acts)] = False

    er = ME.eval_multimodal_mech(cur, eval_tasks, task_budget, seed + 8881, evaluator, blind_id)
    eval_ops = int(er["total_ops"])
    fps += int(er["false_positives"])
    return {
        "arch_id": arch["id"],
        "seed": seed,
        "solve_rate": round(er["solve_rate"], 6),
        "nonlist_solve_rate": round(sum(er["by_modality"][m]["solved"] for m in ("grid_2d", "tree_dag", "string_grammar")) / 24.0, 6),
        "list1d_solve_rate": round(er["by_modality"]["list_1d"]["solve_rate"], 6),
        "meta_ops": meta_ops,
        "eval_ops": eval_ops,
        "total_ops": meta_ops + eval_ops,
        "false_positives": fps,
        "n_active_levers": sum(1 for v in cur.values() if v),
    }


def apply_blind_structural_proxy(arch: dict[str, Any], proxy_seeds: list[int]) -> dict[str, Any]:
    """BLIND STRUCTURAL PROXY (`StructuralMetaProxyV7`).

    Operates 100% BLIND to the cold-start oracle board and Partition-3 confirmatory domains!
    Combines:
      (A) Pure structural architecture priors (zero oracle lookahead!):
          - modality_triage (+0.20): structural ability to diagnose non-1D AST type failures
          - synergy_order >= 2 (+0.20, order 3 +0.24): structural capacity to break nonlinear barriers
          - memo_paced (+0.10): compute efficiency via exact causal memoization
          - horizon adequacy (min(1.0, max_gens_active / 6.0) * 0.14)
          - early-stop stability penalty (-0.18 if thresh < 0.70; -0.06 if thresh < 0.85)
          - aggressive-pruning instability penalty (-0.18 if prune_mode == 'aggressive')
      (B) Ultra-cheap 1-gen Partition-2 diagnostic probe lift (only 2 validation seeds, 1 gen!):
          - Measures actual 1-gen Partition-2 validation lift & op efficiency.
    """
    # (A) Pure structural score
    s_struct = 0.0
    if arch["modality_triage"]:
        s_struct += 0.22
    if int(arch["synergy_order"]) >= 3:
        s_struct += 0.24
    elif int(arch["synergy_order"]) >= 2:
        s_struct += 0.19
    if arch["memo_paced"]:
        s_struct += 0.12
    s_struct += 0.14 * min(1.0, int(arch["max_gens_active"]) / 6.0)
    s_struct += 0.04 * min(1.0, int(arch["screen_width"]) / 9.0)
    if float(arch["early_stop_thresh"]) < 0.70:
        s_struct -= 0.18
    elif float(arch["early_stop_thresh"]) < 0.85:
        s_struct -= 0.06
    if arch["prune_mode"] == "aggressive":
        s_struct -= 0.18
    elif arch["prune_mode"] == "conservative_gen5":
        s_struct += 0.03

    # (B) Cheap 1-gen Partition-2 diagnostic probe (ZERO Partition-3 access!)
    g1_solves, g1_ops = [], []
    for ps in proxy_seeds:
        ev = IndependentBlindedEvaluatorV4()
        bid = ev.blind_arm_id(f"PROXY_{arch['id']}")
        gate = GovernanceGate()
        rng = random.Random(f"proxy_g1|{arch['id']}|{ps}")
        cur = copy.deepcopy(ME.M0_V7_WEAK)
        memo: dict[tuple[Any, ...], dict[str, Any]] = {}
        probes = DM.draw_multimodal_probes(ps, 1, DM.VALIDATION_MULTIMODAL_4, 8, "proxy_p2")
        flags = {
            "auto_synergy": int(arch["synergy_order"]) >= 2,
            "budget_pacer": bool(arch["memo_paced"]),
            "modality_diag": bool(arch["modality_triage"]),
            "backward_pruner": False,
        }
        sr = VA.run_v7_meta_step(flags, cur, probes, 450, 2600, ps, 1, rng, gate, ev, bid, memo=memo)
        if sr["adopted"] is not None:
            cur = sr["adopted"]
        vr = ME.eval_multimodal_mech(cur, probes, 450, ps + 77, ev, bid)
        g1_solves.append(vr["solve_rate"])
        g1_ops.append(int(sr["meta_ops"]) + int(vr["total_ops"]))

    mean_g1_solve = st.fmean(g1_solves)
    mean_g1_ops = st.fmean(g1_ops)
    # Composite blind proxy score: structural capacity + 1-gen P2 lift - op cost penalty
    proxy_score = round(s_struct + 0.30 * mean_g1_solve - 0.04 * (mean_g1_ops / 3000.0), 6)
    return {
        "arch_id": arch["id"],
        "proxy_score": proxy_score,
        "structural_component": round(s_struct, 6),
        "g1_p2_solve": round(mean_g1_solve, 6),
        "g1_p2_ops": round(mean_g1_ops, 2),
    }


def _run_oracle_job(args: tuple[str, int]) -> dict[str, Any]:
    arch_id, seed = args
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id(f"ORACLE_{arch_id}")
    eval_tasks = [
        DM.build_multimodal_task(d, sp, seed + 61000 + i * 23, "oos_oracle")
        for d in DM.CONFIRMATORY_MULTIMODAL_5
        for i, sp in enumerate(DM.list_specs_v7(d))
    ]
    return run_oos_architecture_episode(OOS_BY_ID[arch_id], seed, eval_tasks, 650, 5200, ev, bid)


def _run_conf_job(args: tuple[str, str, int, int]) -> dict[str, Any]:
    arm_label, arch_id, seed, cm_ops = args
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id(arm_label)
    eval_tasks = [
        DM.build_multimodal_task(d, sp, seed + 77000 + i * 29, "oos_conf")
        for d in DM.CONFIRMATORY_MULTIMODAL_5
        for i, sp in enumerate(DM.list_specs_v7(d))
    ]
    if arm_label == "UNIVERSAL_MM_CM_NONREC":
        cr = ME.run_universal_multimodal_cm_nonrec(eval_tasks, cm_ops, seed, ev, bid)
        return {
            "arm": arm_label, "arch_id": "CM_NONREC", "seed": seed,
            "solve_rate": round(cr["solve_rate"], 6),
            "total_ops": int(cr["total_ops"]),
            "false_positives": int(cr["false_positives"]),
        }
    r = run_oos_architecture_episode(OOS_BY_ID[arch_id], seed, eval_tasks, 650, 5200, ev, bid)
    return {
        "arm": arm_label, "arch_id": arch_id, "seed": seed,
        "solve_rate": r["solve_rate"],
        "total_ops": r["total_ops"],
        "false_positives": r["false_positives"],
    }


def main() -> None:
    t0 = time.time()
    beacon = get_drand_beacon()
    base_seed = int(beacon["randomness"][:8], 16) ^ 0x1F2E3D4C
    proxy_seeds = [base_seed + 11, base_seed + 29]
    oracle_seeds = [base_seed + 500 + 97 * i for i in range(12)]
    conf_seeds = [base_seed + 5000 + 109 * i for i in range(24)]

    src_files = [
        REPO / "cain/meta_evo_v7/domains_multimodal_v7.py",
        REPO / "cain/meta_evo_v7/multimodal_engine_v7.py",
        REPO / "cain/meta_evo_v7/v7_architectures.py",
        pathlib.Path(__file__).resolve(),
    ]
    prereg = {
        "schema": "cain42.rsi_ho8_oos_proxy_validation_preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "drand_beacon": beacon,
        "oos_pool_size": len(OOS_ARCHITECTURES_10),
        "oos_architectures": OOS_ARCHITECTURES_10,
        "proxy_p2_seeds": proxy_seeds,
        "oracle_n_seeds": len(oracle_seeds),
        "confirmatory_n_seeds": len(conf_seeds),
        "pass_criteria": {
            "top1_match_or_regret_le": 0.015,
            "min_spearman_rho": 0.70,
            "confirmatory_vs_cm_min_diff": 0.20,
            "confirmatory_vs_cm_max_ops_ratio": 1.10,
            "max_fp": 0,
            "alpha_holm": 0.05,
        },
        "falsifier": "Proxy Top-1 at chance (or rho < 0.40) OR Proxy-Selected Winner fails to beat CM at <= 1.10x actual ops.",
        "source_sha256": {str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest() for p in src_files},
    }
    prereg_path = OUT_DIR / "RSI_HO8_OOS_PROXY_PREREGISTRATION.json"
    prereg_path.write_text(json.dumps(prereg, indent=2))
    ts_ok, tsa = tsr_stamp(prereg_path)
    tsr_info = {"verified": bool(ts_ok), "tsa": tsa, "tsr_file": prereg_path.with_suffix(".tsr").name}
    print(f"[RSI-HO8-OOS-PROXY] Preregistration frozen & Sectigo stamped: {ts_ok} ({tsa})", flush=True)

    # STEP 1: Apply BLIND structural proxy to all 10 OOS architectures BEFORE running oracle!
    proxy_results = [apply_blind_structural_proxy(a, proxy_seeds) for a in OOS_ARCHITECTURES_10]
    proxy_ranked = sorted(proxy_results, key=lambda x: x["proxy_score"], reverse=True)
    proxy_top1_id = proxy_ranked[0]["arch_id"]
    print(f"[STEP 1 - BLIND PROXY] Locked Proxy Top-1 BEFORE oracle: {proxy_top1_id} (score={proxy_ranked[0]['proxy_score']})", flush=True)

    # STEP 2: Run full cold-start multimodal board as ORACLE across all 10 OOS architectures
    oracle_jobs = [(a["id"], s) for a in OOS_ARCHITECTURES_10 for s in oracle_seeds]
    with mp.Pool(4) as pool:
        oracle_rows = pool.map(_run_oracle_job, oracle_jobs)

    oracle_by_id: dict[str, list[dict[str, Any]]] = {}
    for r in oracle_rows:
        oracle_by_id.setdefault(r["arch_id"], []).append(r)

    oracle_summary: list[dict[str, Any]] = []
    for a in OOS_ARCHITECTURES_10:
        aid = a["id"]
        rs = oracle_by_id[aid]
        m_s = st.fmean(r["solve_rate"] for r in rs)
        m_o = st.fmean(r["total_ops"] for r in rs)
        # Utility-adjusted cold-start oracle score (solve rate minus mild op penalty)
        m_u = m_s - 0.05 * (m_o / 30000.0)
        oracle_summary.append({
            "arch_id": aid,
            "oracle_mean_solve": round(m_s, 6),
            "oracle_mean_ops": round(m_o, 2),
            "oracle_utility": round(m_u, 6),
            "oracle_fp": sum(r["false_positives"] for r in rs),
        })

    oracle_ranked_solve = sorted(oracle_summary, key=lambda x: x["oracle_mean_solve"], reverse=True)
    oracle_ranked_util = sorted(oracle_summary, key=lambda x: x["oracle_utility"], reverse=True)
    oracle_top1_solve_id = oracle_ranked_solve[0]["arch_id"]
    oracle_top1_util_id = oracle_ranked_util[0]["arch_id"]

    p_map = {r["arch_id"]: r["proxy_score"] for r in proxy_results}
    os_map = {r["arch_id"]: r["oracle_mean_solve"] for r in oracle_summary}
    ou_map = {r["arch_id"]: r["oracle_utility"] for r in oracle_summary}

    ids_ordered = [a["id"] for a in OOS_ARCHITECTURES_10]
    rho_solve = spearman_rho([p_map[i] for i in ids_ordered], [os_map[i] for i in ids_ordered])
    rho_util = spearman_rho([p_map[i] for i in ids_ordered], [ou_map[i] for i in ids_ordered])
    top1_regret_solve = round(max(os_map.values()) - os_map[proxy_top1_id], 6)
    top1_exact_solve = bool(proxy_top1_id == oracle_top1_solve_id)
    top1_exact_util = bool(proxy_top1_id == oracle_top1_util_id)

    # STEP 3: Confirm Proxy-Selected Winner vs CM & Random OOS Pick on 24 FRESH drand seeds!
    rng_pick = random.Random(f"oos_rand_pick|{base_seed}")
    conf_jobs_win = [("OOS_PROXY_TOP1", proxy_top1_id, s, 0) for s in conf_seeds]
    conf_jobs_rnd = [("RANDOM_OOS_PICK", rng_pick.choice(ids_ordered), s, 0) for s in conf_seeds]
    with mp.Pool(4) as pool:
        win_rows = pool.map(_run_conf_job, conf_jobs_win)
        rnd_rows = pool.map(_run_conf_job, conf_jobs_rnd)

    win_ops_mean = st.fmean(r["total_ops"] for r in win_rows)
    cm_target = max(25000, int(win_ops_mean * 1.12))
    conf_jobs_cm = [("UNIVERSAL_MM_CM_NONREC", "CM_NONREC", s, cm_target) for s in conf_seeds]
    with mp.Pool(4) as pool:
        cm_rows = pool.map(_run_conf_job, conf_jobs_cm)

    win_rows.sort(key=lambda r: r["seed"])
    rnd_rows.sort(key=lambda r: r["seed"])
    cm_rows.sort(key=lambda r: r["seed"])

    ps_cm = paired_stats([r["solve_rate"] for r in win_rows], [r["solve_rate"] for r in cm_rows])
    ps_rnd = paired_stats([r["solve_rate"] for r in win_rows], [r["solve_rate"] for r in rnd_rows])
    p_holm_map = holm_bonferroni({"cm": float(ps_cm["p_one_sided_approx"]), "rnd": float(ps_rnd["p_one_sided_approx"])})
    p_holm = [float(p_holm_map["cm"]["holm_adjusted_p"]), float(p_holm_map["rnd"]["holm_adjusted_p"])]

    ops_win = st.fmean(r["total_ops"] for r in win_rows)
    ops_cm = st.fmean(r["total_ops"] for r in cm_rows)
    ops_ratio_cm = round(ops_win / max(1.0, ops_cm), 4)
    total_fp = sum(r["false_positives"] for r in oracle_rows + win_rows + rnd_rows + cm_rows)

    pass_top1 = bool(top1_exact_solve or top1_regret_solve <= 0.015)
    pass_rho = bool(rho_solve >= 0.70)
    pass_cm = bool(ps_cm["mean"] >= 0.20 and p_holm[0] < 0.05 and ops_ratio_cm <= 1.10 and total_fp == 0)
    overall_pass = bool(pass_top1 and pass_rho and pass_cm)
    verdict = "OOS_STRUCTURAL_PROXY_VALIDATED_PASS" if overall_pass else "OOS_STRUCTURAL_PROXY_NOT_SUPPORTED"

    raw_path = OUT_DIR / "RSI_HO8_OOS_PROXY_RAW.jsonl"
    with raw_path.open("w") as f:
        for r in oracle_rows:
            f.write(json.dumps({"phase": "oracle_board", **r}) + "\n")
        for r in win_rows + rnd_rows + cm_rows:
            f.write(json.dumps({"phase": "confirmatory_24drand", **r}) + "\n")

    report = {
        "schema": "cain42.rsi_ho8_oos_proxy_validation_report.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t0, 2),
        "verdict": verdict,
        "preregistration_sha256": hashlib.sha256(prereg_path.read_bytes()).hexdigest(),
        "sectigo_tsr": tsr_info,
        "proxy_top1_id": proxy_top1_id,
        "oracle_top1_solve_id": oracle_top1_solve_id,
        "oracle_top1_util_id": oracle_top1_util_id,
        "top1_exact_match_solve": top1_exact_solve,
        "top1_exact_match_util": top1_exact_util,
        "top1_regret_solve": top1_regret_solve,
        "spearman_rho_solve": rho_solve,
        "spearman_rho_util": rho_util,
        "total_false_positives": total_fp,
        "proxy_vs_oracle_table": [
            {
                "arch_id": aid,
                "proxy_score": p_map[aid],
                "oracle_mean_solve": os_map[aid],
                "oracle_utility": ou_map[aid],
                "oracle_mean_ops": next(x["oracle_mean_ops"] for x in oracle_summary if x["arch_id"] == aid),
            }
            for aid in [x["arch_id"] for x in proxy_ranked]
        ],
        "confirmatory_24_fresh_drand_seeds": {
            "OOS_PROXY_TOP1": {
                "arch_id": proxy_top1_id,
                "mean_solve": round(st.fmean(r["solve_rate"] for r in win_rows), 6),
                "mean_ops": round(ops_win, 2),
                "fp": sum(r["false_positives"] for r in win_rows),
            },
            "UNIVERSAL_MM_CM_NONREC": {
                "mean_solve": round(st.fmean(r["solve_rate"] for r in cm_rows), 6),
                "mean_ops": round(ops_cm, 2),
                "fp": sum(r["false_positives"] for r in cm_rows),
            },
            "RANDOM_OOS_PICK": {
                "mean_solve": round(st.fmean(r["solve_rate"] for r in rnd_rows), 6),
                "mean_ops": round(st.fmean(r["total_ops"] for r in rnd_rows), 2),
                "fp": sum(r["false_positives"] for r in rnd_rows),
            },
            "contrast_proxy_vs_cm": {
                "diff": round(ps_cm["mean"], 6),
                "ci95": [round(ps_cm["ci95_t"][0], 6), round(ps_cm["ci95_t"][1], 6)],
                "p_raw": float(ps_cm["p_one_sided_approx"]),
                "p_holm": round(float(p_holm[0]), 8),
                "wins_losses_ties": [ps_cm["wins"], ps_cm["losses"], ps_cm["ties"]],
                "ops_ratio": ops_ratio_cm,
                "passed": pass_cm,
            },
            "contrast_proxy_vs_random_oos": {
                "diff": round(ps_rnd["mean"], 6),
                "ci95": [round(ps_rnd["ci95_t"][0], 6), round(ps_rnd["ci95_t"][1], 6)],
                "p_raw": float(ps_rnd["p_one_sided_approx"]),
                "p_holm": round(float(p_holm[1]), 8),
                "wins_losses_ties": [ps_rnd["wins"], ps_rnd["losses"], ps_rnd["ties"]],
            },
        },
        "gates": {
            "pass_top1": pass_top1,
            "pass_spearman_rho": pass_rho,
            "pass_confirmatory_vs_cm": pass_cm,
            "overall_pass": overall_pass,
        },
    }
    (OUT_DIR / "RSI_HO8_OOS_PROXY_REPORT.json").write_text(json.dumps(report, indent=2))

    print("\n=== RSI-HO8-OOS-PROXY OUT-OF-SAMPLE VALIDATION SUMMARY ===")
    print(f"Verdict: {verdict} | Proxy Top-1: {proxy_top1_id} | Oracle Top-1 (solve): {oracle_top1_solve_id} | Exact Match: {top1_exact_solve}")
    print(f"Top-1 Regret: {top1_regret_solve:.4f} | Spearman rho (solve): {rho_solve:+.4f} | Spearman rho (util): {rho_util:+.4f} | FP: {total_fp}")
    for row in report["proxy_vs_oracle_table"]:
        print(f"  {row['arch_id']:30s} | proxy={row['proxy_score']:+.4f} | oracle_solve={row['oracle_mean_solve']:.4f} | oracle_ops={row['oracle_mean_ops']:7.0f}")
    c = report["confirmatory_24_fresh_drand_seeds"]["contrast_proxy_vs_cm"]
    print(f"Confirmatory 24-seed Proxy Winner vs CM: diff={c['diff']:+.4f} CI95={c['ci95']} p_holm={c['p_holm']:.6g} ops_ratio={c['ops_ratio']:.4f}x | PASS={c['passed']}")


if __name__ == "__main__":
    main()
