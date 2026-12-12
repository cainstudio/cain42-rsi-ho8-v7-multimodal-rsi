"""Dynamic / nonstationary stream schema: a new primitive family.

The existing engine solves only ~2/8 dynamic-structural tasks even with all
levers on, because it lacks regime/persistence/drawdown schemas.  This module
adds `DYNAMIC_SCHEMA` with a finite aggregation space.
"""
from __future__ import annotations

import hashlib
import json

from cain.ksr81r import micro_ir as IR
from cain.meta_evo_v7 import ext_graph


def _regime(stream, p):
    s, out = 0, []
    for x in stream:
        if x >= p:
            s = 1
        elif x <= -p:
            s = 0
        out.append(s)
    return out


def run_dynamic(prog, inp):
    stream, p = inp[0], inp[1]
    agg = prog.get("agg", "range")
    if agg == "regime_transitions":
        r = _regime(stream, p)
        return sum(1 for i in range(1, len(r)) if r[i] != r[i - 1])
    if agg == "above_persistence":
        best = cur = 0
        for x in stream:
            if x >= p:
                cur += 1
                best = max(best, cur)
            else:
                cur = 0
        return best
    if agg == "drawdown":
        pk, dd = stream[0], 0
        for x in stream:
            if x > pk:
                pk = x
            if pk - x > dd:
                dd = pk - x
        return dd
    if agg == "abs_sum":
        return sum(abs(x) for x in stream)
    if agg == "residual_max":
        return max(abs(x - p) for x in stream)
    if agg == "shock_count":
        return sum(1 for x in stream if abs(x) > p)
    if agg == "range":
        return max(stream) - min(stream)
    if agg == "regime_above_count":
        return sum(_regime(stream, p))
    raise ValueError(agg)


_PREV = None
_INSTALLED = False


def install():
    global _PREV, _INSTALLED
    if _INSTALLED:
        return
    ext_graph.install()
    _PREV = IR.run_micro_program

    def run_micro_program(prog, inp, lib_map=None):
        if prog.get("kind") == "DYNAMIC_SCHEMA":
            return run_dynamic(prog, inp)
        return _PREV(prog, inp, lib_map)

    IR.run_micro_program = run_micro_program
    _INSTALLED = True


def dynamic_space(out_type: str = "int") -> list[dict]:
    aggs = ("regime_transitions", "above_persistence", "drawdown", "abs_sum",
            "residual_max", "shock_count", "range", "regime_above_count")
    return [{"kind": "DYNAMIC_SCHEMA", "agg": a,
             "family_tag": "dynamic", "step_tag": f"dyn_{a}"} for a in aggs]


def program_hash(prog):
    return hashlib.sha256(json.dumps(prog, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()[:16]
