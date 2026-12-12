"""Graph BFS-aggregation schema: a genuinely new primitive family.

The existing engine has FIXPOINT_ITER neighborhood relaxations (min/max/sum of
neighbors) but no BFS-distance aggregation.  That is why the graph_structural
family floors.  This module adds a first-class `GRAPH_BFS_AGG` program kind and
a finite schema space over aggregation operators.
"""
from __future__ import annotations

import hashlib
import json

from cain.ksr81r import micro_ir as IR


INF = 99


def _bfs(adj, src):
    n = len(adj)
    dist = [INF] * n
    dist[src] = 0
    q = [src]
    while q:
        u = q.pop(0)
        for v in adj[u]:
            if dist[v] == INF:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def run_graph_bfs(prog, inp):
    adj, vals, src = inp
    d = _bfs(adj, src)
    agg = prog.get("agg", "count")
    if agg == "dist_vec":
        return d
    reach = [(di, v) for di, v in zip(d, vals) if di < INF]
    if agg == "far_max":
        return max([v for di, v in reach if di >= 3] or [-999])
    if agg == "count":
        return sum(1 for di, _ in reach)
    if agg == "diameter":
        return max([di for di, _ in reach] or [0])
    if agg == "component_min":
        return min([v for _, v in reach] or [0])
    if agg == "component_max":
        return max([v for _, v in reach] or [0])
    if agg == "two_hop":
        return sum(1 for di in d if di == 2)
    if agg == "sum":
        return sum(v for _, v in reach)
    raise ValueError(agg)


_PREV = None
_INSTALLED = False


def install():
    global _PREV, _INSTALLED
    if _INSTALLED:
        return
    from cain.meta_v3 import ext4
    ext4.install()
    _PREV = IR.run_micro_program

    def run_micro_program(prog, inp, lib_map=None):
        if prog.get("kind") == "GRAPH_BFS_AGG":
            return run_graph_bfs(prog, inp)
        return _PREV(prog, inp, lib_map)

    IR.run_micro_program = run_micro_program
    _INSTALLED = True


def graph_bfs_space(out_type: str) -> list[dict]:
    aggs = ("dist_vec",) if out_type == "list" else (
        "far_max", "count", "diameter", "component_min", "component_max", "two_hop", "sum")
    return [{"kind": "GRAPH_BFS_AGG", "agg": a,
             "family_tag": "graph_bfs", "step_tag": f"bfs_{a}"} for a in aggs]


def program_hash(prog):
    return hashlib.sha256(json.dumps(prog, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()[:16]
