# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The renku-pyomo-optimization contributors
"""LP / MILP example: DC optimal power flow on a PGLib-OPF case.

* LP:   DC-OPF (B-theta formulation) built by Egret.
* MILP: the same model with unit commitment: a binary on/off variable per
        generator, so a generator is either off (p = 0) or on with
        Pmin <= p <= Pmax.  This extension is ours; the data are unchanged.

Usage:
    python examples/lp_milp_dcopf.py                       # LP, case89_pegase, HiGHS + SCIP
    python examples/lp_milp_dcopf.py --milp                # MILP variant
    python examples/lp_milp_dcopf.py --case case300_ieee --solvers highs
"""

from __future__ import annotations

import argparse
import time

import pyomo.environ as pyo
from common import HEADER, find_case, solve
from egret.data.model_data import ModelData
from egret.models.dcopf import create_btheta_dcopf_model


def add_unit_commitment(model: pyo.ConcreteModel) -> int:
    """Turn generator output bounds into on/off (semi-continuous) constraints."""
    gens = [g for g in model.pg if not model.pg[g].fixed and (model.pg[g].ub or 0) > 0]
    model.u = pyo.Var(gens, domain=pyo.Binary, initialize=1)
    pmin = {g: model.pg[g].lb or 0.0 for g in gens}
    pmax = {g: model.pg[g].ub for g in gens}
    for g in gens:
        model.pg[g].setlb(min(0.0, pmin[g]))
    model.uc_min = pyo.Constraint(gens, rule=lambda m, g: m.pg[g] >= pmin[g] * m.u[g])
    model.uc_max = pyo.Constraint(gens, rule=lambda m, g: m.pg[g] <= pmax[g] * m.u[g])
    return len(gens)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--case", default="case89_pegase", help="PGLib-OPF case (default: case89_pegase)")
    parser.add_argument("--solvers", nargs="+", default=["highs", "scip"],
                        help="Pyomo solver names (default: highs scip)")
    parser.add_argument("--milp", action="store_true", help="add unit commitment (binary on/off)")
    parser.add_argument("--time-limit", type=float, default=300, help="seconds per solve (default: 300)")
    parser.add_argument("--tee", action="store_true", help="show solver output")
    args = parser.parse_args()

    path = find_case(args.case)
    problem = "MILP (DC-OPF + unit commitment)" if args.milp else "LP (DC-OPF)"
    print(f"Case:    {path}")
    print(f"Problem: {problem}\n")
    print(HEADER)

    md = ModelData.read(str(path))
    for solver in args.solvers:
        t0 = time.perf_counter()
        model, _ = create_btheta_dcopf_model(md)  # a fresh model for each solver
        if args.milp:
            add_unit_commitment(model)
        build = time.perf_counter() - t0
        try:
            result = solve(model, solver, time_limit=args.time_limit, tee=args.tee)
            print(f"{result.row()}   (model build {build:.2f} s)")
        except Exception as exc:  # keep going with the other solvers
            print(f"{solver:<8} ERROR    {exc}")


if __name__ == "__main__":
    main()
