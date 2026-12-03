# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The renku-pyomo-optimization contributors
"""Shared helpers for the examples: locate PGLib-OPF data and solve Pyomo models.

The optimisation models themselves are built by Egret (BSD-3-Clause, (c) NTESS),
which is installed as a dependency and imported, not copied.
"""

from __future__ import annotations

import logging
import os
import time
import warnings
from dataclasses import dataclass
from pathlib import Path

import pyomo.environ as pyo

# Egret's dependency Coramin emits many Pyomo deprecation warnings on import,
# and Egret's MATPOWER parser warns about sections it does not use.
logging.getLogger("pyomo").setLevel(logging.ERROR)
logging.getLogger("egret.parsers.matpower_parser").setLevel(logging.ERROR)
warnings.filterwarnings("ignore", message="Skipping unknown section")

#: Mount path of the Renku data connector, relative to the session working dir.
DATA_SUBDIR = Path("data") / "pglib-opf"
#: Environment variable that overrides the data location.
DATA_ENV = "PGLIB_OPF_DIR"

#: Friendly solver names -> Pyomo SolverFactory names.
SOLVER_ALIASES = {"highs": "appsi_highs"}

#: How to pass a time limit (seconds) to each solver.
TIME_LIMIT_OPTION = {
    "appsi_highs": "time_limit",
    "scip": "limits/time",
    "ipopt": "max_cpu_time",
    "cbc": "seconds",
}


def find_data_dir() -> Path:
    """Return the folder that holds the PGLib-OPF ``.m`` files.

    Order: ``$PGLIB_OPF_DIR``, then ``data/pglib-opf`` in the current directory,
    the repository, or any parent (the Renku data connector mounts it in the
    session working directory, one level above the repository).
    """
    if os.environ.get(DATA_ENV):
        return Path(os.environ[DATA_ENV]).expanduser()
    starts = [Path.cwd(), Path(__file__).resolve().parent]
    for start in starts:
        for folder in (start, *start.parents):
            candidate = folder / DATA_SUBDIR
            if candidate.is_dir():
                return candidate
    raise FileNotFoundError(
        f"PGLib-OPF data not found. Mount the data connector at '{DATA_SUBDIR}' "
        f"in the session working directory, or set {DATA_ENV}."
    )


def find_case(case: str) -> Path:
    """Return the path of a PGLib-OPF case, e.g. ``pglib_opf_case14_ieee``.

    The short form ``case14_ieee`` is accepted too. The file may sit directly in
    the data folder or one level down (e.g. an unpacked ``pglib-opf-23.07/``).
    """
    name = case if case.startswith("pglib_opf_") else f"pglib_opf_{case}"
    name = name if name.endswith(".m") else f"{name}.m"
    root = find_data_dir()
    for path in (root / name, *root.glob(f"*/{name}")):
        if path.is_file():
            return path
    raise FileNotFoundError(f"{name} not found under {root}")


def read_case(path: Path):
    """Read a PGLib-OPF (MATPOWER) case file with Egret's parser."""
    from egret.data.model_data import ModelData

    return ModelData.read(str(path))


@dataclass
class SolveResult:
    solver: str
    status: str
    termination: str
    objective: float | None
    solve_time: float

    def row(self) -> str:
        obj = f"{self.objective:,.2f}" if self.objective is not None else "n/a"
        return (
            f"{self.solver:<8} {self.status:<8} {self.termination:<16} "
            f"{obj:>14} {self.solve_time:>9.2f}"
        )


HEADER = f"{'solver':<8} {'status':<8} {'termination':<16} {'objective':>14} {'time [s]':>9}"

_LOADABLE = {
    pyo.TerminationCondition.optimal,
    pyo.TerminationCondition.locallyOptimal,
    pyo.TerminationCondition.globallyOptimal,
    pyo.TerminationCondition.feasible,
    pyo.TerminationCondition.maxTimeLimit,
}


def solve(model: pyo.ConcreteModel, solver: str, time_limit: float | None = None,
          tee: bool = False) -> SolveResult:
    """Solve ``model`` with ``solver`` and return status, objective and wall time."""
    name = SOLVER_ALIASES.get(solver, solver)
    opt = pyo.SolverFactory(name)
    if not opt.available(exception_flag=False):
        raise RuntimeError(f"Solver '{solver}' ({name}) is not available in this environment")
    if time_limit is not None and name in TIME_LIMIT_OPTION:
        opt.options[TIME_LIMIT_OPTION[name]] = time_limit

    start = time.perf_counter()
    results = opt.solve(model, tee=tee, load_solutions=False)
    elapsed = time.perf_counter() - start

    term = results.solver.termination_condition
    objective = None
    if term in _LOADABLE:
        try:
            model.solutions.load_from(results)
            objective = pyo.value(next(model.component_data_objects(pyo.Objective, active=True)))
        except Exception:  # no solution available (e.g. time limit hit early)
            pass
    return SolveResult(solver, str(results.solver.status), str(term), objective, elapsed)
