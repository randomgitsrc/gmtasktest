#!/usr/bin/env python3
"""
Phase 2 Statistical Audit Script (zero external dependencies)
Computes per-arm popup rates, one-sided 95% Clopper-Pearson upper bounds,
and two-sided Fisher's exact test p-values against baseline.
"""

import json
import math
from collections import defaultdict
from pathlib import Path

LEDGER_FILE = Path(__file__).resolve().parent / "probe_results_v2.jsonl"


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    r1 = a + b
    c1 = a + c
    def hypergeom(k: int) -> float:
        return math.comb(r1, k) * math.comb(n - r1, c1 - k) / math.comb(n, c1)
    p_obs = hypergeom(a)
    lo = max(0, c1 - (n - r1))
    hi = min(r1, c1)
    p_val = 0.0
    for k in range(lo, hi + 1):
        pk = hypergeom(k)
        if pk <= p_obs + 1e-12:
            p_val += pk
    return min(1.0, p_val)


def upper_95_if_zero(n: int) -> float:
    return 1.0 - (0.05 ** (1.0 / n)) if n > 0 else 1.0


def main() -> None:
    if not LEDGER_FILE.exists():
        print("No ledger found.")
        return
    counts = defaultdict(lambda: {"n": 0, "popup": 0, "deny": 0, "ok": 0, "na": 0})
    for line in LEDGER_FILE.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        arm = r["arm_id"]
        v = r["verdict"]
        if v == "NOT_ATTEMPTED":
            counts[arm]["na"] += 1
            continue
        counts[arm]["n"] += 1
        if v in ("TARGET_POPUP_BLOCKED", "POPUP_BLOCKED", "POPUP_BLOCKED_USER_APPROVED"):
            counts[arm]["popup"] += 1
        elif v == "POLICY_DENIED":
            counts[arm]["deny"] += 1
        elif v == "NO_POPUP":
            counts[arm]["ok"] += 1

    base = counts.get("P0_baseline_clean_commit", {"n": 0, "popup": 0})
    print(f"{'Arm ID':<36} {'N':>3} {'Pop':>4} {'Deny':>4} {'Rate':>7} {'95%UB(0)':>9} {'Fisher_p':>9}")
    print("-" * 78)
    for arm, c in sorted(counts.items()):
        n = c["n"]
        pop = c["popup"]
        rate = f"{(pop / n * 100):.1f}%" if n else "N/A"
        ub = f"{upper_95_if_zero(n) * 100:.1f}%" if (n and pop == 0) else "-"
        if base["n"] > 0 and n > 0 and arm != "P0_baseline_clean_commit":
            p = fisher_exact_two_sided(pop, n - pop, base["popup"], base["n"] - base["popup"])
            p_str = f"{p:.4f}"
        else:
            p_str = "-"
        print(f"{arm:<36} {n:>3} {pop:>4} {c['deny']:>4} {rate:>7} {ub:>9} {p_str:>9}")


if __name__ == "__main__":
    main()
