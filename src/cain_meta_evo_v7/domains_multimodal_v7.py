#!/usr/bin/env python3
"""CAIN-42 RSI-HO-8 / V7 — Multimodal Non-1D-List Benchmark & Strict Partition Architecture.

Introduces 3 genuinely non-1D-list problem modalities (structurally incompatible with
V6's 1D integer-list primitives) alongside held-out 1D/adversarial domains and a
strictly disjoint 4-modality Partition-2 validation suite:

  NON-LIST CONFIRMATORY MODALITIES (Partition 3-MM, 24 tasks):
    1. grid_2d_cellular_planning        (list[list[int]], 8 tasks)
    2. tree_dag_structural_reasoning    (recursive dict{"v": int, "c": list}, 8 tasks)
    3. string_grammar_error_correction  (str, 8 tasks)

  HELD-OUT 1D/ADVERSARIAL CONFIRMATORY DOMAINS (Partition 3-1D, 16 tasks):
    4. adversarial_nonstationary        (list[int], 8 tasks from V5/V6)
    5. causal_counterfactual            (list[int], 8 tasks from V5/V6)

  DISJOINT PARTITION-2 MULTIMODAL VALIDATION SUITE (12 tasks, 3 per modality):
    - val_grid_2d (3 tasks), val_tree_dag (3 tasks), val_string_grammar (3 tasks),
      val_1d_signal_game (3 tasks) — ZERO task-function overlap with Partition 3!

Every task has strictly separated (train: 5, adv: 4, test: 4, hidden_eval: 8) splits.
"""
from __future__ import annotations

import pathlib
import random
import sys
from collections import deque
from typing import Any, Callable

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v6 import domains_3partition_v6 as D6


# ==============================================================================
# MODALITY 1: 2D GRIDS & CELLULAR PLANNING (list[list[int]])
# ==============================================================================
def _g2d_row_max_sum(g: list[list[int]]) -> int:
    return sum(max(row) for row in g if row)

def _g2d_col_max_sum(g: list[list[int]]) -> int:
    if not g or not g[0]:
        return 0
    cols = len(g[0])
    return sum(max(g[r][c] for r in range(len(g))) for c in range(cols))

def _g2d_main_diag_trace(g: list[list[int]]) -> int:
    n = min(len(g), len(g[0]) if g else 0)
    return sum(g[i][i] for i in range(n))

def _g2d_pos_components(g: list[list[int]]) -> int:
    R, C = len(g), (len(g[0]) if g else 0)
    vis = [[False] * C for _ in range(R)]
    comps = 0
    for r in range(R):
        for c in range(C):
            if g[r][c] > 0 and not vis[r][c]:
                comps += 1
                q = deque([(r, c)])
                vis[r][c] = True
                while q:
                    cr, cc = q.popleft()
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < R and 0 <= nc < C and not vis[nr][nc] and g[nr][nc] > 0:
                            vis[nr][nc] = True
                            q.append((nr, nc))
    return comps

def _g2d_local_peaks(g: list[list[int]]) -> int:
    R, C = len(g), (len(g[0]) if g else 0)
    cnt = 0
    for r in range(R):
        for c in range(C):
            v = g[r][c]
            ok = True
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and g[nr][nc] >= v:
                    ok = False
                    break
            if ok:
                cnt += 1
    return cnt

def _g2d_border_minus_interior(g: list[list[int]]) -> int:
    R, C = len(g), (len(g[0]) if g else 0)
    b = inter = 0
    for r in range(R):
        for c in range(C):
            if r == 0 or r == R - 1 or c == 0 or c == C - 1:
                b += g[r][c]
            else:
                inter += g[r][c]
    return b - inter

def _g2d_monotone_rows(g: list[list[int]]) -> int:
    return sum(1 for row in g if all(row[i] <= row[i + 1] for i in range(len(row) - 1)))

def _g2d_dp_min_path(g: list[list[int]]) -> int:
    R, C = len(g), (len(g[0]) if g else 0)
    if R == 0 or C == 0:
        return 0
    dp = [[0] * C for _ in range(R)]
    dp[0][0] = g[0][0]
    for c in range(1, C):
        dp[0][c] = dp[0][c - 1] + g[0][c]
    for r in range(1, R):
        dp[r][0] = dp[r - 1][0] + g[r][0]
    for r in range(1, R):
        for c in range(1, C):
            dp[r][c] = g[r][c] + min(dp[r - 1][c], dp[r][c - 1])
    return dp[R - 1][C - 1]

# Disjoint Partition-2 validation 2D tasks
def _val_g2d_total_sum(g: list[list[int]]) -> int:
    return sum(sum(row) for row in g)

def _val_g2d_neg_count(g: list[list[int]]) -> int:
    return sum(1 for row in g for v in row if v < 0)

def _val_g2d_max_cell(g: list[list[int]]) -> int:
    return max(v for row in g for v in row)


GRID_2D_SPECS: list[dict[str, Any]] = [
    {"id": "g2d_row_max_sum", "domain": "grid_2d_cellular_planning", "modality": "grid_2d", "tier": 3, "fn": _g2d_row_max_sum},
    {"id": "g2d_col_max_sum", "domain": "grid_2d_cellular_planning", "modality": "grid_2d", "tier": 3, "fn": _g2d_col_max_sum},
    {"id": "g2d_main_diag_trace", "domain": "grid_2d_cellular_planning", "modality": "grid_2d", "tier": 2, "fn": _g2d_main_diag_trace},
    {"id": "g2d_pos_components", "domain": "grid_2d_cellular_planning", "modality": "grid_2d", "tier": 4, "fn": _g2d_pos_components},
    {"id": "g2d_local_peaks", "domain": "grid_2d_cellular_planning", "modality": "grid_2d", "tier": 4, "fn": _g2d_local_peaks},
    {"id": "g2d_border_minus_interior", "domain": "grid_2d_cellular_planning", "modality": "grid_2d", "tier": 3, "fn": _g2d_border_minus_interior},
    {"id": "g2d_monotone_rows", "domain": "grid_2d_cellular_planning", "modality": "grid_2d", "tier": 3, "fn": _g2d_monotone_rows},
    {"id": "g2d_dp_min_path", "domain": "grid_2d_cellular_planning", "modality": "grid_2d", "tier": 4, "fn": _g2d_dp_min_path},
]

VAL_GRID_2D_SPECS: list[dict[str, Any]] = [
    {"id": "val_g2d_total_sum", "domain": "val_grid_2d", "modality": "grid_2d", "tier": 2, "fn": _val_g2d_total_sum},
    {"id": "val_g2d_neg_count", "domain": "val_grid_2d", "modality": "grid_2d", "tier": 2, "fn": _val_g2d_neg_count},
    {"id": "val_g2d_max_cell", "domain": "val_grid_2d", "modality": "grid_2d", "tier": 2, "fn": _val_g2d_max_cell},
]


# ==============================================================================
# MODALITY 2: RECURSIVE TREES / AST STRUCTURAL REASONING (dict{"v": int, "c": list})
# ==============================================================================
def _tree_height(t: dict[str, Any]) -> int:
    ch = t["c"]
    return 1 if not ch else 1 + max(_tree_height(u) for u in ch)

def _tree_leaf_count(t: dict[str, Any]) -> int:
    ch = t["c"]
    return 1 if not ch else sum(_tree_leaf_count(u) for u in ch)

def _tree_total_sum(t: dict[str, Any]) -> int:
    return int(t["v"]) + sum(_tree_total_sum(u) for u in t["c"])

def _tree_max_root_leaf_sum(t: dict[str, Any]) -> int:
    ch = t["c"]
    return int(t["v"]) if not ch else int(t["v"]) + max(_tree_max_root_leaf_sum(u) for u in ch)

def _tree_max_subtree_sum(t: dict[str, Any]) -> int:
    best = [-10**9]
    def dfs(u: dict[str, Any]) -> int:
        s = int(u["v"]) + sum(dfs(w) for w in u["c"])
        if s > best[0]:
            best[0] = s
        return s
    dfs(t)
    return best[0]

def _tree_pos_node_count(t: dict[str, Any]) -> int:
    return (1 if int(t["v"]) > 0 else 0) + sum(_tree_pos_node_count(u) for u in t["c"])

def _tree_max_branching(t: dict[str, Any]) -> int:
    ch = t["c"]
    return max([len(ch)] + [_tree_max_branching(u) for u in ch])

def _tree_depth_weighted_sum(t: dict[str, Any], depth: int = 1) -> int:
    return depth * int(t["v"]) + sum(_tree_depth_weighted_sum(u, depth + 1) for u in t["c"])

# Disjoint Partition-2 validation tree tasks
def _val_tree_node_count(t: dict[str, Any]) -> int:
    return 1 + sum(_val_tree_node_count(u) for u in t["c"])

def _val_tree_max_val(t: dict[str, Any]) -> int:
    return max([int(t["v"])] + [_val_tree_max_val(u) for u in t["c"]])

def _val_tree_min_leaf_val(t: dict[str, Any]) -> int:
    ch = t["c"]
    return int(t["v"]) if not ch else min(_val_tree_min_leaf_val(u) for u in ch)


TREE_DAG_SPECS: list[dict[str, Any]] = [
    {"id": "tree_height", "domain": "tree_dag_structural_reasoning", "modality": "tree_dag", "tier": 3, "fn": _tree_height},
    {"id": "tree_leaf_count", "domain": "tree_dag_structural_reasoning", "modality": "tree_dag", "tier": 3, "fn": _tree_leaf_count},
    {"id": "tree_total_sum", "domain": "tree_dag_structural_reasoning", "modality": "tree_dag", "tier": 2, "fn": _tree_total_sum},
    {"id": "tree_max_root_leaf_sum", "domain": "tree_dag_structural_reasoning", "modality": "tree_dag", "tier": 4, "fn": _tree_max_root_leaf_sum},
    {"id": "tree_max_subtree_sum", "domain": "tree_dag_structural_reasoning", "modality": "tree_dag", "tier": 4, "fn": _tree_max_subtree_sum},
    {"id": "tree_pos_node_count", "domain": "tree_dag_structural_reasoning", "modality": "tree_dag", "tier": 3, "fn": _tree_pos_node_count},
    {"id": "tree_max_branching", "domain": "tree_dag_structural_reasoning", "modality": "tree_dag", "tier": 3, "fn": _tree_max_branching},
    {"id": "tree_depth_weighted_sum", "domain": "tree_dag_structural_reasoning", "modality": "tree_dag", "tier": 4, "fn": _tree_depth_weighted_sum},
]

VAL_TREE_DAG_SPECS: list[dict[str, Any]] = [
    {"id": "val_tree_node_count", "domain": "val_tree_dag", "modality": "tree_dag", "tier": 2, "fn": _val_tree_node_count},
    {"id": "val_tree_max_val", "domain": "val_tree_dag", "modality": "tree_dag", "tier": 2, "fn": _val_tree_max_val},
    {"id": "val_tree_min_leaf_val", "domain": "val_tree_dag", "modality": "tree_dag", "tier": 3, "fn": _val_tree_min_leaf_val},
]


# ==============================================================================
# MODALITY 3: SYMBOLIC STRING GRAMMAR & ERROR CORRECTION (str)
# ==============================================================================
def _str_bracket_max_depth(s: str) -> int:
    cur = best = 0
    for ch in s:
        if ch in "([a":
            cur += 1
            if cur > best:
                best = cur
        elif ch in ")]b":
            cur = max(0, cur - 1)
    return best

def _str_palindrome_mismatches(s: str) -> int:
    n = len(s)
    return sum(1 for i in range(n // 2) if s[i] != s[n - 1 - i])

def _str_rle_segments(s: str) -> int:
    if not s:
        return 0
    return 1 + sum(1 for i in range(1, len(s)) if s[i] != s[i - 1])

def _str_longest_alt_run(s: str) -> int:
    if not s:
        return 0
    best = cur = 1
    for i in range(1, len(s)):
        if s[i] != s[i - 1]:
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 1
    return best

def _str_hamming_to_sorted(s: str) -> int:
    ss = "".join(sorted(s))
    return sum(1 for a, b in zip(s, ss) if a != b)

def _str_unique_bigrams(s: str) -> int:
    return len({s[i:i + 2] for i in range(len(s) - 1)})

def _str_ab_prefix_excess(s: str) -> int:
    cur = best = 0
    for ch in s:
        if ch == "a":
            cur += 1
            if cur > best:
                best = cur
        elif ch == "b":
            cur -= 1
    return best

def _str_parity_error_count(s: str) -> int:
    return sum(1 for ch in s if (ord(ch) & 1) == 1)

# Disjoint Partition-2 validation string tasks
def _val_str_unique_chars(s: str) -> int:
    return len(set(s))

def _val_str_vowel_count(s: str) -> int:
    return sum(1 for ch in s if ch in "aeiou")

def _val_str_repeat_adj(s: str) -> int:
    return sum(1 for i in range(1, len(s)) if s[i] == s[i - 1])


STRING_GRAMMAR_SPECS: list[dict[str, Any]] = [
    {"id": "str_bracket_max_depth", "domain": "string_grammar_error_correction", "modality": "string_grammar", "tier": 4, "fn": _str_bracket_max_depth},
    {"id": "str_palindrome_mismatches", "domain": "string_grammar_error_correction", "modality": "string_grammar", "tier": 3, "fn": _str_palindrome_mismatches},
    {"id": "str_rle_segments", "domain": "string_grammar_error_correction", "modality": "string_grammar", "tier": 3, "fn": _str_rle_segments},
    {"id": "str_longest_alt_run", "domain": "string_grammar_error_correction", "modality": "string_grammar", "tier": 3, "fn": _str_longest_alt_run},
    {"id": "str_hamming_to_sorted", "domain": "string_grammar_error_correction", "modality": "string_grammar", "tier": 4, "fn": _str_hamming_to_sorted},
    {"id": "str_unique_bigrams", "domain": "string_grammar_error_correction", "modality": "string_grammar", "tier": 3, "fn": _str_unique_bigrams},
    {"id": "str_ab_prefix_excess", "domain": "string_grammar_error_correction", "modality": "string_grammar", "tier": 4, "fn": _str_ab_prefix_excess},
    {"id": "str_parity_error_count", "domain": "string_grammar_error_correction", "modality": "string_grammar", "tier": 2, "fn": _str_parity_error_count},
]

VAL_STRING_GRAMMAR_SPECS: list[dict[str, Any]] = [
    {"id": "val_str_unique_chars", "domain": "val_string_grammar", "modality": "string_grammar", "tier": 2, "fn": _val_str_unique_chars},
    {"id": "val_str_vowel_count", "domain": "val_string_grammar", "modality": "string_grammar", "tier": 2, "fn": _val_str_vowel_count},
    {"id": "val_str_repeat_adj", "domain": "val_string_grammar", "modality": "string_grammar", "tier": 2, "fn": _val_str_repeat_adj},
]


# ==============================================================================
# STRUCTURAL INPUT GENERATORS (RICH ADVERSARIAL SPLITS FOR 0 FALSE POSITIVES)
# ==============================================================================
def _gen_grid(rng: random.Random, rows: int, cols: int, lo: int = -4, hi: int = 6) -> list[list[int]]:
    return [[rng.randint(lo, hi) for _ in range(cols)] for _ in range(rows)]

def _gen_tree(rng: random.Random, max_depth: int, cur_depth: int = 0) -> dict[str, Any]:
    val = rng.randint(-5, 8)
    if cur_depth >= max_depth:
        return {"v": val, "c": []}
    k = rng.randint(0 if cur_depth > 0 else 1, 3)
    return {"v": val, "c": [_gen_tree(rng, max_depth, cur_depth + 1) for _ in range(k)]}

def _gen_string(rng: random.Random, length: int, alphabet: str = "abcd()") -> str:
    return "".join(rng.choice(alphabet) for _ in range(length))


def build_multimodal_task(domain: str, spec: dict[str, Any], seed: int, tag: str) -> dict[str, Any]:
    """Build a strictly split (train, adv, test, hidden_eval) task for any of the 4 modalities."""
    if domain in ("adversarial_nonstationary", "causal_counterfactual", "discrete_signal_filtering", "combinatorial_games_invariants"):
        t = D6.build_task_v6(domain, spec, seed, tag)
        t["modality"] = "list_1d"
        return t

    fn: Callable[[Any], int] = spec["fn"]
    mod = spec["modality"]
    rng_tr = random.Random(f"v7|tr|{tag}|{domain}|{spec['id']}|{seed}")
    rng_te = random.Random(f"v7|te|{tag}|{domain}|{spec['id']}|{seed}")
    rng_hi = random.Random(f"v7|hi|{tag}|{domain}|{spec['id']}|{seed}")

    if mod == "grid_2d":
        train_in = [_gen_grid(rng_tr, rng_tr.randint(3, 4), rng_tr.randint(3, 5)) for _ in range(5)]
        adv_in = [
            [[1, 0, 2], [0, -3, 0], [4, 0, 5]],
            [[-2, -1, 0, 3], [5, 4, 2, 1], [0, 0, 0, 0]],
            [[3, 1, 4, 1], [5, 9, 2, 6], [5, 3, 5, 8], [1, 2, 3, 4]],
            [[-4, -2, -5], [-1, -3, -2], [-6, -1, -4]],
        ]
        test_in = [_gen_grid(rng_te, rng_te.randint(3, 5), rng_te.randint(3, 5)) for _ in range(4)]
        hi_in = [_gen_grid(rng_hi, rng_hi.randint(3, 5), rng_hi.randint(3, 5), -6, 9) for _ in range(8)]

    elif mod == "tree_dag":
        train_in = [_gen_tree(rng_tr, rng_tr.randint(2, 3)) for _ in range(5)]
        adv_in = [
            {"v": 3, "c": []},
            {"v": -2, "c": [{"v": 5, "c": [{"v": -1, "c": []}, {"v": 4, "c": []}]}, {"v": -3, "c": []}]},
            {"v": 1, "c": [{"v": 2, "c": []}, {"v": 3, "c": []}, {"v": 4, "c": []}, {"v": -5, "c": []}]},
            {"v": -4, "c": [{"v": -1, "c": [{"v": -2, "c": [{"v": 6, "c": []}]}]}]},
        ]
        test_in = [_gen_tree(rng_te, rng_te.randint(2, 4)) for _ in range(4)]
        hi_in = [_gen_tree(rng_hi, rng_hi.randint(2, 4)) for _ in range(8)]

    elif mod == "string_grammar":
        train_in = [_gen_string(rng_tr, rng_tr.randint(7, 12), "abcde()") for _ in range(5)]
        adv_in = [
            "aabbbaaa",
            "((a)b)((c))",
            "abccba",
            "dcbaabcd",
        ]
        test_in = [_gen_string(rng_te, rng_te.randint(7, 13), "abcde()") for _ in range(4)]
        hi_in = [_gen_string(rng_hi, rng_hi.randint(8, 14), "abcde()[]") for _ in range(8)]
    else:
        raise ValueError(f"Unknown modality: {mod}")

    return {
        "task_id": f"{domain}:{spec['id']}:{tag}:{seed}",
        "spec_id": spec["id"],
        "domain": domain,
        "modality": mod,
        "tier": spec["tier"],
        "train": [(x, fn(x)) for x in train_in],
        "adv": [(x, fn(x)) for x in adv_in],
        "test": [(x, fn(x)) for x in test_in],
        "hidden_eval": [(x, fn(x)) for x in hi_in],
    }


# ==============================================================================
# PARTITION REGISTRIES (STRICT ZERO OVERLAP)
# ==============================================================================
CONFIRMATORY_NONLIST_3 = (
    "grid_2d_cellular_planning",
    "tree_dag_structural_reasoning",
    "string_grammar_error_correction",
)
CONFIRMATORY_1D_2 = (
    "adversarial_nonstationary",
    "causal_counterfactual",
)
CONFIRMATORY_MULTIMODAL_5 = CONFIRMATORY_NONLIST_3 + CONFIRMATORY_1D_2

VALIDATION_MULTIMODAL_4 = (
    "val_grid_2d",
    "val_tree_dag",
    "val_string_grammar",
    "discrete_signal_filtering",
)


def list_specs_v7(domain: str) -> list[dict[str, Any]]:
    if domain == "grid_2d_cellular_planning":
        return list(GRID_2D_SPECS)
    if domain == "tree_dag_structural_reasoning":
        return list(TREE_DAG_SPECS)
    if domain == "string_grammar_error_correction":
        return list(STRING_GRAMMAR_SPECS)
    if domain == "val_grid_2d":
        return list(VAL_GRID_2D_SPECS)
    if domain == "val_tree_dag":
        return list(VAL_TREE_DAG_SPECS)
    if domain == "val_string_grammar":
        return list(VAL_STRING_GRAMMAR_SPECS)
    return list(D6.list_domain_specs_v6(domain))


def draw_multimodal_probes(
    seed: int,
    gen: int,
    domains: tuple[str, ...] = VALIDATION_MULTIMODAL_4,
    n_probes: int = 8,
    tag: str = "v7val",
) -> list[dict[str, Any]]:
    """Draw balanced multi-modality probes strictly from Partition-2 validation domains."""
    rng = random.Random(f"v7|probes|{tag}|{seed}|g{gen}|{'_'.join(domains)}")
    by_dom: dict[str, list[dict[str, Any]]] = {}
    for dom in domains:
        sps = list_specs_v7(dom)
        rng.shuffle(sps)
        by_dom[dom] = sps
    out: list[dict[str, Any]] = []
    idx = 0
    while len(out) < n_probes and any(by_dom.values()):
        d = domains[idx % len(domains)]
        idx += 1
        if by_dom[d]:
            sp = by_dom[d].pop(0)
            out.append(build_multimodal_task(d, sp, seed + 71000 + gen * 83 + len(out), f"{tag}_g{gen}"))
    return out
