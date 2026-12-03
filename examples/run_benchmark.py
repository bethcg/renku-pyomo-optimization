# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The renku-pyomo-optimization contributors
"""Batch run of the LP, MILP and NLP examples, for a non-interactive Renku job.

Solves each (case, problem, solver) combination below, prints one line per run
and a final table, and writes the results as CSV.

Usage:
    python examples/run_benchmark.py                      # default set
    python examples/run_benchmark.py --quick              # skip the slow global NLP solve
    python examples/run_benchmark.py --output results.csv
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import platform
import time
from pathlib import Path

from common import HEADER, find_case, read_case, solve
from egret.models.acopf import create_psv_acopf_model
from egret.models.dcopf import create_btheta_dcopf_model
from lp_milp_dcopf import add_unit_commitment

#: (case, problem, solver). Global NLP with SCIP is slow; it is skipped with --quick.
RUNS = [
    ("case89_pegase", "LP", "highs"),
    ("case89_pegase", "LP", "scip"),
    ("case89_pegase", "MILP", "highs"),
    ("case89_pegase", "MILP", "scip"),
    ("case1354_pegase", "LP", "highs"),
    ("case1354_pegase", "MILP", "highs"),
    ("case5_pjm", "NLP", "ipopt"),
    ("case118_ieee", "NLP", "ipopt"),
    ("case1354_pegase", "NLP", "ipopt"),
    ("case5_pjm", "NLP", "scip"),
]
SLOW = {("case5_pjm", "NLP", "scip")}


def build(md, problem: str):
    if problem == "NLP":
        model, _ = create_psv_acopf_model(md)
    else:
        model, _ = create_btheta_dcopf_model(md)
        if problem == "MILP":
            add_unit_commitment(model)
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="skip the slow global NLP solve with SCIP")
    parser.add_argument("--time-limit", type=float, default=600, help="seconds per solve (default: 600)")
    parser.add_argument("--output", type=Path, default=None,
                        help="CSV file (default: results/benchmark-<UTC timestamp>.csv in the current directory)")
    args = parser.parse_args()

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")
    output = args.output or Path("results") / f"benchmark-{stamp}.csv"
    runs = [r for r in RUNS if not (args.quick and r in SLOW)]
    print(f"PGLib-OPF benchmark, {len(runs)} runs, {platform.machine()}, started {stamp}\n", flush=True)

    rows, cache = [], {}
    for case, problem, solver in runs:
        if case not in cache:
            cache[case] = (find_case(case), read_case(find_case(case)))
        path, md = cache[case]
        t0 = time.perf_counter()
        model = build(md, problem)
        build_time = time.perf_counter() - t0
        try:
            res = solve(model, solver, time_limit=args.time_limit)
            row = dict(case=case, problem=problem, solver=solver, status=res.status,
                       termination=res.termination, objective=res.objective,
                       solve_time_s=round(res.solve_time, 3), build_time_s=round(build_time, 3))
        except Exception as exc:  # record the failure and continue
            row = dict(case=case, problem=problem, solver=solver, status="error",
                       termination=str(exc)[:80], objective=None, solve_time_s=None,
                       build_time_s=round(build_time, 3))
        rows.append(row)
        obj = f"{row['objective']:,.2f}" if row["objective"] is not None else "n/a"
        print(f"[{len(rows)}/{len(runs)}] {case:<16} {problem:<5} {solver:<6} "
              f"{row['termination']:<16} {obj:>14}  {row['solve_time_s']} s", flush=True)

    print(f"\n{'case':<16} {'problem':<8} {HEADER}")
    for r in rows:
        obj = f"{r['objective']:,.2f}" if r["objective"] is not None else "n/a"
        t = f"{r['solve_time_s']:.2f}" if r["solve_time_s"] is not None else "n/a"
        print(f"{r['case']:<16} {r['problem']:<8} {r['solver']:<8} {r['status']:<8} "
              f"{r['termination']:<16} {obj:>14} {t:>9}")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nResults written to {output.resolve()}")


if __name__ == "__main__":
    main()
