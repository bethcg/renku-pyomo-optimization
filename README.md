# Pyomo optimisation benchmark on RenkuLab

Solve **linear (LP), mixed-integer linear (MILP) and non-linear (NLP)**
optimisation problems with [Pyomo](https://www.pyomo.org) and open-source
solvers, on a real community benchmark: the
[IEEE PES Power Grid Library – Optimal Power Flow (PGLib-OPF)](https://github.com/power-grid-lib/pglib-opf) v23.07.

| Example | Problem class | Model | Default solvers |
|---|---|---|---|
| `examples/lp_milp_dcopf.py` | LP | DC optimal power flow | HiGHS, SCIP |
| `examples/lp_milp_dcopf.py --milp` | MILP | DC-OPF + unit commitment (binary on/off per generator) | HiGHS, SCIP |
| `examples/nlp_acopf.py` | NLP (non-convex) | AC optimal power flow | Ipopt (local), SCIP (global) |

The power-flow models are built by [Egret](https://github.com/grid-parity-exchange/Egret)
(Sandia, BSD-3-Clause), a Pyomo-based library that also reads the MATPOWER
`.m` files of PGLib-OPF. The examples then solve the Pyomo models with
`pyomo.environ.SolverFactory`, so any Pyomo-supported solver can be plugged in.

RenkuLab project: <https://renkulab.io/p/elisabet.capon/pyomo-optimization-benchmark>

## Launch the session

1. Open the RenkuLab project above and click **Launch** on the
   *Pyomo optimisation (JupyterLab)* launcher. The image is built from this
   repository's `environment.yml`, so Pyomo, HiGHS, Ipopt, SCIP and Egret are
   preinstalled.
2. The data connector **PGLib-OPF v23.07** (`pglib-opf`) is mounted read-only at
   `data/pglib-opf` in the session working directory (`/home/renku/work`).
   This repository is cloned next to it, in `/home/renku/work/renku-pyomo-optimization`.
3. Open a terminal in JupyterLab and run the examples below.

## Run the examples

```bash
cd renku-pyomo-optimization

# LP: DC-OPF on case89_pegase with HiGHS and SCIP
python examples/lp_milp_dcopf.py

# MILP: the same with unit commitment
python examples/lp_milp_dcopf.py --milp

# NLP: AC-OPF on case5_pjm with Ipopt (local) and SCIP (global, ~1.5 min)
python examples/nlp_acopf.py

# Larger cases
python examples/lp_milp_dcopf.py --case case1354_pegase --solvers highs
python examples/nlp_acopf.py     --case case118_ieee    --solvers ipopt
```

Each run prints the solver, status, termination condition, objective value
(total generation cost, $/h) and solve time:

```text
solver   status   termination           objective  time [s]
highs    ok       optimal              104,939.29      0.02
scip     ok       optimal              104,939.29      0.04
```

Options shared by both scripts: `--case` (a PGLib case name such as
`case14_ieee` or `pglib_opf_case14_ieee`), `--solvers`, `--time-limit` (seconds
per solve, default 300) and `--tee` (show solver logs).

### Reference results

Default runs in a RenkuLab session (2026-12-03, resource class with 1 CPU and
4 GB; objective in $/h, solve time in seconds):

| Case | Problem | HiGHS | SCIP | Ipopt |
|---|---|---|---|---|
| case89_pegase | LP | 104,939.29 · 0.03 s | 104,939.29 · 0.08 s | – |
| case89_pegase | MILP | 95,931.27 · 0.05 s | 95,931.27 · 0.10 s | – |
| case5_pjm | NLP | – | 17,551.53 · 97 s (global) | 17,551.89 · 0.8 s (local) |

Further results with the same environment on a laptop (objectives only; times
are machine-dependent):

| Case | Problem | HiGHS | SCIP | Ipopt |
|---|---|---|---|---|
| case118_ieee | LP | 93,132.68 | 93,132.68 | – |
| case14_ieee | NLP | – | 2,178.03 (global, ~2 min) | 2,178.08 (local) |
| case118_ieee | NLP | – | – | 97,213.61 (local) |

The Ipopt values match the AC-OPF reference values published in PGLib-OPF's
`BASELINE.md`. SCIP's global optimum can be slightly lower than Ipopt's local
one, and varies in the second decimal between runs and machines, within SCIP's
default optimality and feasibility tolerances. The DC-OPF
values differ from PGLib's DC baseline by about 0.1 % because Egret's DC
formulation is not identical to the one used for the baseline.

## Run the whole benchmark as a Renku job

`examples/run_benchmark.py` runs all combinations in one go, with no
interactive session: DC-OPF LP and MILP (HiGHS, SCIP) on `case89_pegase` and
`case1354_pegase`, AC-OPF NLP with Ipopt on `case5_pjm`, `case118_ieee` and
`case1354_pegase`, and the global AC-OPF with SCIP on `case5_pjm`.

In the Renku project, start the **Pyomo benchmark (job)** launcher. The job
runs `python examples/run_benchmark.py` with the data connector mounted, prints
one line per solve and a summary table to the job logs, and writes a CSV to
`results/benchmark-<UTC timestamp>.csv` in the session working directory.
It takes about 2–3 minutes on 1 CPU.

Locally or in an interactive session:

```bash
python examples/run_benchmark.py            # full run
python examples/run_benchmark.py --quick    # skip the slow global NLP solve
```

## Switch solvers

Pass any Pyomo solver name to `--solvers`:

| Name | Solver | Classes | Installed |
|---|---|---|---|
| `highs` (alias of `appsi_highs`) | HiGHS 1.16.0 | LP, MILP, convex QP | yes |
| `scip` | SCIP 10.1.0 | LP, MILP, NLP, MINLP (global) | yes |
| `ipopt` | Ipopt 3.14.19 | NLP (local) | yes |
| `cbc` | CBC | LP, MILP | add `coin-or-cbc` to `environment.yml` |

Notes:

- Pyomo's HiGHS interface does not accept quadratic objectives; for cases with
  quadratic generator costs (e.g. `case24_ieee_rts`, `case73_ieee_rts`) use
  `scip` for the DC-OPF.
- SCIP's global NLP solve grows quickly with the network size; use it for small
  cases (`case5_pjm`, `case14_ieee`) and Ipopt for larger ones.
- To add a solver, add its conda-forge package to `environment.yml` (keep the
  pins), push, and rebuild the session image in Renku. Commercial solvers are
  intentionally not used.

## Where the data comes from

The benchmark data is **not** stored in this repository. It is mounted from a
Renku data connector:

- Dataset: PGLib-OPF v23.07, <https://github.com/power-grid-lib/pglib-opf/releases/tag/v23.07>
- Mirror: unmodified copy in a public Polybox folder (WebDAV, read-only):
  <https://polybox.ethz.ch/index.php/s/mqSx9cRSzBEjFjc>
- Licence: CC BY 4.0 (nine cases are public domain); see [ATTRIBUTION.md](ATTRIBUTION.md).

The examples look for the data in this order: `$PGLIB_OPF_DIR`, then
`data/pglib-opf` in the current directory or any parent folder. The `.m` files
may sit directly in that folder or one level down. To run outside Renku,
download the release and point `PGLIB_OPF_DIR` at it:

```bash
conda env create -f environment.yml && conda activate pyomo-optimization
curl -L https://github.com/power-grid-lib/pglib-opf/archive/refs/tags/v23.07.tar.gz | tar xz
PGLIB_OPF_DIR=pglib-opf-23.07 python examples/nlp_acopf.py
```

## Environment

`environment.yml` uses **conda-forge only** (`nodefaults`) and pins Python 3.12,
Pyomo 6.11.0, HiGHS 1.16.0, Ipopt 3.14.19 and SCIP 10.1.0 (Ipopt is pinned to
the version SCIP 10.1.0 is built against). Egret is not packaged on
conda-forge, so `gridx-egret==0.6.2` is installed with pip from PyPI; all its
dependencies come from conda-forge except Coramin 0.1.1. Coramin prints Pyomo
deprecation warnings on import; they are harmless and are silenced in the
examples.

## Licence, attribution and citation

- Our code: [Apache-2.0](LICENSE). See also [NOTICE](NOTICE).
- Reused code, data, solvers and their licences: [ATTRIBUTION.md](ATTRIBUTION.md).
- How to cite this project and the work it builds on: [CITATION.cff](CITATION.cff).

If you publish results, cite PGLib-OPF (with its version) and the original
source given in the header of each case file, plus Pyomo and the solvers you
used.
