# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The renku-pyomo-optimization contributors
"""NLP example: AC optimal power flow on a PGLib-OPF case.

The AC-OPF (polar voltage formulation, built by Egret) is a non-convex NLP.

* Ipopt finds a locally optimal solution quickly, even for large cases.
* SCIP solves it to global optimality (spatial branch-and-bound); this is only
  practical for small cases: case5_pjm takes about 1.5 minutes on 1 CPU in a
  RenkuLab session, case14_ieee several minutes (raise --time-limit).

Usage:
    python examples/nlp_acopf.py                          # case5_pjm, Ipopt + SCIP
    python examples/nlp_acopf.py --case case118_ieee --solvers ipopt
"""

from __future__ import annotations

import argparse
import time

from common import HEADER, find_case, read_case, solve
from egret.models.acopf import create_psv_acopf_model


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--case", default="case5_pjm", help="PGLib-OPF case (default: case5_pjm)")
    parser.add_argument("--solvers", nargs="+", default=["ipopt", "scip"],
                        help="Pyomo solver names (default: ipopt scip)")
    parser.add_argument("--time-limit", type=float, default=300, help="seconds per solve (default: 300)")
    parser.add_argument("--tee", action="store_true", help="show solver output")
    args = parser.parse_args()

    path = find_case(args.case)
    print(f"Case:    {path}")
    print("Problem: NLP (AC-OPF, polar formulation)\n")
    print(HEADER)

    md = read_case(path)
    for solver in args.solvers:
        t0 = time.perf_counter()
        model, _ = create_psv_acopf_model(md)  # a fresh model for each solver
        build = time.perf_counter() - t0
        try:
            result = solve(model, solver, time_limit=args.time_limit, tee=args.tee)
            print(f"{result.row()}   (model build {build:.2f} s)")
        except Exception as exc:  # keep going with the other solvers
            print(f"{solver:<8} ERROR    {exc}")


if __name__ == "__main__":
    main()
