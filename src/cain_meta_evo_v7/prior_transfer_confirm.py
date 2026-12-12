"""Prior transfer to a fourth structural family (automata), confirmatory.

Prior built from sequential+graph+dynamic is applied unchanged, plus one new
automata schema. 4-domain mixed held-out set; 24 fresh drand seeds.
Primary: PRIOR_FULL - CM >= +0.03, ops <= 1.10x, 0 FP, all four domains non-zero.
"""
from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.hda2_rsi.phase1_2_forensics import paired_stats
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import M0_EL_WEAK
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import build_cnt_validation_tasks, eval_mech_v5_crn
from cain.meta_evo_v5.universal_nonrec_control_v5 import run_universal_nonrecursive_search
from cain.meta_evo_v7 import expanded_engine
from cain.meta_evo_v7.automata_family import build_automata_tasks
from cain.meta_evo_v7.dynamic_family import build_dynamic_tasks
from cain.meta_evo_v7.structural_family import build_graph_tasks

OUT = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO11_2026-12-12")
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PRIOR_FULL = ["el_stage1_beam_abstraction", "el_two_stage_compositional_synth",
              "el_three_stage_pipeline_synth", "el_graph_bfs",
              "el_dynamic_schema", "el_automata_schema"]
PRIOR_NO_SCHEMA = ["el_stage1_beam_abstraction", "el_two_stage_compositional_synth",
                   "el_three_stage_pipeline_synth"]


def mixed(seed):
    return (build_cnt_validation_tasks(seed + 991000) + build_graph_tasks(seed + 991000)
            + build_dynamic_tasks(seed + 991000) + build_automata_tasks(seed + 991000))


def domain_of(t):
    if t["task_id"].startswith("at_"):
        return "automata"
    if t["domain"] == "combinatorial_number_theory":
        return "sequential"
    return t["domain"]


def per_domain(er):
    by = {}
    for t in er["per_task"]:
        by.setdefault(domain_of(t), []).append(1 if t["solved"] else 0)
    return {d: sum(v) / max(1, len(v)) for d, v in by.items()}


def arm(levers, seed, ev, bid):
    mech = copy.deepcopy(M0_EL_WEAK)
    for lv in levers:
        mech[lv] = True
    er = eval_mech_v5_crn(mech, mixed(seed), 850, seed, "pt_eval", ev, bid)
    return {"solve": er["solve_rate"], "ops": er["total_ops"], "fp": er["false_positives"],
            "per_domain": per_domain(er)}


def cm(seed, ev, bid):
    s = ops = fp = n = 0
    for t in mixed(seed):
        r = run_universal_nonrecursive_search(t, budget_ops=760,
                                              rng=random.Random(f"ptcm|{seed}|{t['task_id']}"),
                                              evaluator=ev, blind_id=bid)
        s += int(r["solved"]); ops += r["total_ops"]; fp += r["false_positives"]; n += 1
    return {"solve": s / max(1, n), "ops": ops, "fp": fp}


def main(n_seeds=24):
    expanded_engine.install()
    dr = get_drand_beacon()
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < n_seeds:
        s = int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big") % 90000 + 1650000
        if s not in seeds:
            seeds.append(s)
        i += 1
    pre = {"schema": "cain42.rsi_ho11.prior_transfer.preregistration.v1",
           "organization": "FIRME AI CORPORATION", "status_line": STATUS,
           "study_id": "RSI-HO-11-PRIOR-TRANSFER",
           "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "disclosure": "Prior built from sequential+graph+dynamic; automata family and one schema were added for this transfer test.",
           "prior_full": PRIOR_FULL, "prior_no_schema": PRIOR_NO_SCHEMA,
           "n_seeds": n_seeds, "randomness_beacon": dr, "seeds": seeds,
           "arms": ["PRIOR_FULL", "PRIOR_NO_SCHEMA", "COMPUTE_MATCHED_UNIVERSAL_NONREC"],
           "primary": {"contrast": "PRIOR_FULL - COMPUTE_MATCHED_UNIVERSAL_NONREC",
                       "sesoi": 0.03, "max_ops_ratio": 1.10, "require_zero_fp": True,
                       "require_all_domains_nonzero": True},
           "decision_rule": "PRIOR_TRANSFER_SUPPORTED iff primary mean >= +0.03, CI low > 0, ops ratio <= 1.10, 0 FP, all four domains non-zero.",
           "code_hashes": {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest()
                           for f in ("cain/meta_evo_v7/prior_transfer_confirm.py",
                                     "cain/meta_evo_v7/expanded_engine.py",
                                     "cain/meta_evo_v7/automata_family.py",
                                     "cain/meta_evo_v7/ext_automata.py")}}
    pre_p = OUT / "PRIOR_TRANSFER_PREREGISTRATION.json"
    pre_p.write_text(json.dumps(pre, indent=1) + "\n")
    ts_ok, tsa = tsr_stamp(pre_p)
    pre_sha = hashlib.sha256(pre_p.read_bytes()).hexdigest()
    print("prereg", pre_sha[:16], "rfc3161", ts_ok, flush=True)

    rows = []
    for sd in seeds:
        ev = IndependentBlindedEvaluatorV4()
        rows.append({"seed": sd,
                     "prior_full": arm(PRIOR_FULL, sd, ev, ev.blind_arm_id("PT_FULL")),
                     "prior_no_schema": arm(PRIOR_NO_SCHEMA, sd, ev, ev.blind_arm_id("PT_NS")),
                     "cm": cm(sd, ev, ev.blind_arm_id("PT_CM"))})
    val = lambda k: [r[k]["solve"] for r in rows]
    h1 = paired_stats(val("prior_full"), val("cm"))
    h2 = paired_stats(val("prior_full"), val("prior_no_schema"))
    full_ops = st.fmean(r["prior_full"]["ops"] for r in rows)
    cm_ops = st.fmean(r["cm"]["ops"] for r in rows)
    ratio = full_ops / max(1.0, cm_ops)
    fp = sum(r["prior_full"]["fp"] for r in rows)
    domains = {d: round(st.fmean(r["prior_full"]["per_domain"].get(d, 0.0) for r in rows), 4)
               for d in ("sequential", "graph", "dynamic", "automata")}
    passed = bool(h1["mean"] >= 0.03 and h1["ci95_t"][0] > 0 and ratio <= 1.10 and fp == 0
                  and all(v > 0 for v in domains.values()))
    verdict = "PRIOR_TRANSFER_SUPPORTED" if passed else "PRIOR_TRANSFER_NOT_SUPPORTED"
    res = {"schema": "cain42.rsi_ho11.prior_transfer.results.v1",
           "organization": "FIRME AI CORPORATION", "status_line": STATUS,
           "study_id": "RSI-HO-11-PRIOR-TRANSFER", "prereg_sha256": pre_sha,
           "rfc3161_verified": ts_ok, "rfc3161_tsa": tsa, "n_seeds": n_seeds,
           "prior_full": {"solve": round(st.fmean(val("prior_full")), 4),
                          "ops": round(full_ops, 1), "fp": fp, "per_domain": domains},
           "prior_no_schema": {"solve": round(st.fmean(val("prior_no_schema")), 4)},
           "cm": {"solve": round(st.fmean(val("cm")), 4), "ops": round(cm_ops, 1),
                  "fp": sum(r["cm"]["fp"] for r in rows)},
           "h1_full_vs_cm": h1, "h2_full_vs_no_schema": h2,
           "ops_ratio": round(ratio, 4), "verdict": verdict, "raw_rows": rows}
    (OUT / "PRIOR_TRANSFER_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n=== VERDICT:", verdict, "===")
    print(json.dumps({k: res[k] for k in ("prior_full", "prior_no_schema", "cm", "ops_ratio")}, indent=1))
    print("H1", h1)
    print("H2", h2)


if __name__ == "__main__":
    main()
