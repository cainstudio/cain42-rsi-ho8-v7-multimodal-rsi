"""Expand the empty-library engine with two acquirable schema levers.

Non-invasive: the frozen engine file is not edited.  We mutate the shared lever
catalog/M0 dicts in place and redirect the V5 engine's call site to a wrapper.
"""
from __future__ import annotations

from cain.meta_evo_v4 import empty_lib_engine_v4 as E
from cain.meta_evo_v5 import lodo_meta_evolver_v5 as L
from cain.meta_evo_v7 import ext_automata, ext_dynamic, ext_graph

ext_dynamic.install()
ext_automata.install()

NEW_LEVERS = {
    "el_graph_bfs": {"target": True, "family": "graph_bfs", "cost_hint": "unlocks_graph_bfs"},
    "el_dynamic_schema": {"target": True, "family": "dynamic_schema", "cost_hint": "unlocks_dynamic"},
    "el_automata_schema": {"target": True, "family": "automata_schema", "cost_hint": "unlocks_automata"},
}


def install():
    for k, v in NEW_LEVERS.items():
        E.EL_LEVER_CATALOG[k] = v          # shared dict object; V5 sees it too
        E.M0_EL_WEAK.setdefault(k, False)
        E.M_EL_FULL.setdefault(k, True)
        L.EL_LEVER_CATALOG[k] = v

    orig = E.attempt_empty_library_discovery_v4

    def expanded(task, mech, budget_ops, rng, evaluator=None, blind_id="UNBLINDED"):
        from cain.meta_v3 import ops as O
        if mech.get("el_graph_bfs") and task.get("domain") == "graph":
            for p in ext_graph.graph_bfs_space(task["out_type"]):
                r = O.evaluate(p, task)
                if r["solved"]:
                    return {"solved": True, "total_ops": r["ops"], "false_positives": 0,
                            "program_name": "GRAPH_BFS_AGG", "program": p}
        if mech.get("el_dynamic_schema") and task.get("domain") == "dynamic":
            for p in ext_dynamic.dynamic_space(task["out_type"]):
                r = O.evaluate(p, task)
                if r["solved"]:
                    return {"solved": True, "total_ops": r["ops"], "false_positives": 0,
                            "program_name": "DYNAMIC_SCHEMA", "program": p}
        if mech.get("el_automata_schema") and str(task.get("task_id", "")).startswith("at_"):
            for p in ext_automata.automata_space(task["out_type"]):
                r = O.evaluate(p, task)
                if r["solved"]:
                    return {"solved": True, "total_ops": r["ops"], "false_positives": 0,
                            "program_name": "AUTOMATA_SCHEMA", "program": p}
        return orig(task, mech, budget_ops, rng, evaluator=evaluator, blind_id=blind_id)

    L.attempt_empty_library_discovery_v4 = expanded
    E.ATTEMPT_EXPANDED = expanded
    return expanded
