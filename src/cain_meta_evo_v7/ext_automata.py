"""Automata schema: first-class state-transition program family."""
from __future__ import annotations

import hashlib
import json

from cain.ksr81r import micro_ir as IR
from cain.meta_evo_v7 import ext_dynamic


def _states(xs, mult=3, mod=7):
    s, out = 0, []
    for x in xs:
        s = (s * mult + x) % mod
        out.append(s)
    return out


def run_automata(prog, inp):
    st = _states(inp[0])
    agg = prog.get("agg", "final")
    if agg == "final":
        return st[-1]
    if agg == "distinct":
        return len(set(st))
    if agg == "transitions":
        return sum(1 for i in range(1, len(st)) if st[i] != st[i - 1])
    if agg == "longest_run":
        best = cur = 1
        for i in range(1, len(st)):
            cur = cur + 1 if st[i] == st[i - 1] else 1
            best = max(best, cur)
        return best
    if agg == "freq_max":
        return max(st.count(s) for s in set(st)) if st else 0
    if agg == "sum":
        return sum(st)
    if agg == "even_count":
        return sum(1 for s in st if s % 2 == 0)
    if agg == "cycle_len":
        seen = {}
        for i, s in enumerate(st):
            if s in seen:
                return i - seen[s]
            seen[s] = i
        return 0
    raise ValueError(agg)


_PREV = None
_INSTALLED = False


def install():
    global _PREV, _INSTALLED
    if _INSTALLED:
        return
    ext_dynamic.install()
    _PREV = IR.run_micro_program

    def run_micro_program(prog, inp, lib_map=None):
        if prog.get("kind") == "AUTOMATA_SCHEMA":
            return run_automata(prog, inp)
        return _PREV(prog, inp, lib_map)

    IR.run_micro_program = run_micro_program
    _INSTALLED = True


def automata_space(out_type: str = "int") -> list[dict]:
    aggs = ("final", "distinct", "transitions", "longest_run",
            "freq_max", "sum", "even_count", "cycle_len")
    return [{"kind": "AUTOMATA_SCHEMA", "agg": a,
             "family_tag": "automata", "step_tag": f"auto_{a}"} for a in aggs]


def program_hash(prog):
    return hashlib.sha256(json.dumps(prog, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()[:16]
