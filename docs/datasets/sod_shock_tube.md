# Sod shock tube

!!! note "`sod_shock_tube` is computed, not simulated: an analytic check"
    This configuration is the exact solution of a textbook problem, computed on the fly
    whenever a frame is read, and it is the only Sod reference here: the NeurDE configurations
    below are simulations scored against it, never references of their own. It
    tests the evaluation harness, and the metrics that need a shock or pressure, against an
    answer known in advance. A metric's page may cite it as an
    **analytic check**: its evidence says the metric locates and scores a known shock
    correctly, and nothing about turbulence. Every page citing it says so in its run summary.
    A metric that needs a periodic domain is not run on it.

## The problem

A tube of gas at rest is divided by a diaphragm at $x = 0.5$. The left half holds gas at high
pressure and density; the right half holds gas at low pressure and density. At $t = 0$ the
diaphragm is removed. Three waves leave the diaphragm: a **rarefaction** (a smooth expansion)
moving left, a **contact discontinuity** (a jump in density only, carried with the flow)
moving right, and a **shock** (a jump in density, velocity and pressure) moving right
faster. The problem was posed by Sod (1978) to compare numerical methods. It is the standard
first test for any method that has to capture a shock, because its exact solution is known:
every one of its features has a closed form once the pressure between the waves, the root of
one scalar equation (eq. (3) below), is found.

The page holds four configurations of this one problem. One is computed: `sod_shock_tube`, the
exact solution itself, which is also the only Sod reference. Three are runs of NeurDE's solvers
scored against it as predictions: `kinet_sod_refinement`, the tube on three grids, and
`kinet_oblique_riemann_30deg` and `kinet_oblique_riemann_45deg`, the tube rotated in a square
([How it was generated](#how-it-was-generated)).

## What it tests

| Configuration | What metrics are tested on with it |
|---|---|
| `sod_shock_tube` | Every metric that needs a shock or an absolute pressure, which `kinet_re5e4` lacks, through the default degradation ladder on a field whose every wave is known ([Citing it as evidence](#citing-it-as-evidence); `configs/cards/default.yaml`). With the candidate at a shifted time, a metric that tracks the shock is checked against the shock's exact displacement $S_R\,\delta t$, and a pointwise metric's saturation at the jump size, the double penalty, is exposed ([The exact solution at a shifted time](#the-exact-solution-at-a-shifted-time); spec 03, Sect. 3.6; build-order step 7). It is also the test of how the degradations and the damage anchor behave on a domain with walls ([Boundaries](#boundaries)) |
| `kinet_sod_refinement` | How each metric's value on a solver's error changes when the cell is halved, where the error is concentrated at discontinuities: the observed order of `mae`, `rmse` and every other metric that runs, on three grids at four times; whether `shock_set_distance` places the solver's shock within a cell, and whether `max_error` refuses to fall, as a pointwise error at a smeared jump must (spec 02, Sect. 5.2; build-order step 17). It is the shock case of the grid sequences, beside the smooth [Taylor–Green sequences](taylor_green_vortex.md) of order two (the log, "What it is for") |
| `kinet_oblique_riemann_30deg`, `kinet_oblique_riemann_45deg` | The shock-set metrics, whose detector takes the pressure jump along each grid axis, on straight fronts oblique to the grid, run by a solver and scored against their exact solution; and the observed order of every metric from two grids (spec 03, Sect. 4.1; `proposals/EXP-shock_set_distance-2d-shock-dataset.md`, which this narrowed; build-order step 18) |

## Why this is the right test

- **The answer is exact.** Toro (2009, p. 115) calls the exact solution of the Riemann problem
  "an invaluable reference solution that is useful in assessing the performance of numerical
  methods and to check the correctness of programs in the early stages of development". It is
  exact to any accuracy wanted: there is no closed form for the star pressure, but it can be
  "computed numerically to any desired, practical, degree of accuracy" (Toro 2009, p. 115), and
  the reader finds it to $10^{-14}$ ([The exact solution](#the-exact-solution)). Its values
  match the published ones ([Values](#values)), so a metric's disagreement with its known answer
  is a fault of the metric or the harness, not of the reference.
- **The three kinds of wave are in one field, apart.** A smooth rarefaction, a contact that
  jumps in density only and a shock that jumps in every field. Marzouk (2020, Introduction) gives
  this as the reason the problem is a demanding test: it "contains both gradual changes and
  discontinuities", where "an overly simple test case with smooth variations everywhere does not
  offer a sufficient challenge". For the metrics here, the shock is what the double penalty acts
  on, and the contact is a known negative for the shock detector, which reads pressure only and
  so must not flag it (`metrics/shock_set_distance/card.md`, Definition).
- **The shock is well above the detector's threshold.** The shock's Mach number relative to the
  gas ahead of it is 1.65563 (Marzouk 2020, Table 2), above the detector's fixed $M_{\min} = 1.3$;
  its pressure ratio, $p_*/p_R = 3.03$, is above the detector's ratio 1.805 (our arithmetic from
  [Values](#values) and the card's eq. (1)). The NeurDE runs' states are Sod's with both pressures
  scaled, which leaves every ratio and Mach number unchanged ([The tube rotated in a
  square](#the-tube-rotated-in-a-square)).
- **No degradation can merge two waves.** In the evaluated window the narrowest region is more
  than ten times the largest translation of the default ladder ([How it is
  sampled](#how-it-is-sampled)), and no wave reaches a wall.
- **A grid sequence against an exact answer is the strictest test of a solver's error, and here
  the order to expect is known from outside the repository.** Roy (2005, Sect. 2.3, p. 134)
  calls the order of accuracy test "the most rigorous code verification test". For a flow with
  discontinuities that order is not the scheme's formal one. Roy (2005, Sect. 3.5.6, p. 154)
  reports work by Carpenter and Casper (1999) suggesting that on sufficiently refined meshes "the
  simulation of flows containing shock waves will reduce down to first-order accuracy, regardless
  of the formal order of the numerical scheme employed". Banks, Aslam and Rider (2008, abstract)
  state that "purely nonlinear jumps, such as shock waves produce a first-order convergence
  rate", while linearly degenerate discontinuities, the contact here, converge more slowly, at a
  rate $p/(p+1)$ for a scheme of order $p$, rates "which eventually dominate the global rate of
  convergence". So an order below one is expected, and it is what `kinet_sod_refinement` and the
  rotated tube measure ([The NeurDE grid sequence against the exact
  solution](#the-neurde-grid-sequence-against-the-exact-solution)).
- **Each run is compared on its own cells**, the exact solution evaluated at the run's own nodes
  and clock, so no remap adds an error of its own (spec 02, Sect. 5.2). The runs' own error
  tables are reproduced by the reader to $2 \times 10^{-13}$ (the tube) and to four printed digits
  (the rotated tube).
- **The rotated tube keeps the exact answer and turns the front.** The Euler equations are
  invariant under rotation, so until a wave reaches a face the square holds the tube's solution
  along the normal ([The tube rotated in a square](#the-tube-rotated-in-a-square)): straight
  fronts at 30 and 45 degrees to the grid, which the one-dimensional tube cannot give.

**Its limits.**

- **One isolated shock, in one dimension.** The north-star case of this repository is many small
  shocks embedded in turbulence (`CLAUDE.md`, "Core problem framing"); here there is one plane
  shock in a uniform gas, so the evidence says a metric locates and scores a known shock
  correctly, and nothing about turbulence or shocklets. The owner admits Sod as evidence for
  shock and pressure metrics only.
- **On the tube a shock set is one or two cells on a line**, so a displacement, a size change and
  a rotation of the shock cannot be told apart (spec 03, Sect. 1). The rotated tube addresses the
  rotation only.
- **The frames are one profile stretched in time.** The solution depends on $(x - 0.5)/t$ only,
  so each frame of `sod_shock_tube` is the first one stretched about the diaphragm; ten frames
  are ten views of one event, not ten independent samples (our reading).
- **Walls, not a periodic domain.** Every metric built on a Fourier transform or a wrap-around
  difference is not run, and the degradations need the mirror extension of
  [Boundaries](#boundaries); several of them are degenerate on a step, and the large-translation
  probe is not a twin of an unrelated field ([What the evaluation sees](#what-the-evaluation-sees)).
- **The solvers are viscous; the exact solution is not.** The lattice-Boltzmann runs carry a
  physical viscosity, and the finite-volume runs a viscosity of $10^{-5}$. Spec 02, Sect. 5.2,
  estimates the viscous shock thickness of a $\gamma = 1.4$ run at viscosity $10^{-4}$ on 3001
  nodes at about $10^{-4}$ node, far below the grid and so invisible (the spec author's estimate,
  made for the withdrawn run, whose states and viscosity the 3001-node run of
  `kinet_sod_refinement` shares). No such estimate was made for the finite-volume runs.
- **Some of the measured orders are not explained.** On `kinet_sod_refinement` the per-time
  orders scatter before frame 100 and the L2 order of velocity scatters at the kept times; on the
  rotated tube the $45°$ velocity `rmse` rises from $200^2$ to $400^2$. None was diagnosed (the
  log, open points).
- **The rotated tube is evaluated at one time on two grids** (issue 149), so it gives one order
  per metric and field, and inside a window: outside it the zero-gradient faces disturb the run.
- **No degradation ladder on the NeurDE configurations.** Each run is a candidate, so the trend in
  degradation and the impostor check of the other datasets do not apply to them.

## How it was generated

**The computed configuration.** `sod_shock_tube` is computed on the fly by the reader
`SodShockTube` (format `sod_shock_tube`, `fmeval/data/analytic.py`) from eqs. (3) to (7) below,
at the cell centres of $[0, 1)$ ([How it is sampled](#how-it-is-sampled)). Nothing is stored.
The exact solution takes other states and another $\gamma$ through the reader's options, for
example the states of NeurDE's $\gamma = 2$ runs, whose denser gas is on the right:
`+dataset.reader.gamma=2 '+dataset.reader.left=[0.5,0.1]' '+dataset.reader.right=[2,0.05]'`.
It covers any pair of states at rest with the higher pressure on the left. A simulated tube
enters only as a prediction scored against it: `kinet_sod_refinement` frame by frame on the same
nodes (below, "The NeurDE grid sequence against the exact solution"), and the rotated tube along
its normal. Two NeurDE runs once registered as references for the degradation ladder,
`kinet_sod_gamma1p4` and `kinet_sod_gamma2`, made by an earlier NeurDE whose commit is not
recorded, were withdrawn on 2026-11-28, because a problem with
an analytic solution takes that solution as its reference (Kareem); their files stay on CFS,
unread, and their run configurations in `docs/datasets/logs/kinet_runs/`.

**The tube on three grids.** `kinet_sod_refinement` holds three NeurDE runs of the $\gamma = 1.4$ tube, on 751, 1501 and 3001
nodes by 5, made for this purpose on 2026-11-27 (`dataset_specs/02_grid_refinement_known_solution.md`,
Sect. 5.2) on NeurDE's branch `perf/cleanup` at commit `d1cd353b8`. NeurDE
([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named kinet; the
configuration names, the reader `kinet_raw` and the data paths keep the old name. The runs are
NeurDE's; the exact solution they are scored against is computed in this repository, by
`SodShockTube` and `SodKinet` in `fmeval/data/analytic.py`. Each was run to 250, 500 and 1000
steps and saved every 1, 2 and 4 steps, so each has 251 frames. The viscosity was set to $2.5 \times 10^{-5}$, $5 \times 10^{-5}$ and $10^{-4}$ in
lattice units, which is one value in the tube's units below. The reader `sod_kinet` evaluates the
exact solution on each run's own nodes and clock and scores the run against it as a candidate, so
each row is that run's error. NeurDE's compressible lattice-Boltzmann solver evolves
distributions of particles over nine discrete velocities (D2Q9; two populations, `F` and `G` in
the run's configuration), whose moments carry the density, momentum and energy, and relaxes them
toward a local equilibrium (entropic BGK collision).

**The tube rotated in a square.** `kinet_oblique_riemann_30deg` and `kinet_oblique_riemann_45deg` hold NeurDE's case
`oblique_riemann/default`, run on 2026-11-27 on the same commit by its finite-volume PonD solver (16 discrete
velocities, NeurDE's DUGKS transport with MP5 reconstruction, Courant number 0.2, an
adaptive time step, viscosity $10^{-5}$, Prandtl number 0.71) on the unit square, every face
zero-gradient. Two states at rest, left $(\rho, p) = (1, 0.15)$ and right $(0.125, 0.015)$,
$\gamma = 1.4$, sit on either side of the line through $(\tfrac12, \tfrac12)$ with unit normal
$\boldsymbol n$ at 30 or 45 degrees to $x$; a cell the line cuts holds each state's share of it.
Each run was converted keeping its initial condition and its last frame, $t = 0.2$.

The key variables, where each is set. Each tube run's saved configuration differs from the
751-node run's,
[`sod_g1p4_N751/config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/kinet_sod_refinement/sod_g1p4_N751/config.yaml),
only in the grid, the steps, the viscosity and the output folder; each rotated run's differs from
[`obl30_N200/config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/obl30_N200/config.yaml)
only in the grid and its spacing, the normal and the output folder (checked by `diff`). Each run's
command and job are in the `RUN.txt` beside its configuration, for example
[`sod_g1p4_N751/RUN.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/kinet_sod_refinement/sod_g1p4_N751/RUN.txt)
and [`obl30_N200/RUN.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/obl30_N200/RUN.txt).

| Variable | Value | Where it is set |
|---|---|---|
| Solution | Eqs. (3) to (7) (Toro 2009, Ch. 4), sampled at cell centres; for the runs, at each run's nodes and saved times, along the normal for the rotated tube | `SodShockTube` and `SodKinet` (format `sod_kinet`) in `fmeval/data/analytic.py` |
| Initial states, at rest | `sod_shock_tube`: $(\rho, p) = (1, 1)$ left, $(0.125, 0.1)$ right, $\gamma = 1.4$. `kinet_sod_refinement`: $(\rho, T) = (1, 0.2)$ left, $(0.125, 0.16)$ right, so $(\rho, p) = (1, 0.2)$ and $(0.125, 0.02)$ with NeurDE's $p = \rho T$, $\gamma = 1.4$: Sod's states with both pressures times 0.2 (our arithmetic). Rotated tube: $(1, 0.15)$ and $(0.125, 0.015)$, $\gamma = 1.4$ | reader options `left`, `right`, `gamma` (defaults); `case.initial_conditions` and `case.physics.parameters.specific_heat_ratio` of NeurDE's cases `sod/transonic` and `oblique_riemann/default`; `SodKinet` reads them from the run's initial frame |
| Diaphragm | $x = 0.5$; in the tube runs the face $(N - 1)/2$, which the reader puts at 0.5; in the square, the line through $(\tfrac12, \tfrac12)$ with normal $(\cos 30°, \sin 30°)$ or $(1, 1)/\sqrt2$ | `SodShockTube.DIAPHRAGM`; `case.initial_conditions.interface: 0.5` and `normal`; `reader.normal` in `configs/dataset/kinet_oblique_riemann_30deg.yaml` and `_45deg.yaml` |
| Domain and boundaries | $[0, 1)$, Neumann at both ends; tube runs $N \times 5$ nodes, Neumann along the tube (NeurDE's `neuman` faces) and periodic across it; the unit square, zero-gradient on every face, read in a window whose faces are declared `neumann` | `SodShockTube`; `case.boundary_conditions` of each run; `SodKinet.BOUNDARY` and the window the reader computes |
| Grid | 2048 cells; 751, 1501 and 3001 nodes by 5 (`dataset.trajectory` `N751`, `N1501`, `N3001`); $200^2$ and $400^2$ cells (`N200`, `N400`) | reader option `grid` (default); `case.discretization.spatial.grid` on each run's command |
| Solver | None. Tube runs: NeurDE's lattice-Boltzmann solver, D2Q9 with lattice shift $(0.4, 0)$, `entropic_BGK` with its `piecewise` stabiliser. Rotated tube: NeurDE's finite-volume PonD solver, D2Q16, `dugks` transport, `mp5` reconstruction (with `muscl: true` and the `van_leer` limiter), Courant number 0.2, adaptive step | `case.lattice`, `case.collision` and `case.solver` of each run's configuration |
| Viscosity and Prandtl number | Inviscid. Tube runs: dynamic viscosity $2.5 \times 10^{-5}$, $5 \times 10^{-5}$, $10^{-4}$ in lattice units, one value in the tube's units; Prandtl number 0.71. Rotated tube: $10^{-5}$, Prandtl number 0.71 | `case.physics.parameters.dynamic_viscosity` (on the command for the tube runs) and `prandtl` |
| Steps and saved frames | Tube runs: 250, 500, 1000 steps saved every 1, 2, 4 steps, 251 frames each, frame $k$ at $t = k/750$ on every grid. Rotated tube: to $t = 0.2$ in 247 to 544 adaptive steps, saved every 13 ($200^2$) or 26 ($400^2$) steps, 20 to 22 frames, converted to the initial condition and $t = 0.2$ | `case.discretization.temporal.grid` and `io.save_every_n` on each run's command; `python -m fmeval.data.convert_kinet ... --every N` |
| Evaluated frames | All 10 of `sod_shock_tube`, $t = 0.1$ to 0.2; frames 175, 200, 225, 250 of each tube run, $t = 0.233$ to 0.333; $t = 0.2$ of each rotated run | reader options `n_frames`, `t_start`, `t_end` (defaults); `time` in `configs/dataset/kinet_sod_refinement.yaml` and in the fragment `configs/dataset/_kinet_oblique_riemann.yaml` |
| Fields | density, velocity, pressure (the runs' absolute pressure) | `fields` in each configuration and the fragment |
| Precision | float64 | `precision.dtype` |
| Software and jobs | NeurDE `perf/cleanup` at `d1cd353b8` (with no uncommitted changes for the rotated tube; not recorded for the tube runs), one A100 per job; job 62102238 (tube runs, 112 to 268 s wall each), jobs 62108197 and 62114361 (rotated tube, 180 to 487 s wall each) | each `RUN.txt` |

### Variations of this problem in the repository

| Configuration | What it is | Readable here |
|---|---|---|
| `sod_shock_tube` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/sod_shock_tube.yaml)) | The exact solution below, with Sod's data: $\gamma = 1.4$, left $(\rho, p) = (1, 1)$, right $(0.125, 0.1)$, on 2048 cells, 10 frames from $t = 0.1$ to $t = 0.2$ | Yes, computed |
| `kinet_sod_refinement` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_sod_refinement.yaml); solver configurations of [751](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/kinet_sod_refinement/sod_g1p4_N751/config.yaml), [1501](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/kinet_sod_refinement/sod_g1p4_N1501/config.yaml), [3001](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/kinet_sod_refinement/sod_g1p4_N3001/config.yaml) nodes) | The $\gamma = 1.4$ case rerun on 751, 1501 and 3001 × 5 nodes (`kinet/sod/compressible_fluids/Pr-71en2_vuy-1.4_refinement/`), each run scored against the exact solution on its own nodes: a grid sequence, the grid chosen by `dataset.trajectory` (`N751`, `N1501`, `N3001`) | Yes, simulated against computed |
| `kinet_oblique_riemann_30deg` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_oblique_riemann_30deg.yaml); solver configurations of [$200^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/obl30_N200/config.yaml), [$400^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/obl30_N400/config.yaml)), `kinet_oblique_riemann_45deg` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_oblique_riemann_45deg.yaml); solver configurations of [$200^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/obl45_N200/config.yaml), [$400^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/obl45_N400/config.yaml)); both with the shared [fragment](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/_kinet_oblique_riemann.yaml) | The tube rotated in the unit square, its interface's normal at 30 or 45 degrees to $x$, with both pressures multiplied by 0.15: NeurDE's finite-volume (PonD) solver on $200^2$ and $400^2$ cells (`kinet/oblique_riemann/compressible_fluids/`), each run scored against the exact solution along the normal at $t = 0.2$, in a window clear of the faces; the grid chosen by `dataset.trajectory` (`N200`, `N400`) | Yes, simulated against computed |

The runs, their conversion and the jobs' own comparisons with the exact solution are listed in
the log, `docs/datasets/logs/sod_shock_tube.md`, and in the README of
`docs/datasets/logs/kinet_runs/` ([on
GitHub](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs)),
sections "Runs of the second batch" and "Two-dimensional shock cases of the PonD solver".

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/sod_shock_tube_dynamics.webm"></video>

*Density, velocity and pressure of `sod_shock_tube`, the exact solution its reader computes: 100
frames from $t = 0.0025$ to 0.25, 0.0025 apart, every one drawn (a stride of 1), shown at 10 per
second on one pair of axis limits per field, on the 2048 cells the metrics are tested on. The configuration evaluates 10
times between $t = 0.1$ and 0.2; the video samples the same exact solution from just after the
diaphragm bursts to $t = 0.25$, before the shock reaches the wall at 0.2854, under the overrides `+dataset.reader.t_start=0.0025`,
`+dataset.reader.t_end=0.25` and `+dataset.reader.n_frames=100`, by
`python -m fmeval.cards dynamics sod_shock_tube --video --override +dataset.reader.t_start=0.0025 --override +dataset.reader.t_end=0.25 --override +dataset.reader.n_frames=100`,
with the frames, the overrides and the limits in
`docs/datasets/_generated/sod_shock_tube_dynamics.json`.* If the video does not play (Safari
before version 16, or Safari on iOS before 17.4),
[download it](_generated/sod_shock_tube_dynamics.webm).

At the first frames the three waves sit within a few hundredths of the diaphragm; they then
separate at their own constant speeds: the rarefaction's head moves left at $S_{HL}$, the
fan widening behind it, the contact right at $u_*$, a step in density alone, and the shock right
fastest, at $S_R$, a step in every field. Every region widens in proportion to $t$, which is
the self-similarity of the solution; by $t = 0.25$ the shock is at $x = 0.938$ and the fan's
head at $x = 0.204$ (our arithmetic from [Values](#values)).

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_oblique_riemann_30deg_dynamics.webm"></video>

*The density of NeurDE's own run of `kinet_oblique_riemann_30deg` on $400^2$ cells, the whole
square, not the exact solution the configuration scores it against: all 22 frames the run saved,
$t = 0$ to 0.2, about 0.01 apart (the solver's step is adaptive), every one drawn (a stride of
1), shown at 2 per second on one colour range shared by every frame, $[0.12293, 1.00213]$ (the
run under- and overshoots the two states slightly). The configuration evaluates only $t = 0.2$,
in a window of cells 68 to 331 of these same cells (it sets no coarser analysis grid); the video draws the run's saved frames, converted to a file on
scratch, under the overrides
`dataset.path=/pscratch/sd/k/khegazy/tmp_dataset_pages/sod_work/obl30_N400_every1.h5`,
`dataset.time.start=0`, `dataset.format=kinet_raw`, `+dataset.reader.include_redundant=true` and
`~dataset.reader.normal`, by `python -m fmeval.cards dynamics kinet_oblique_riemann_30deg --video density`
with those overrides, which are recorded in
`docs/datasets/_generated/kinet_oblique_riemann_30deg_dynamics.json`.* If the video does not
play, [download it](_generated/kinet_oblique_riemann_30deg_dynamics.webm).

The interface starts as a straight line across the square, its normal at 30 degrees to $x$. The
same three waves then leave it as straight bands parallel to it: the fan widens into the dense
gas, against the normal (to the left and down), and the contact and shock move along the normal
(to the right and up). Where the bands meet the top
and bottom faces they bend: the zero-gradient faces are not consistent with a tilted front,
which is why the configuration reads the run only in a window clear of them ([The tube rotated
in a square](#the-tube-rotated-in-a-square)). The frames are 0.01 apart, so the motion is jumpy
at 2 frames a second, but each wave's advance is readable.

There is no third video. `kinet_sod_refinement`'s reader, `sod_kinet`, returns the exact
solution on each run's nodes, which is the first video's with the pressures scaled by 0.2, the
velocities by $\sqrt{0.2}$ and the clock by $\sqrt{0.2}$ (the scaling under [The tube rotated in a
square](#the-tube-rotated-in-a-square); our reading); a video of a run itself would show the
same three waves with the contact and shock smeared over a few nodes. A video of
`kinet_oblique_riemann_45deg` would look like the second one turned by 15 degrees.

The figure shows each field of `sod_shock_tube` at five times across the evaluated window.

![Density, velocity and pressure at five times between t = 0.1 and t = 0.2](_generated/sod_shock_tube.png)

*Each field at five of the ten tested times (frames 0, 2, 4, 6 and 9 of the evaluated window), on
the 2048 cells the metrics are tested on. Drawn by
`python -m fmeval.cards dynamics sod_shock_tube`; the numbers behind it are in
`docs/datasets/_generated/sod_shock_tube.json`.* From left to right: the left state, the
rarefaction fan where all three fields fall smoothly, a plateau, the contact where only the
density jumps, a second plateau, the shock where all three jump, and the undisturbed right
state.

The two stills below show what each rotated configuration scores: the exact solution beside the
run, at the one tested frame, in the window of the run's cells that the configuration reads, on
one colour range, with the run's difference from the exact solution below it on its own signed
range. Each title calls the exact solution the "reference" and the run the "candidate", the
tool's names for the two sides. The drawing tool draws one run per configuration, so each is
drawn on its configuration's default grid, `N200`; on `N400`
(`--override dataset.trajectory=N400`, a window of $264^2$ cells) the largest difference is
0.0911 at 30 degrees and 0.0746 at 45 degrees (measured for this page with the same command),
nearly as large, because it sits at the contact and the shock, steps in the exact solution that
a run smears over a few cells on any grid.

![The exact solution beside the 200 x 200 run, tube at 30 degrees](_generated/kinet_oblique_riemann_30deg_scored.png)

*`kinet_oblique_riemann_30deg` at frame 1, $t = 0.2$, its one tested frame, on the $132^2$ cells
34 to 165 of the `N200` run's $200^2$, the window it is tested on: the exact density on those
cells beside the run's, both on $[0.123, 1.002]$, the difference reaching 0.0923; drawn by
`python -m fmeval.cards dynamics kinet_oblique_riemann_30deg --scored density`, with the numbers
in `docs/datasets/_generated/kinet_oblique_riemann_30deg_scored.json`.* The difference lies on
three bands parallel to the interface: a strong thin line of alternating sign at the contact, a
weaker one further out at the shock, and a broad faint pair across the rarefaction fan (located
for this page from the exact density at the cells where the difference passes 0.03, most of them
on the two sides of the contact, 0.426 and 0.266, and the largest at the contact).

![The exact solution beside the 200 x 200 run, tube at 45 degrees](_generated/kinet_oblique_riemann_45deg_scored.png)

*`kinet_oblique_riemann_45deg` at frame 1, $t = 0.2$, its one tested frame, on the same window of
the `N200` run: the exact density beside the run's, both on $[0.121, 1.004]$, the difference
reaching 0.0790, on the same three bands turned by 15 degrees; drawn by
`python -m fmeval.cards dynamics kinet_oblique_riemann_45deg --scored density`, with the numbers
in `docs/datasets/_generated/kinet_oblique_riemann_45deg_scored.json`.*

The last still shows what `kinet_sod_refinement` scores, drawn as lines rather than images: its
runs are 751 to 3001 nodes along the tube but only 5 across, so an image would be 5 cells tall.
The metrics read all 5 rows, but every field of the run and of the exact solution is uniform
across the tube to round-off (no cell departs from the mean of its 5 by more than $1.4 \times
10^{-16}$ of the field's largest value, recorded in the JSON), so each line is that mean, which
equals every row. Per field, the exact solution (grey, the "reference") and the run (blue, the
"candidate") are drawn on one axes, and the run's difference from the exact solution on a second
axes below. It is drawn on the configuration's default grid, `N751`. On the finer grids
(`--override dataset.trajectory=N1501`, `N3001`) the largest differences are 0.0824 and 0.0848
in density, 0.170 and 0.142 in velocity, and 0.0139 and 0.0175 in pressure (measured for this page
with the same command at the same frame): they do not fall with the cell size, because each sits
within a cell of a step of the exact solution, the contact in density and the shock in velocity
and pressure, which a run smears over a few cells on any grid.

![The exact solution beside the 751 x 5 run, as lines along the tube](_generated/kinet_sod_refinement_scored.png)

*`kinet_sod_refinement` at frame 250, $t = 1/3$, its last tested frame, on the $751 \times 5$
cells of the `N751` run, the grid it is tested on, each line the mean across the 5 cells: the
exact density, velocity and pressure (grey) beside the run's (blue), with the run's differences
below, largest 0.0875 at the contact ($x = 0.638$) in density, 0.185 and 0.0126 at the shock
($x = 0.762$) in velocity and pressure, and the transverse velocity zero in both; drawn by
`python -m fmeval.cards dynamics kinet_sod_refinement --scored`, with the numbers in
`docs/datasets/_generated/kinet_sod_refinement_scored.json`.*

## The exact solution at a shifted time

The reader option `time_offset` evaluates every frame at $t + \delta t$, and as a candidate it
scores the exact solution at $t + \delta t$ against the one at $t$:

```bash
python evaluate.py 'metrics=[max_error,shock_set_distance]' dataset=sod_shock_tube \
    '+dataset.reader.candidate={time_offset:0.01}'
```

Because the solution depends on $(x - 0.5)/t$ only, each wave moves by its own speed times
$\delta t$ and every jump keeps its exact size: the shock by $S_R\,\delta t$, the contact by
$u_*\,\delta t$, the fan's head and tail by $S_{HL}\,\delta t$ and $S_{TL}\,\delta t$ (values
below). On 2048 cells, $\delta t = 0.01$ moves
the shock 35.9 cells. `tests/test_analytic_datasets.py` asserts, at $\delta t = 0.001$, 0.003 and
0.01 and four times each, that `shock_set_distance` is $(s - \tfrac12)\Delta x$ and
`shock_set_hausdorff` is $s\Delta x$, with $s$ the whole-cell move of the flagged pair, within
one cell of $S_R\,\delta t$; and that `max_error` is the shock's own jump, $p_* - p_R$ in pressure
and $u_*$ in velocity, at every offset: a pointwise error saturates at the jump size however far
the shock moves, which is the double penalty.

## The NeurDE grid sequence against the exact solution

The runs are described under [How it was generated](#how-it-was-generated), and the order to
expect under [Why this is the right test](#why-this-is-the-right-test).

- **Units.** NeurDE fills node $i$ (centre $i + \tfrac12$ cells) with the left state where
  $i + \tfrac12 < N/2$. For odd $N$ the diaphragm is the face $x_0 = (N-1)/2$, half a cell left of
  the tube's middle. The reader reads the run in units where $N - 1$ cells and $N - 1$ solver
  steps are one (the reader option `cell` of `kinet_raw`, $1/(N-1)$): the diaphragm is then at
  0.5, velocities keep their lattice values, a cell of the coarser grid is exactly two of the
  finer, and frame $k$ is $t = k/750$ on every grid. The exact solution depends on
  $\xi = (x - 0.5)/t = (i + \tfrac12 - x_0)/s$ after $s$ steps (Toro 2009, Sect. 4.2), so these
  units change no value; they make the three clocks one, which `observed_order` needs, since it
  pairs grids at equal times. The reader takes the states and $\gamma$ from the run and refuses a
  run whose initial jump is not on that face.
- **Reproduced.** At every frame the reader's L1 and L2 errors equal those of the job that ran the
  sequence (`docs/datasets/logs/kinet_runs/_scripts_batch2/compare_sod_exact.py`) to $2 \times
  10^{-13}$: `mae` is $L_1 = \sum_i |e_i| / N$ and `rmse` is $L_2 = (\sum_i e_i^2 / N)^{1/2}$ on
  density and pressure. On the two-channel velocity they are half and $1/\sqrt2$ of these, since
  the transverse channel is zero on both sides.
- **What it measures.** Through `fmeval.analysis.observed_order` at the four evaluated times
  ($t = 0.233$ to $0.333$), density converges at order 0.66 to 0.68 in L1 and 0.32 to 0.40 in L2;
  pressure at 0.78 to 0.83 and 0.56 to 0.71; velocity at 0.72 to 0.93 in L1, while its L2 order
  scatters from 0.08 to 0.91. The orders are below 1 because the error is concentrated at the
  smeared contact and shock. For a jump of height $\Delta$ smeared over a width $w$, the L1 error
  is about $\Delta w$ and the L2 error about $\Delta\sqrt{w}$, so the L2 order is half the L1
  order (my derivation; density, 0.67 and 0.32 to 0.40, follows it). The L1 order of 2/3 for a
  contact is the rate reported for second-order schemes on linearly degenerate waves (Banks,
  Aslam & Rider 2008, *J. Comput. Phys.* 227, 6985–7002: $p/(p+1)$ for a scheme of order $p$;
  their abstract, read on 2026-11-30, not the body of the paper).
- **Read as two-dimensional.** Each run keeps its 5 transverse nodes, across which every field is
  uniform; that axis is declared periodic (the run names no face on it) and the tube's ends
  Neumann, as NeurDE ran them. No degradation is applied to these runs: the candidate replaces
  the ladder but for its clean entry and the `mean_field` anchor, so each row is the solver's
  error alone.
- **Evaluated part.** Every grid at its native resolution, at frames 175, 200, 225 and 250
  (steps 700 to 1000 of the 3001-node run, the times spec 02 names). Costs are in the dataset's
  log.

```bash
python evaluate.py -m dataset=kinet_sod_refinement dataset.trajectory=N751,N1501,N3001 \
    'metrics=[mae,rmse,max_error,shock_set_distance]'
```

## The tube rotated in a square

The runs are described under [How it was generated](#how-it-was-generated).

- **Why it is this page's problem.** These are Sod's states with both pressures multiplied by
  $k = 0.15$. The Euler equations are unchanged by $p \to kp$, $u \to \sqrt k\, u$,
  $t \to t/\sqrt k$, so the solution is Sod's at the time $\sqrt k\, t$, its velocities $\sqrt k$
  times Sod's and its pressures $k$ times (my derivation; the star state of the reader, $p^* =
  0.04547$, $u^* = 0.3592$, $\rho^*_L = 0.42632$, $\rho^*_R = 0.26557$, is Toro's Table 4.3 scaled
  so). And the equations are invariant under rotation, so until a wave reaches a face the field is
  the tube's along the normal: the solution of Eqs. (3) to (7) below at $\xi = s/t$,
  $s = \boldsymbol n \cdot (\boldsymbol x - (\tfrac12, \tfrac12))$, with the velocity $u(s, t)\,\boldsymbol n$ (NeurDE's
  `kinet/reference/riemann/euler_nd.py` states the same). So the reader is `sod_kinet` with the
  option `normal`; no second Riemann solver is written.
- **The window.** Where a tilted front meets a zero-gradient face, the face is not consistent with
  the front, and the run departs from the exact solution there. A disturbance travels no faster
  than the fastest signal of the solution, the largest of $|u| + c$ over its states, here
  $u^* + c^*_R = 0.849$ ($c = \sqrt{\gamma p/\rho}$; the fan's values lie between its edges'). So
  the reader keeps only the cells whose centres lie farther than $0.849\, t$ from every face at
  the run's last time $t = 0.2$: cells 34 to 165 of 200 and 68 to 331 of 400 on both axes, a
  margin of 0.17. Measured on the $45°$, $200^2$ run, the rms pressure error is larger only within
  0.05 of the faces ($1.4 \times 10^{-3}$ against 0.8 to $1.0 \times 10^{-3}$ elsewhere outside the
  central band of the waves), so the margin is safe. Every face of the window is declared
  `neumann`; inside the window it is no boundary of the flow, and no ladder runs on these runs.
- **Reproduced.** On the job's interior box $[0.2, 0.8]^2$, inside the window, the run minus the
  reader's exact solution has the job's rms and maximum errors of density and pressure at
  $t = 0.2$ to their four printed digits, on all four runs (a `data` test pins them).
- **What it measures.** At $t = 0.2$, the only time after the start that the two grids share
  (the solver's step is adaptive; issue 149), through `observed_order` from $200^2$ to $400^2$:

  | Normal | `mae` density | `mae` pressure | `mae` velocity | `rmse` density | `rmse` pressure | `rmse` velocity | `max_error` density | `shock_set_distance` |
  |---|---|---|---|---|---|---|---|---|
  | 30° | 0.61 | 0.78 | 0.84 | 0.32 | 0.54 | 0.46 | 0.02 | 0.96 |
  | 45° | 0.59 | 0.74 | 0.66 | 0.28 | 0.36 | −0.22 | 0.08 | not defined |

  The density L1 order, 0.59 and 0.61, is a little below that of the tube's grid sequence above
  (0.66 to 0.68, a different solver),
  the density L2 order about half its L1 order, and the maximum error does not fall, since a
  captured shock leaves an error of the jump's size in its cell on any grid. The shock detector of
  `shock_set_distance` flags 187 to 503 cells of the shock in the run and the exact solution. At $45°$ on $200^2$ it
  flags the same 187 cells in both, so the distance is 0 and its order undefined; at $30°$ it is
  0.00066 and 0.00034, a fall of about one half per halving of the cell, the order of a front
  placed to within a cell.

```bash
python evaluate.py -m dataset=kinet_oblique_riemann_30deg dataset.trajectory=N200,N400 \
    'metrics=[mae,rmse,max_error,shock_set_distance]' paths.results=<results root>
```

## Equations

### Governing equations

The gas obeys the one-dimensional Euler equations of an inviscid, non-conducting ideal gas, in
conservation form (Toro 2009, Sect. 3.1):

$$
\partial_t \rho + \partial_x(\rho u) = 0, \qquad
\partial_t(\rho u) + \partial_x(\rho u^2 + p) = 0, \qquad
\partial_t E + \partial_x\big(u (E + p)\big) = 0, \tag{1}
$$

with total energy $E = p/(\gamma - 1) + \rho u^2/2$, density $\rho$, velocity $u$, pressure
$p$ and ratio of specific heats $\gamma$. The sound speed is $a = \sqrt{\gamma p/\rho}$.

### Initial data

Sod's problem is Test 1 of Toro (2009), Table 4.1, which the text calls "the so called Sod
test problem":

$$
(\rho, u, p) = \begin{cases} (1,\ 0,\ 1) & x < 0.5 \\ (0.125,\ 0,\ 0.1) & x > 0.5 \end{cases},
\qquad \gamma = 1.4. \tag{2}
$$

### The exact solution

The solution depends on $x$ and $t$ only through $\xi = (x - 0.5)/t$, and it is fixed by the
pressure $p_*$ and velocity $u_*$ of the region between the two outer waves, the *star
region*. With both states at rest and $p_L > p_R$, the left wave is a rarefaction and the
right wave a shock. Then $p_*$ is the root of (Toro 2009, Prop. 4.1, eqs. 4.5–4.8)

$$
f_L(p_*) + f_R(p_*) = 0, \qquad
f_L(p) = \frac{2 a_L}{\gamma - 1}\left[\left(\frac{p}{p_L}\right)^{\frac{\gamma - 1}{2\gamma}} - 1\right], \qquad
f_R(p) = (p - p_R)\sqrt{\frac{A_R}{p + B_R}}, \tag{3}
$$

with $A_R = 2/\big((\gamma + 1)\rho_R\big)$ and $B_R = p_R(\gamma - 1)/(\gamma + 1)$. The left
branch is the rarefaction form of eq. (4.6) and the right branch the shock form of eq. (4.7).
The function is increasing, negative at $p_R$ and positive at $p_L$, so the root is
bracketed by the two initial pressures and found by Brent's method to $10^{-14}$. The star
velocity is Toro's eq. (4.9), which reduces here to

$$
u_* = f_R(p_*). \tag{4}
$$

The star densities follow from the isentropic law across the rarefaction (eq. 4.53) and the
shock relation (eq. 4.57):

$$
\rho_{*L} = \rho_L\left(\frac{p_*}{p_L}\right)^{1/\gamma}, \qquad
\rho_{*R} = \rho_R\,\frac{p_*/p_R + \frac{\gamma - 1}{\gamma + 1}}{\frac{\gamma - 1}{\gamma + 1}\,p_*/p_R + 1}. \tag{5}
$$

The waves travel at these speeds. The rarefaction head and tail are eq. (4.55), with the sound
speed behind the fan $a_{*L} = a_L (p_*/p_L)^{(\gamma - 1)/(2\gamma)}$ of eq. (4.54). The
contact travels at $u_*$, and the shock speed is eq. (4.59):

$$
S_{HL} = -a_L, \qquad S_{TL} = u_* - a_{*L}, \qquad
S_R = a_R\sqrt{\frac{\gamma + 1}{2\gamma}\frac{p_*}{p_R} + \frac{\gamma - 1}{2\gamma}}. \tag{6}
$$

Inside the fan, $S_{HL} < \xi < S_{TL}$, the state is eq. (4.56):

$$
a = \frac{2}{\gamma + 1}\left(a_L - \frac{\gamma - 1}{2}\,\xi\right), \qquad
u = \frac{2}{\gamma + 1}\left(a_L + \xi\right), \qquad
\rho = \rho_L\left(\frac{a}{a_L}\right)^{\frac{2}{\gamma - 1}}, \qquad
p = p_L\left(\frac{a}{a_L}\right)^{\frac{2\gamma}{\gamma - 1}}. \tag{7}
$$

Every cell is assigned to one of five regions by comparing its $\xi$ with $S_{HL}$, $S_{TL}$,
$u_*$ and $S_R$, as in Toro (2009), Sect. 4.5.

### Values

For the data of eq. (2), computed here and checked by the tests against the published exact
solution:

| quantity | value | published in |
|---|---|---|
| $p_*$ | 0.30313 | Toro (2009), Table 4.3 |
| $u_*$ | 0.92745 | Toro (2009), Table 4.3 |
| $\rho_{*L}$ | 0.42632 | Toro (2009), Table 4.3 |
| $\rho_{*R}$ | 0.26557 | Toro (2009), Table 4.3 |
| fan head $S_{HL}$ | −1.18322 | Marzouk (2020), Table 2 |
| fan tail $S_{TL}$ | −0.07027 | Marzouk (2020), Table 2 |
| shock $S_R$ | 1.75216 | Marzouk (2020), Table 2 |

Marzouk (2020), Table 2, also prints the four star values above, the same to every digit.

## How it is sampled

- **Domain and grid.** The domain is $[0, 1)$ on 2048 cells, and each value is the solution at
  a cell centre.
- **Cell averages, if wanted.** Point values place each jump within half a cell. To get cell
  averages instead, set a finer grid with `dataset.reader.grid` and a coarser
  `analysis_grid.resolution`; the conservative remap then averages the fine values.
- **Time window.** The window is 10 frames from $t = 0.1$ to $t = 0.2$.
  - **Start.** The window starts once every discontinuity is well separated on the grid. The
    narrowest region lies between the contact and the shock, and the width of every region
    grows linearly in $t$.
  - **Measured widths, in cells on 2048 cells:**

    | $t$ | fan | fan tail to contact | contact to shock |
    |---|---|---|---|
    | 0.05 | 114 | 102 | 84 |
    | 0.10 | 228 | 204 | 169 |
    | 0.20 | 456 | 409 | 338 |

  - **Why $t = 0.1$.** There the narrowest region is more than ten times the largest
    translation in the default ladder (16 cells), so no degradation can merge two waves.
  - **End.** The window ends at $t = 0.2$, the time at which Marzouk (2020) evaluates the
    problem; Toro (2009) shows $t = 0.25$.
- **Validity.** The exact solution holds until the first wave reaches an end of the domain:
  the shock reaches $x = 1$ at $t = 0.5/S_R = 0.2854$. The reader refuses any later time.

## Boundaries

Both ends of the tube are **Neumann** (zero-gradient) boundaries. Within the window no wave
reaches them, so the solution does not depend on the boundary type. Neumann matches the
ends of the simulations listed above.

The boundary matters for the degradations. Every degradation operator wraps at the edge of
the array, so on this dataset the harness first extends each field by its mirror image. That
is the ghost-cell rule $q_0 = q_1,\ q_{-1} = q_2, \ldots$, which LeVeque (2002), Sect. 7.3.3,
eqs. (7.16)–(7.17), gives for the pressure at a solid wall. It is applied to every field
alike, so it is a zero-gradient wall rather than a solid wall for the velocity, whose normal
component LeVeque mirrors with a change of sign. Within the window the velocity is zero near
both ends, so the two agree there. The harness then applies the operator and crops the
result back to the domain. In practice:

- **A translation** reflects at the wall rather than bringing in the far end of the domain.
- **A blur** sees a mirrored neighbour at the wall.
- **The severity calibration** is measured on the same extended field.

A metric that needs a periodic domain is **not run** on this dataset. That covers every metric
built on a Fourier transform or a wrap-around difference; the
[catalogue](../catalogue.md) and each metric's page say which.

## What the evaluation sees

Measured with `python evaluate.py 'metrics=[mse,mae,nrmse]' dataset=sod_shock_tube` and the
default ladder on 2026-10-20. These are facts about this field, not defects.

- **Characteristic length.** The calibrated length is longer than the domain: about 3000
  cells for density and pressure, and 740 for velocity, measured on the extended field of
  4096 cells. Most of the energy of a step sits in its largest scale. The calibrated blur
  widths, which are fractions of this length, are therefore wide: the harsher ones smooth
  over much of the tube.
- **Median blur.** It leaves every field unchanged at every level and is excluded as
  degenerate. A median filter preserves a step and a constant plateau exactly.
- **The sharp high-pass** leaves density and pressure unchanged at every level.
- **The spectral filters repeat.** On density and pressure several low- and high-pass levels
  repeat a milder level's experiment, because nearly all of their energy is in a few
  shells.
- **The damage anchor is exact here; the large-translation probe is not a twin.** Damage 1 is
  the value each metric gives the field's spatial mean (`mean_field`), which needs no boundary
  handling: for mean squared error it is the spatial variance of each frame exactly. The probe
  that moves the reference by a large random offset (`uncorrelated`) rolls the mirror-extended
  tube and crops it, which flips the step, so the moved copy is anti-correlated with the
  reference rather than unrelated to it. Measured with `python evaluate.py
  'metrics=[mse,mae,nrmse]' dataset=sod_shock_tube paths.data_url=null` on 2026-10-29 (run
  `comparison_1793302112`): its median `energy_changed`, 2 for an unrelated field of the same
  variance, is 3.46 on density and 3.49 on pressure, and its mean squared error damage is 3.29
  on both, against 1.98 and 1.86 for the Gaussian impostor. Read the probe as the score of that
  mirrored copy, not of an unrelated field (`judgements/001`).

## Citing it as evidence

A metric that needs a shock or pressure, which `kinet_re5e4` lacks, takes its page's
evidence from a run on this dataset, with the reader's own 10 frames and the default ladder:

```bash
python evaluate.py metrics=[<name>] dataset=sod_shock_tube paths.data_url=null
python -m fmeval.cards evidence <name> --results results/<name>_<stamp>
```

The page's run summary then calls the numbers an analytic check, in the words
`evidence_datasets` in `configs/cards/default.yaml` gives: they say the metric locates and
scores a known shock correctly, and nothing about turbulence. A metric declaring
`requires_periodic` is not run here, and `evaluate.py` writes no folder for it.

## References

- Sod, G. A. (1978). A survey of several finite difference methods for systems of nonlinear
  hyperbolic conservation laws. *Journal of Computational Physics* 27(1), 1–31.
  <https://doi.org/10.1016/0021-9991(78)90023-2>. The full text was not opened for this page
  (the publisher's page and the HAL deposit refused an automated reader on 2026-11-30); the
  volume, issue and pages were checked against the Crossref record, and that the paper compares
  difference methods on a shock tube problem against the abstract on its OSTI record
  (<https://www.osti.gov/biblio/6812922>, which misprints the volume as 26).
- Toro, E. F. (2009). *Riemann Solvers and Numerical Methods for Fluid Dynamics: A Practical
  Introduction*, 3rd ed. Springer. Chapter 4, "The Riemann Problem for the Euler Equations";
  Sect. 3.1 for eq. (1). <https://doi.org/10.1007/b79761>. Pages 115–116 of Chapter 4 (pp.
  115–162, <https://doi.org/10.1007/b79761_4>) read on 2026-11-30 in the publisher's preview; the
  equation and table numbers cited beyond them are as earlier authors of this page and of
  `fmeval/data/analytic.py` recorded them, not re-read for this page.
- Marzouk, O. A. (2020). The Sod gasdynamics problem as a tool for benchmarking face flux
  construction in the finite volume method. *Scientific African* 10, e00573.
  <https://doi.org/10.1016/j.sciaf.2020.e00573>. Read on 2026-11-30 in the journal version
  posted as arXiv:2108.01709: Introduction, Tables 1 and 2, and the evaluation time $t = 0.2$.
- LeVeque, R. J. (2002). *Finite Volume Methods for Hyperbolic Problems*. Cambridge University
  Press. Sect. 7.3.3, "Solid Walls". <https://doi.org/10.1017/CBO9780511791253>. Not opened for
  this page.
- Roy, C. J. (2005). Review of code and solution verification procedures for computational
  simulation. *Journal of Computational Physics* 205(1), 131–156.
  <https://doi.org/10.1016/j.jcp.2004.10.036>. Read on 2026-11-30 from a copy of the journal
  version: Sect. 2.3 (p. 134) and Sect. 3.5.6 (p. 154), which cites Carpenter, M. H. and Casper,
  J. H. (1999), Accuracy of shock capturing in two spatial dimensions, *AIAA Journal* 37(9),
  1072–1079 (not opened).
- Banks, J. W., Aslam, T. and Rider, W. J. (2008). On sub-linear convergence for linearly
  degenerate waves in capturing schemes. *Journal of Computational Physics* 227(14), 6985–7002.
  <https://doi.org/10.1016/j.jcp.2008.04.002>. Abstract read on 2026-11-30 on Sandia's
  publication page; the body was not opened.
