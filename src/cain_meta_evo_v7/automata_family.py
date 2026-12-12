"""Automata / state-transition family: a fourth structural family.

Used to test whether the prior transfers to a family it was not designed for.
Tasks are represented on sequential inputs but are grouped under `at_*` ids.
"""
from __future__ import annotations

import random

from cain.ksr81r import domains as D

DOMAIN = "sequential"  # reuse the sequential input generator & novelty battery


def _states(xs, mult=3, mod=7):
    s, out = 0, []
    for x in xs:
        s = (s * mult + x) % mod
        out.append(s)
    return out


def _transitions(st):
    return sum(1 for i in range(1, len(st)) if st[i] != st[i - 1])


def _longest_run(st):
    best = cur = 1
    for i in range(1, len(st)):
        cur = cur + 1 if st[i] == st[i - 1] else 1
        best = max(best, cur)
    return best


def _freq_max(st):
    return max(st.count(s) for s in set(st)) if st else 0


def _cycle_len(st):
    seen = {}
    for i, s in enumerate(st):
        if s in seen:
            return i - seen[s]
        seen[s] = i
    return 0


TASKS = [
    {"id": "at_final_state", "tier": 2, "fn": lambda xs: _states(xs)[-1]},
    {"id": "at_distinct_states", "tier": 3, "fn": lambda xs: len(set(_states(xs)))},
    {"id": "at_transitions", "tier": 3, "fn": lambda xs: _transitions(_states(xs))},
    {"id": "at_longest_run", "tier": 3, "fn": lambda xs: _longest_run(_states(xs))},
    {"id": "at_freq_max", "tier": 3, "fn": lambda xs: _freq_max(_states(xs))},
    {"id": "at_sum_states", "tier": 2, "fn": lambda xs: sum(_states(xs))},
    {"id": "at_even_count", "tier": 3, "fn": lambda xs: sum(1 for s in _states(xs) if s % 2 == 0)},
    {"id": "at_cycle_len", "tier": 4, "fn": lambda xs: _cycle_len(_states(xs))},
]


def build_automata_tasks(seed: int) -> list[dict]:
    tasks = []
    for sp in TASKS:
        r_tr = random.Random(f"at|tr|{sp['id']}|{seed}")
        r_va = random.Random(f"at|va|{sp['id']}|{seed}")
        r_te = random.Random(f"at|te|{sp['id']}|{seed}")
        r_hi = random.Random(f"at|hi|{sp['id']}|{seed + 77777}")
        tr_in = [D.gen_input("sequential", r_tr, "train") for _ in range(6)]
        va_in = [D.gen_input("sequential", r_va, "val") for _ in range(5)]
        te_in = [D.gen_input("sequential", r_te, "test") for _ in range(6)]
        hi_in = [D.gen_input("sequential", r_hi, "test") for _ in range(8)]
        adv_in = D.gen_adversarial_inputs("sequential")
        fn = lambda inp: sp["fn"](inp[0])
        tasks.append({
            "task_id": sp["id"], "domain": DOMAIN, "tier": sp["tier"], "out_type": "int",
            "train": [(x, fn(x)) for x in tr_in],
            "val": [(x, fn(x)) for x in va_in],
            "adv": [(x, fn(x)) for x in adv_in],
            "test": [(x, fn(x)) for x in te_in],
            "hidden_eval": [(x, fn(x)) for x in hi_in],
        })
    return tasks


if __name__ == "__main__":
    for t in build_automata_tasks(1):
        print(t["task_id"], t["train"][0][1])
