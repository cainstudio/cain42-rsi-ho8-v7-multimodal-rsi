"""Structure-targeted acquisition pilot.

The generic V5 meta-policy does not adopt the new schema levers on a mixed
substrate (0 levers, 0.083 solve).  This pilot diagnoses failures by domain and
directly tests the matching schema lever, adopting it only if it improves that
domain.  Control = generic meta-policy (no targeted step).
"""
from __future__ import annotations

import copy
import json
import pathlib
import statistics as st
import sys

sys.path.insert(0, "/root/cain-studio-platform")
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import M0_EL_WEAK
from cain.meta_evo_v5.phase_rsi_ho6_confirmatory import build_cnt_validation_tasks, eval_mech_v5_crn
from cain.meta_evo_v7 import expanded_engine
from cain.meta_evo_v7.dynamic_family import build_dynamic_tasks
from cain.meta_evo_v7.structural_family import build_graph_tasks

OUT = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO11_2026-12-12")
SEEDS = [4601, 4602, 4603]


def mixed(seed):
    return build_cnt_validation_tasks(seed) + build_graph_tasks(seed) + build_dynamic_tasks(seed)


def per_domain(er):
    by = {}
    for t in er["per_task"]:
        d = "sequential" if t["domain"] == "combinatorial_number_theory" else t["domain"]
        by.setdefault(d, []).append(1 if t["solved"] else 0)
    return {d: sum(v) / max(1, len(v)) for d, v in by.items()}


def targeted(seed):
    ev = IndependentBlindedEvaluatorV4()
    bid = ev.blind_arm_id("TARGETED")
    cur = copy.deepcopy(M0_EL_WEAK)
    probes = mixed(seed + 1000)
    er = eval_mech_v5_crn(cur, probes, 850, seed + 1000, "ta_base", ev, bid)
    base = per_domain(er)
    trace = [{"stage": "base", "per_domain": base, "levers": []}]
    for dom, lever, builder in (("graph", "el_graph_bfs", build_graph_tasks),
                                ("dynamic", "el_dynamic_schema", build_dynamic_tasks)):
        if base.get(dom, 0.0) < 0.99 and not cur.get(lever):
            cand = copy.deepcopy(cur)
            cand[lever] = True
            domain_tasks = builder(seed + 2000)
            er2 = eval_mech_v5_crn(cand, domain_tasks, 850, seed + 2000, f"ta_{dom}", ev, bid)
            er0 = eval_mech_v5_crn(cur, domain_tasks, 850, seed + 2000, f"ta_{dom}_base", ev, bid)
            if er2["solve_rate"] > er0["solve_rate"]:
                cur = cand
                trace.append({"stage": dom, "base": er0["solve_rate"], "cand": er2["solve_rate"]})
    final = eval_mech_v5_crn(cur, mixed(seed + 99999), 850, seed + 99999, "ta_final", ev, bid)
    return {"seed": seed, "final": final["solve_rate"], "final_per_domain": per_domain(final),
            "levers": [k for k, v in cur.items() if v], "trace": trace}


def main():
    expanded_engine.install()
    rows = [targeted(sd) for sd in SEEDS]
    board = {"n": len(rows),
             "solve_mean": round(st.fmean(r["final"] for r in rows), 4),
             "graph_lever_rate": round(st.fmean(1.0 if "el_graph_bfs" in r["levers"] else 0.0 for r in rows), 3),
             "dyn_lever_rate": round(st.fmean(1.0 if "el_dynamic_schema" in r["levers"] else 0.0 for r in rows), 3),
             "per_domain": {d: round(st.fmean(r["final_per_domain"].get(d, 0.0) for r in rows), 4)
                            for d in ("sequential", "graph", "dynamic")}}
    out = {"schema": "cain42.rsi_ho11.targeted_acq.v1", "seeds": SEEDS,
           "board": board, "rows": rows}
    (OUT / "TARGETED_ACQUISITION_PILOT.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(board, indent=1))


if __name__ == "__main__":
    main()
