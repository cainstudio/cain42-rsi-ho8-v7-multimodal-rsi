#!/usr/bin/env python3
"""CAIN-42 RSI-HO-8 / V7 — Five Materially Different V7 Meta-Architectures (ZERO Hardcoded Bundles)
+ Fair 13-Lever Baseline Competitors (V6_L5, V5_L4, V4_L3, Random, Static P0).

Every competitor starts from the EXACT SAME empty-library M0_V7_WEAK (all 13 levers OFF,
library == []) and operates over the EXACT SAME 13-lever multimodal action space, with
identical per-example actual op accounting and IndependentBlindedEvaluatorV4 enforcement.
(We ALSO preserve V6_NATIVE_1D_BASELINE restricted to V6's original 9 1D levers to prove
zero-shot cross-modality failure honestly.)

CRITICAL SCIENTIFIC INVARIANT FOR V7:
  ZERO hardcoded lever bundles anywhere in V7_A..V7_E! Every multi-lever coupling (such as
  beam + two-stage composition, or type routing + modality synthesis) MUST be discovered
  online from actual behavioral telemetry and causal screening residuals!
"""
from __future__ import annotations

import copy
import math
import pathlib
import random
import sys
from typing import Any

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.meta_discovery_v3 import GovernanceGate
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import EL_LEVER_CATALOG
from cain.meta_evo_v7.multimodal_engine_v7 import (
    M0_V7_WEAK,
    V7_LEVER_CATALOG,
    attempt_multimodal_discovery_v7,
    detect_input_modality,
    eval_multimodal_mech,
)


# ==============================================================================
# STRUCTURED ARCHITECTURAL SPECIFICATIONS (PHASE 2 DELIVERABLE)
# ==============================================================================
V7_ARCHITECTURE_SPECS: dict[str, dict[str, Any]] = {
    "V7_A_AUTO_SYNERGY_DISCOVERER": {
        "name": "V7_A_AUTO_SYNERGY_DISCOVERER",
        "level": 6,
        "hardcoded_bundles": False,
        "new_mechanism": "Online pairwise/triple synergy discovery from single-lever screening residuals (zero hardcoded lever bundles).",
        "limitation_addressed": "HO7-AUDIT-01: V6's L5 controller relied on an operator-specified 4-lever Regime-A bundle.",
        "falsifiable_prediction": "Discovers nonlinear multi-lever couplings online and beats greedy 1-lever meta-search by >= +0.10 on multimodal + 1D unseen benchmarks.",
        "expected_compute_cost": "Moderate (~15-25k meta+eval ops across 6 gens; extra 2-probe synergy screening when 1-lever plateau occurs).",
        "potential_failure_modes": ["Premature pairwise explosion on noisy probes", "Wasted screening ops when 1-lever lifts already exist"],
        "measurable_advantage": "Breaks compositional synergy barriers autonomously without any operator-specified bundle.",
        "disproving_experiment": "Leave-one-out ablation (-auto_synergy) shows <= 0.02 solve drop on unseen 1D+multimodal tasks.",
        "flags": {"auto_synergy": True, "budget_pacer": False, "modality_diag": False, "backward_pruner": False},
    },
    "V7_B_BUDGET_PACED_SCHEDULER": {
        "name": "V7_B_BUDGET_PACED_SCHEDULER",
        "level": 6,
        "hardcoded_bundles": False,
        "new_mechanism": "Marginal-utility-per-1k-ops scheduling + per-modality probe memoization + adaptive diminishing-budget plateau early-stop.",
        "limitation_addressed": "HO7-AUDIT-03: V6 overspent V5 by 1.337x and V4 by 1.250x actual ops in RSI-HO7-6GEN.",
        "falsifiable_prediction": "Reduces total 6-generation actual ops to <= 0.85x of V6 and <= 0.85x of Universal CM Non-Recursive.",
        "expected_compute_cost": "Low (~12-22k total ops across 6 gens via memoization and early plateau stop).",
        "potential_failure_modes": ["Early stopping before discovering late-stage high-tier levers", "Over-favoring cheap low-impact levers"],
        "measurable_advantage": "Highest capability per 1k actual ops; strictly resolves V6's compute overshoot.",
        "disproving_experiment": "Removing budget_pacer fails to increase total actual ops by >= 15%, or budget_pacer loses > 0.05 solve rate.",
        "flags": {"auto_synergy": False, "budget_pacer": True, "modality_diag": False, "backward_pruner": False},
    },
    "V7_C_MODALITY_SELF_DIAGNOSER": {
        "name": "V7_C_MODALITY_SELF_DIAGNOSER",
        "level": 6,
        "hardcoded_bundles": False,
        "new_mechanism": "Runtime structural-type failure telemetry (zero domain names) with 1-probe per-failing-modality diagnostic triage.",
        "limitation_addressed": "HO7-AUDIT-02: V6 had no mechanism to detect non-1D-list input type failures and wasted full-probe budgets.",
        "falsifiable_prediction": "Detects failing input AST modalities online and unlocks 2D grids, recursive trees, and strings in <= 3 generations at low op cost.",
        "expected_compute_cost": "Low-to-moderate (1-probe diagnostic triage per failing input type costs ~15-60 ops instead of full 8-probe eval).",
        "potential_failure_modes": ["Under-investing in 1D compositional synergies once non-list modalities pass"],
        "measurable_advantage": "Rapid cold-start cross-modality generalization without ever inspecting domain names.",
        "disproving_experiment": "Leave-one-out ablation (-modality_diag) achieves equal non-list solve rate at equal ops.",
        "flags": {"auto_synergy": False, "budget_pacer": False, "modality_diag": True, "backward_pruner": False},
    },
    "V7_D_FORWARD_BACKWARD_PRUNER": {
        "name": "V7_D_FORWARD_BACKWARD_PRUNER",
        "level": 6,
        "hardcoded_bundles": False,
        "new_mechanism": "Two-phase forward lever acquisition followed by causal backward ablation pass pruning zero-lift / ops-bloating levers.",
        "limitation_addressed": "Monotonic lever bloat across multi-generation horizons that degrades evaluation compute efficiency.",
        "falsifiable_prediction": "Prunes redundant active levers to reduce downstream evaluation ops while preserving unseen solve rate (0 FP).",
        "expected_compute_cost": "Moderate during pruning pass; saves evaluation ops in later generations and deployment.",
        "potential_failure_modes": ["Over-pruning a lever that appears neutral on small probes but is critical on unseen tasks (tested honestly!)"],
        "measurable_advantage": "Parsimonious, causally minimal active mechanism sets.",
        "disproving_experiment": "Backward pruning degrades unseen solve rate by > 0.03 or fails to reduce active levers / ops.",
        "flags": {"auto_synergy": False, "budget_pacer": False, "modality_diag": False, "backward_pruner": True},
    },
    "V7_E_CONSOLIDATED_V7": {
        "name": "V7_E_CONSOLIDATED_V7",
        "level": 6,
        "hardcoded_bundles": False,
        "new_mechanism": "Unified Online Auto-Synergy + Budget-Paced Marginal-Utility Scheduler + Modality Self-Diagnoser + Conservative Backward Causal Pruner (ZERO hardcoded bundles).",
        "limitation_addressed": "Simultaneously resolves HO7-AUDIT-01, HO7-AUDIT-02, and HO7-AUDIT-03 under strict GovernanceGate and 0 FP.",
        "falsifiable_prediction": "Beats V6_L5_EXPANDED_13L, V5_L4, V4_L3, Random, and Universal CM across 4 modalities at <= 0.85x V6/CM actual ops and 0 FP.",
        "expected_compute_cost": "Strictly lower than V6 and Universal CM (<= 0.85x total actual ops).",
        "potential_failure_modes": ["Interference between aggressive pruning and synergy discovery", "Component overhead outweighing marginal gains"],
        "measurable_advantage": "Dominates capability, cross-modality generalization, and compute efficiency simultaneously with zero hardcoded bundles.",
        "disproving_experiment": "Any leave-one-component-out ablation matches/beats V7_E at <= ops, or V7_E fails <= 0.85x compute gate, or FP > 0.",
        "flags": {"auto_synergy": True, "budget_pacer": True, "modality_diag": True, "backward_pruner": True},
    },
}


# ==============================================================================
# HELPER: UTILITY SCORING & MEMOIZED PROBE EVALUATION
# ==============================================================================
def _compute_utility(solve: float, mean_ops: float, budget_ops: int, ops_weight: float = 0.08) -> float:
    return float(solve) - ops_weight * (float(mean_ops) / max(1.0, float(budget_ops)))


def _eval_subset(
    mech: dict[str, Any],
    probes: list[dict[str, Any]],
    task_budget: int,
    seed: int,
    evaluator: IndependentBlindedEvaluatorV4 | None,
    blind_id: str,
    memo: dict[tuple[Any, ...], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Evaluate mechanism on probes with honest op accounting.
    If `memo` is enabled (V7_B Budget Pacer), caches exact results ONLY for identical
    (task_id, modality-relevant active lever tuple) — never guesses or skips unseen changes!"""
    solved = 0
    fps = 0
    total_ops = 0
    by_mod: dict[str, dict[str, int]] = {}
    mismatch_mods: set[str] = set()

    for i, t in enumerate(probes):
        mod = detect_input_modality(t["train"][0][0])
        if memo is not None:
            # Exact causal dependency signature for this modality:
            # 1D tasks depend ONLY on EL_LEVER_CATALOG; non-1D tasks depend on
            # (ff, dedup, io_prior, cegis, router, matching mm_* lever)
            if mod == "list_1d":
                rel_keys = tuple(EL_LEVER_CATALOG)
            else:
                rel_keys = (
                    "el_fail_fast", "el_semantic_dedup", "el_io_signature_prior",
                    "el_cegis_counterexample_refine", "mm_structural_type_router",
                    "mm_grid2d_stencil_dp" if mod == "grid_2d" else (
                        "mm_tree_recursive_fold" if mod == "tree_dag" else "mm_string_grammar_automata"
                    ),
                )
            mkey = (t["task_id"], task_budget, tuple(bool(mech.get(k, False)) for k in rel_keys))
            if mkey in memo:
                r = memo[mkey]
                # Cached result: 0 NEW evaluation ops spent!
                op_cost = 0
            else:
                r = attempt_multimodal_discovery_v7(t, mech, task_budget, seed + i * 31, evaluator=evaluator, blind_id=blind_id)
                memo[mkey] = r
                op_cost = int(r["ops"])
        else:
            r = attempt_multimodal_discovery_v7(t, mech, task_budget, seed + i * 31, evaluator=evaluator, blind_id=blind_id)
            op_cost = int(r["ops"])

        total_ops += op_cost
        st = by_mod.setdefault(mod, {"solved": 0, "total": 0, "ops": 0, "mismatch": 0})
        st["total"] += 1
        st["ops"] += op_cost
        if r["solved"]:
            solved += 1
            st["solved"] += 1
        if r["false_positive"]:
            fps += 1
        if r.get("modality_mismatch_fail"):
            st["mismatch"] += 1
            mismatch_mods.add(mod)

    n = max(1, len(probes))
    return {
        "solve_rate": solved / n,
        "solved": solved,
        "total": len(probes),
        "false_positives": fps,
        "total_ops": total_ops,
        "mean_ops": total_ops / n,
        "by_modality": {m: {**s, "solve_rate": s["solved"] / max(1, s["total"])} for m, s in by_mod.items()},
        "mismatch_modalities": sorted(mismatch_mods),
    }


# ==============================================================================
# V7 META-STEP ENGINE (SUPPORTS V7_A..V7_E + ALL LEAVE-ONE-OUT ABLATIONS)
# ==============================================================================
def run_v7_meta_step(
    flags: dict[str, bool],
    cur_m: dict[str, Any],
    probes: list[dict[str, Any]],
    task_budget: int,
    meta_budget_ops: int,
    seed: int,
    gen: int,
    rng: random.Random,
    gate: GovernanceGate | None = None,
    evaluator: IndependentBlindedEvaluatorV4 | None = None,
    blind_id: str = "UNBLINDED",
    memo: dict[tuple[Any, ...], dict[str, Any]] | None = None,
    lever_space: tuple[str, ...] = V7_LEVER_CATALOG,
) -> dict[str, Any]:
    """Execute one V7 meta-evolution generation with ZERO hardcoded lever bundles."""
    auto_synergy = bool(flags.get("auto_synergy", False))
    budget_pacer = bool(flags.get("budget_pacer", False))
    modality_diag = bool(flags.get("modality_diag", False))
    backward_pruner = bool(flags.get("backward_pruner", False))

    use_memo = memo if budget_pacer else None
    meta_ops = 0
    fps = 0
    proposals_eval = 0

    # 1) Measure incumbent on current probes (charged honestly!)
    base_res = _eval_subset(cur_m, probes, task_budget, seed + gen * 101, evaluator, blind_id, memo=use_memo)
    meta_ops += base_res["total_ops"]
    fps += base_res["false_positives"]
    base_solve = base_res["solve_rate"]
    base_util = _compute_utility(base_solve, base_res["mean_ops"], task_budget)

    # Budget-Paced Plateau Early-Stop: if already >= 0.875 solved AND budget_pacer active,
    # run optional cheap backward prune ONLY on gen == 5; otherwise stop immediately with 0 wasted ops!
    if budget_pacer and base_solve >= 0.875 and not (backward_pruner and gen == 5):
        return {
            "adopted": None, "adopted_levers": [], "pruned_levers": [],
            "solve_gain": 0.0, "utility_gain": 0.0, "meta_ops": meta_ops,
            "proposals_evaluated": 0, "early_stopped_plateau": True, "false_positives": fps,
        }

    # Dynamic effective meta-op ceiling under Budget Pacer
    eff_meta_budget = meta_budget_ops
    if budget_pacer:
        # Tighter cap when solve is already high; generous when solve is low
        scale = 0.65 if base_solve >= 0.75 else (0.80 if base_solve >= 0.50 else 0.90)
        eff_meta_budget = max(1200, int(meta_budget_ops * scale))

    inactive = [k for k in lever_space if not cur_m.get(k, False)]
    active = [k for k in lever_space if cur_m.get(k, False)]

    # Identify failing probes & failing modalities purely from runtime telemetry (NO domain names!)
    failing_probes: list[dict[str, Any]] = []
    failing_by_mod: dict[str, list[dict[str, Any]]] = {}
    for i, t in enumerate(probes):
        mod = detect_input_modality(t["train"][0][0])
        if base_res["by_modality"].get(mod, {}).get("solve_rate", 0.0) < 1.0:
            failing_by_mod.setdefault(mod, []).append(t)
            failing_probes.append(t)
    if not failing_probes:
        failing_probes = list(probes[:2])

    best_cand: dict[str, Any] | None = None
    best_added: list[str] = []
    best_score = -1e9
    best_solve_gain = 0.0
    best_util_gain = 0.0

    # ==========================================================================
    # MECHANISM C: MODALITY SELF-DIAGNOSER (1-probe runtime type failure triage)
    # ==========================================================================
    # When any runtime input modality has mismatch failures (0% solved), triage
    # inactive levers on ONLY 1 representative failing probe per failing modality
    # (~15-60 ops each instead of full 8-probe sweeps!), automatically discovering
    # ALL missing modality capabilities & routing in a single clean pass!
    diag_winners: list[str] = []
    if modality_diag and inactive and meta_ops < eff_meta_budget:
        mismatch_mods = base_res["mismatch_modalities"]
        # Pick 1 representative failing probe per mismatching modality (up to 3)
        triage_probes = [failing_by_mod[m][0] for m in mismatch_mods if m in failing_by_mod][:3]
        if triage_probes:
            # Evaluate each inactive lever cheaply on ONLY those mismatch probes
            triage_order = list(inactive)
            rng.shuffle(triage_order)
            triage_base = _eval_subset(cur_m, triage_probes, min(task_budget, 220), seed + gen * 131, evaluator, blind_id, memo=use_memo)
            meta_ops += triage_base["total_ops"]
            fps += triage_base["false_positives"]
            for lv in triage_order:
                if meta_ops >= eff_meta_budget:
                    break
                cand = dict(cur_m); cand[lv] = True
                tr = _eval_subset(cand, triage_probes, min(task_budget, 220), seed + gen * 131, evaluator, blind_id, memo=use_memo)
                meta_ops += tr["total_ops"]
                fps += tr["false_positives"]
                proposals_eval += 1
                # Positive lift OR direct mismatch op reduction (discovers type_router + modality levers!)
                if tr["solve_rate"] > triage_base["solve_rate"] + 1e-6 or tr["total_ops"] < triage_base["total_ops"] - 20:
                    diag_winners.append(lv)
            # If multiple independent modality levers lifted different failing modalities,
            # compose ONLY the discovered winners into one joint proposal! (ZERO hardcoding!)
            if diag_winners:
                joint = dict(cur_m)
                for lv in diag_winners[:4]:
                    joint[lv] = True
                jr = _eval_subset(joint, probes, task_budget, seed + gen * 101, evaluator, blind_id, memo=use_memo)
                meta_ops += jr["total_ops"]
                fps += jr["false_positives"]
                proposals_eval += 1
                sg = jr["solve_rate"] - base_solve
                ug = _compute_utility(jr["solve_rate"], jr["mean_ops"], task_budget) - base_util
                sc = (ug / max(0.05, jr["total_ops"] / 1000.0)) if budget_pacer else ug
                if sg > 1e-6 or ug > 0.005:
                    best_cand = joint
                    best_added = list(diag_winners[:4])
                    best_score = sc
                    best_solve_gain = sg
                    best_util_gain = ug

    # ==========================================================================
    # STANDARD 1-LEVER SCREENING + RESIDUAL TRACKING (FOR SYNERGY DISCOVERY)
    # ==========================================================================
    single_lifts: dict[str, float] = {}
    single_op_deltas: dict[str, float] = {}
    if inactive and meta_ops < eff_meta_budget and best_solve_gain < 0.20:
        # Screen on a compact 2-probe failing slice first if budget_pacer is active
        screen_probes = failing_probes[:2] if (budget_pacer and len(failing_probes) >= 2) else failing_probes[:3]
        s_base = _eval_subset(cur_m, screen_probes, min(task_budget, 320), seed + gen * 151, evaluator, blind_id, memo=use_memo)
        meta_ops += s_base["total_ops"]
        fps += s_base["false_positives"]

        cand_order = list(inactive)
        rng.shuffle(cand_order)
        screen_cap = 8 if budget_pacer else len(cand_order)
        promising_1l: list[tuple[float, str]] = []

        for lv in cand_order[:screen_cap]:
            if meta_ops >= eff_meta_budget:
                break
            cand = dict(cur_m); cand[lv] = True
            sr = _eval_subset(cand, screen_probes, min(task_budget, 320), seed + gen * 151, evaluator, blind_id, memo=use_memo)
            meta_ops += sr["total_ops"]
            fps += sr["false_positives"]
            proposals_eval += 1
            dlift = sr["solve_rate"] - s_base["solve_rate"]
            dops = sr["mean_ops"] - s_base["mean_ops"]
            single_lifts[lv] = dlift
            single_op_deltas[lv] = dops
            if dlift > 1e-6 or dops < -15.0:
                promising_1l.append((dlift - 0.0005 * dops, lv))

        promising_1l.sort(reverse=True)
        # Full-probe verify top 2 single-lever candidates
        for _, lv in promising_1l[:2]:
            if meta_ops >= eff_meta_budget:
                break
            cand = dict(cur_m); cand[lv] = True
            fr = _eval_subset(cand, probes, task_budget, seed + gen * 101, evaluator, blind_id, memo=use_memo)
            meta_ops += fr["total_ops"]
            fps += fr["false_positives"]
            proposals_eval += 1
            sg = fr["solve_rate"] - base_solve
            ug = _compute_utility(fr["solve_rate"], fr["mean_ops"], task_budget) - base_util
            sc = (ug / max(0.05, fr["total_ops"] / 1000.0)) if budget_pacer else ug
            if (sg > 1e-6 or ug > 0.004) and sc > best_score:
                best_cand = cand
                best_added = [lv]
                best_score = sc
                best_solve_gain = sg
                best_util_gain = ug

    # ==========================================================================
    # MECHANISM A: ONLINE AUTO-SYNERGY DISCOVERER (ZERO HARDCODED BUNDLES!)
    # ==========================================================================
    # Triggered autonomously whenever single-lever search fails to break a plateau
    # on failing probes (e.g., beam + 2-stage synergy barrier on 1D tasks!).
    # Discovers coupled pairs/triples purely by testing zero-lift residual pairs on
    # a cheap 1-probe screen and verifying positive superadditivity I(a,b) > 0!
    if auto_synergy and len(inactive) >= 2 and best_solve_gain < 0.12 and meta_ops < eff_meta_budget:
        # Focus on 1D or remaining failing probes
        syn_probes = [t for t in failing_probes if detect_input_modality(t["train"][0][0]) == "list_1d"][:2]
        if not syn_probes:
            syn_probes = failing_probes[:2]
        syn_base = _eval_subset(cur_m, syn_probes, min(task_budget, 420), seed + gen * 173, evaluator, blind_id, memo=use_memo)
        meta_ops += syn_base["total_ops"]
        fps += syn_base["false_positives"]

        # Pool of zero-individual-lift inactive levers + any op-reducing levers
        zero_lift_pool = [lv for lv in inactive if single_lifts.get(lv, 0.0) <= 1e-6]
        op_helpers = [lv for lv in inactive if single_op_deltas.get(lv, 0.0) < -10.0]
        if len(zero_lift_pool) < 2:
            zero_lift_pool = list(inactive)
        rng.shuffle(zero_lift_pool)

        # Generate candidate pairs from zero-lift pool (purely algorithmic — ZERO hardcoding!)
        pairs: list[tuple[str, str]] = []
        pool_sub = zero_lift_pool[:7]
        for i in range(len(pool_sub)):
            for j in range(i + 1, len(pool_sub)):
                pairs.append((pool_sub[i], pool_sub[j]))
        rng.shuffle(pairs)

        best_pair: tuple[str, str] | None = None
        best_pair_syn = 0.0
        for a, b in pairs[:10]:
            if meta_ops >= eff_meta_budget:
                break
            cand = dict(cur_m); cand[a] = True; cand[b] = True
            # Include discovered op-reducing helper if present (no hardcoded name!)
            added_lvs = [a, b]
            for h in op_helpers[:1]:
                if h not in added_lvs:
                    cand[h] = True
                    added_lvs.append(h)
            pr = _eval_subset(cand, syn_probes, min(task_budget, 420), seed + gen * 173, evaluator, blind_id, memo=use_memo)
            meta_ops += pr["total_ops"]
            fps += pr["false_positives"]
            proposals_eval += 1
            lift_ab = pr["solve_rate"] - syn_base["solve_rate"]
            syn_val = lift_ab - max(0.0, single_lifts.get(a, 0.0)) - max(0.0, single_lifts.get(b, 0.0))
            if syn_val > best_pair_syn + 1e-6:
                best_pair_syn = syn_val
                best_pair = tuple(added_lvs)
                # Fast-exit as soon as strong superadditive synergy (> +0.25) is discovered!
                if syn_val >= 0.40:
                    break

        if best_pair is not None and meta_ops < eff_meta_budget:
            cand = dict(cur_m)
            for lv in best_pair:
                cand[lv] = True
            fr = _eval_subset(cand, probes, task_budget, seed + gen * 101, evaluator, blind_id, memo=use_memo)
            meta_ops += fr["total_ops"]
            fps += fr["false_positives"]
            proposals_eval += 1
            sg = fr["solve_rate"] - base_solve
            ug = _compute_utility(fr["solve_rate"], fr["mean_ops"], task_budget) - base_util
            sc = (ug / max(0.05, fr["total_ops"] / 1000.0)) if budget_pacer else ug
            if (sg > 1e-6 or ug > 0.005) and sc > best_score:
                best_cand = cand
                best_added = list(best_pair)
                best_score = sc
                best_solve_gain = sg
                best_util_gain = ug

    # ==========================================================================
    # MECHANISM D: CONSERVATIVE BACKWARD CAUSAL PRUNER (PRUNE OPS-BLOATING LEVERS)
    # ==========================================================================
    pruned_levers: list[str] = []
    if backward_pruner and best_cand is None and base_solve >= 0.75 and len(active) >= 5 and meta_ops < eff_meta_budget:
        # Test removing up to 3 active levers ONLY if removal maintains exact solve rate
        # AND strictly lowers mean_ops by >= 12 ops/task (prevents harming generalization!)
        test_active = list(active)
        rng.shuffle(test_active)
        cur_prune_m = dict(cur_m)
        cur_mean_ops = base_res["mean_ops"]
        for lv in test_active[:3]:
            if meta_ops >= eff_meta_budget:
                break
            cand = dict(cur_prune_m); cand[lv] = False
            pr = _eval_subset(cand, probes, task_budget, seed + gen * 101, evaluator, blind_id, memo=use_memo)
            meta_ops += pr["total_ops"]
            fps += pr["false_positives"]
            proposals_eval += 1
            if pr["solve_rate"] >= base_solve - 1e-9 and pr["mean_ops"] <= cur_mean_ops - 12.0:
                cur_prune_m = cand
                cur_mean_ops = pr["mean_ops"]
                pruned_levers.append(lv)
        if pruned_levers:
            best_cand = cur_prune_m
            best_added = []
            best_solve_gain = 0.0
            best_util_gain = _compute_utility(base_solve, cur_mean_ops, task_budget) - base_util

    # GovernanceGate authorization (NO AUTHORIZATION -> NO EXECUTION!)
    if best_cand is not None:
        if gate is not None:
            ok_auth, _ = gate.authorize_mechanism_promotion(
                gen, best_added or pruned_levers, best_solve_gain, best_util_gain, fps, False
            )
            if not ok_auth:
                return {
                    "adopted": None, "adopted_levers": [], "pruned_levers": [],
                    "solve_gain": 0.0, "utility_gain": 0.0, "meta_ops": meta_ops,
                    "proposals_evaluated": proposals_eval, "early_stopped_plateau": False,
                    "false_positives": fps, "gate_rejected": True,
                }
        return {
            "adopted": best_cand, "adopted_levers": best_added, "pruned_levers": pruned_levers,
            "solve_gain": best_solve_gain, "utility_gain": best_util_gain, "meta_ops": meta_ops,
            "proposals_evaluated": proposals_eval, "early_stopped_plateau": False,
            "false_positives": fps,
        }

    return {
        "adopted": None, "adopted_levers": [], "pruned_levers": [],
        "solve_gain": 0.0, "utility_gain": 0.0, "meta_ops": meta_ops,
        "proposals_evaluated": proposals_eval, "early_stopped_plateau": (budget_pacer and base_solve >= 0.75),
        "false_positives": fps,
    }


# ==============================================================================
# FAIR 13-LEVER BASELINE COMPETITORS (V6_L5, V5_L4, V4_L3, RANDOM, V6_NATIVE_1D)
# ==============================================================================
def run_baseline_meta_step(
    arm_name: str,
    cur_m: dict[str, Any],
    probes: list[dict[str, Any]],
    task_budget: int,
    meta_budget_ops: int,
    seed: int,
    gen: int,
    rng: random.Random,
    gate: GovernanceGate | None = None,
    evaluator: IndependentBlindedEvaluatorV4 | None = None,
    blind_id: str = "UNBLINDED",
) -> dict[str, Any]:
    """Run fair 13-lever (or native 9-lever for V6_NATIVE_1D) baseline meta-step."""
    lever_space = tuple(EL_LEVER_CATALOG) if arm_name == "V6_NATIVE_1D_BASELINE" else V7_LEVER_CATALOG
    if arm_name == "FIRST_ORDER_STATIC_P0":
        return {
            "adopted": None, "adopted_levers": [], "pruned_levers": [],
            "solve_gain": 0.0, "utility_gain": 0.0, "meta_ops": 0,
            "proposals_evaluated": 0, "early_stopped_plateau": False, "false_positives": 0,
        }

    meta_ops = 0
    fps = 0
    proposals_eval = 0
    base_res = _eval_subset(cur_m, probes, task_budget, seed + gen * 101, evaluator, blind_id)
    meta_ops += base_res["total_ops"]
    fps += base_res["false_positives"]
    base_solve = base_res["solve_rate"]
    base_util = _compute_utility(base_solve, base_res["mean_ops"], task_budget)

    inactive = [k for k in lever_space if not cur_m.get(k, False)]
    if not inactive:
        return {
            "adopted": None, "adopted_levers": [], "pruned_levers": [],
            "solve_gain": 0.0, "utility_gain": 0.0, "meta_ops": meta_ops,
            "proposals_evaluated": 0, "early_stopped_plateau": True, "false_positives": fps,
        }

    # RANDOM_META: randomly tries 1-2 levers and adopts if non-negative
    if arm_name == "RANDOM_META":
        lv = rng.choice(inactive)
        cand = dict(cur_m); cand[lv] = True
        fr = _eval_subset(cand, probes, task_budget, seed + gen * 101, evaluator, blind_id)
        meta_ops += fr["total_ops"]; fps += fr["false_positives"]; proposals_eval += 1
        sg = fr["solve_rate"] - base_solve
        ug = _compute_utility(fr["solve_rate"], fr["mean_ops"], task_budget) - base_util
        adopted = cand if sg > 0 else None
        return {
            "adopted": adopted, "adopted_levers": [lv] if adopted else [], "pruned_levers": [],
            "solve_gain": sg if adopted else 0.0, "utility_gain": ug if adopted else 0.0,
            "meta_ops": meta_ops, "proposals_evaluated": proposals_eval,
            "early_stopped_plateau": False, "false_positives": fps,
        }

    # Build candidate proposals according to each legacy architecture's exact mechanism
    proposals: list[tuple[list[str], dict[str, Any]]] = []

    if arm_name in ("V6_L5_EXPANDED_13L", "V6_NATIVE_1D_BASELINE"):
        # V6's exact HO-7 mechanism: hardcoded 4-lever 1D Regime-A bundle + 1-lever sweep
        # (faithfully preserves V6's Regime-A bundle & full-probe evaluation without memoization!)
        b_core = ["el_fail_fast", "el_semantic_dedup", "el_stage1_beam_abstraction", "el_two_stage_compositional_synth"]
        miss_core = [k for k in b_core if not cur_m.get(k, False)]
        if base_solve < 0.35 and miss_core:
            c = dict(cur_m)
            for k in miss_core: c[k] = True
            proposals.append((miss_core, c))
        # Also test up to 7 shuffled single levers from lever_space
        rem = list(inactive)
        rng.shuffle(rem)
        for lv in rem[:7]:
            c = dict(cur_m); c[lv] = True
            proposals.append(([lv], c))

    elif arm_name == "V5_L4_EXPANDED_13L":
        # V5 L4_M2_CURRICULUM_RACING: 1-lever + occasional random pair, racing over 6 candidates
        rem = list(inactive); rng.shuffle(rem)
        for lv in rem[:6]:
            c = dict(cur_m); c[lv] = True
            proposals.append(([lv], c))
        if len(rem) >= 2:
            c2 = dict(cur_m); c2[rem[0]] = True; c2[rem[1]] = True
            proposals.append(([rem[0], rem[1]], c2))

    elif arm_name == "V4_L3_EXPANDED_13L":
        # V4 L3_Q1_COUPLED: single-lever greedy over 5 candidates
        rem = list(inactive); rng.shuffle(rem)
        for lv in rem[:5]:
            c = dict(cur_m); c[lv] = True
            proposals.append(([lv], c))
    else:
        raise ValueError(f"Unknown baseline arm: {arm_name}")

    best_cand = None
    best_lvs: list[str] = []
    best_ug = 0.002
    best_sg = 0.0

    for lvs, cand in proposals:
        if meta_ops >= meta_budget_ops:
            break
        fr = _eval_subset(cand, probes, task_budget, seed + gen * 101, evaluator, blind_id)
        meta_ops += fr["total_ops"]
        fps += fr["false_positives"]
        proposals_eval += 1
        sg = fr["solve_rate"] - base_solve
        ug = _compute_utility(fr["solve_rate"], fr["mean_ops"], task_budget) - base_util
        if (sg > 1e-6 or ug > best_ug) and ug > best_ug:
            best_ug = ug
            best_sg = sg
            best_cand = cand
            best_lvs = lvs

    if best_cand is not None and gate is not None:
        ok_auth, _ = gate.authorize_mechanism_promotion(gen, best_lvs, best_sg, best_ug, fps, False)
        if not ok_auth:
            best_cand = None
            best_lvs = []

    return {
        "adopted": best_cand, "adopted_levers": best_lvs, "pruned_levers": [],
        "solve_gain": best_sg if best_cand else 0.0, "utility_gain": best_ug if best_cand else 0.0,
        "meta_ops": meta_ops, "proposals_evaluated": proposals_eval,
        "early_stopped_plateau": False, "false_positives": fps,
    }
