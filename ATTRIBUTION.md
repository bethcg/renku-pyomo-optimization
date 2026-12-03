# Attribution

This project's own code (`examples/`, configuration and documentation) is
licensed under the [Apache License 2.0](LICENSE). It reuses the software and
data below **without modifying or redistributing them**. Software is installed
into the session image at build time; data is mounted read-only from a data
connector and is not stored in this repository.

## Reused code

| Component | Version / commit | Licence | Copyright holder | Source |
|---|---|---|---|---|
| **Egret** (Electrical Grid Research and Engineering Tools) | `gridx-egret==0.6.2`, tag `0.6.2` = commit [`ede56b8a8be333520ea04813d282a472f6342f45`](https://github.com/grid-parity-exchange/Egret/commit/ede56b8a8be333520ea04813d282a472f6342f45) | Revised BSD (BSD-3-Clause) | National Technology & Engineering Solutions of Sandia, LLC (NTESS), 2019 | <https://github.com/grid-parity-exchange/Egret> |
| Coramin (dependency of Egret) | 0.1.1 | Revised BSD | Coramin developers | <https://github.com/Coramin/Coramin> |

How Egret is used: the examples import Egret's MATPOWER parser
(`egret.data.model_data.ModelData`) and its model builders
`create_btheta_dcopf_model` (DC-OPF, LP) and `create_psv_acopf_model`
(AC-OPF, NLP). No Egret source file is copied into this repository. The
unit-commitment (MILP) extension in `examples/lp_milp_dcopf.py` is our own code.

## Benchmark dataset

**IEEE PES Power Grid Library – Optimal Power Flow (PGLib-OPF), v23.07**
(released 2023-07-24), curated by the IEEE PES Task Force on Benchmarks for
Validation of Emerging Power System Algorithms.

- Source: <https://github.com/power-grid-lib/pglib-opf/releases/tag/v23.07>
- Mirror used by this project: <https://polybox.ethz.ch/index.php/s/mqSx9cRSzBEjFjc>,
  a public, read-only Polybox folder holding the unmodified v23.07 files.
- DOI: PGLib-OPF has no DOI of its own; cite the report below and the version.
- Licence: data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
  nine cases (`*_goc` 179/793/2312/3022/4020/4917 and `*_sdet` 588/2853/4661)
  are "provided in the public domain". PGLib's own scripts are MIT-licensed
  (Copyright 2017 A Library of IEEE PES Power Grid Benchmarks).
- Copyright holders differ per case and are named in each file header, e.g.
  - `case5_pjm`: © 2010 IEEE (F. Li and R. Bo), CC BY 4.0
  - `case14_ieee`, `case118_ieee`: © 1999 Richard D. Christie, University of
    Washington, CC BY 4.0
  - `case89_pegase`: PEGASE project (EU FP7), CC BY 4.0
- Changes: none. The files are read as published.

Required citation (PGLib asks to cite the report, the version, and the
original source given in the header of each case you use):

> S. Babaeinejadsarookolaee, A. Birchfield, R. D. Christie, C. Coffrin,
> C. DeMarco, R. Diao, M. Ferris, S. Fliscounakis, S. Greene, R. Huang, C. Josz,
> R. Korab, B. Lesieutre, J. Maeght, T. W. K. Mak, D. K. Molzahn, T. J. Overbye,
> P. Panciatici, B. Park, J. Snodgrass, A. Tbaileh, P. Van Hentenryck and
> R. Zimmerman, "The Power Grid Library for Benchmarking AC Optimal Power Flow
> Algorithms", arXiv:1908.02788, 2019. PGLib-OPF v23.07.

Original sources of the cases used by default:

- `case89_pegase`: S. Fliscounakis, P. Panciatici, F. Capitanescu and
  L. Wehenkel, "Contingency ranking with respect to overloads in very large
  power systems taking into account uncertainty, preventive and corrective
  actions", *IEEE Trans. Power Systems* 28(4):4909–4917, 2013.
  [doi:10.1109/TPWRS.2013.2251015](https://doi.org/10.1109/TPWRS.2013.2251015)
- `case5_pjm`: F. Li and R. Bo, "Small Test Systems for Power System Economic
  Studies", *Proc. 2010 IEEE PES General Meeting*.
- `case14_ieee`, `case118_ieee`: IEEE Common Data Format test cases, Power
  Systems Test Case Archive, University of Washington.

## Solvers and modelling software

| Software | Version (conda-forge) | Licence | Notes |
|---|---|---|---|
| [Pyomo](https://www.pyomo.org) | 6.11.0 | BSD-3-Clause | Modelling layer |
| [HiGHS](https://highs.dev) (`highspy`) | 1.16.0 | MIT | LP / MILP (and convex QP) |
| [Ipopt](https://github.com/coin-or/Ipopt) | 3.14.19 | EPL-1.0 (weak copyleft) | Local NLP solver |
| [SCIP Optimization Suite](https://www.scipopt.org) | 10.1.0 | Apache-2.0, with bundled components under LGPL-3.0-or-later, EPL-1.0, MIT, Zlib, BSL-1.0, HPND | LP / MILP / global (MI)NLP |

Licence notes: EPL-1.0 and LGPL-3.0 are weak-copyleft licences. They apply to
changes to those solvers and to their redistribution; this project uses the
unmodified conda-forge binaries, and the corresponding source code is available
from the upstream projects and conda-forge. No GPL-only or non-commercial
component is used. No commercial solver is used.

Citations requested by the software authors:

- **Pyomo:** M. L. Bynum, G. A. Hackebeil, W. E. Hart, C. D. Laird,
  B. L. Nicholson, J. D. Siirola, J.-P. Watson and D. L. Woodruff,
  *Pyomo — Optimization Modeling in Python*, 3rd ed., Springer, 2021.
  [doi:10.1007/978-3-030-68928-5](https://doi.org/10.1007/978-3-030-68928-5);
  and W. E. Hart, J.-P. Watson and D. L. Woodruff, "Pyomo: modeling and solving
  mathematical programs in Python", *Math. Prog. Comp.* 3(3):219–260, 2011.
  [doi:10.1007/s12532-011-0026-8](https://doi.org/10.1007/s12532-011-0026-8)
- **HiGHS:** Q. Huangfu and J. A. J. Hall, "Parallelizing the dual revised
  simplex method", *Math. Prog. Comp.* 10:119–142, 2018.
  [doi:10.1007/s12532-017-0130-5](https://doi.org/10.1007/s12532-017-0130-5)
- **Ipopt:** A. Wächter and L. T. Biegler, "On the implementation of an
  interior-point filter line-search algorithm for large-scale nonlinear
  programming", *Math. Prog.* 106(1):25–57, 2006.
  [doi:10.1007/s10107-004-0559-y](https://doi.org/10.1007/s10107-004-0559-y)
- **SCIP:** cite the SCIP Optimization Suite report for the version you use, as
  listed at <https://www.scipopt.org/index.php#cite>.
- **Egret:** cite the repository; for its unit-commitment models, B. Knueven,
  J. Ostrowski and J.-P. Watson, "On Mixed-Integer Programming Formulations for
  the Unit Commitment Problem", *INFORMS J. Computing* 32(4), 2020.
  [doi:10.1287/ijoc.2019.0944](https://doi.org/10.1287/ijoc.2019.0944)
