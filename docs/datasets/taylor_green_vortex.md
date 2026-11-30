# Taylor–Green vortex

!!! note "Computed, and simulated against the computed answer"
    `taylor_green_2d` is the exact solution of a textbook problem, computed on the fly whenever
    a frame is read. It tests the evaluation harness against an answer known in advance. It is
    not evidence about a simulated flow, so no metric's page cites it.
    `helmholtz_mixture_2d`, the vortex plus an exact acoustic mode, is registered as evidence,
    as an analytic check. `kinet_taylor_green_diffusive` and `kinet_taylor_green_fixed_mach`
    are lattice-Boltzmann runs of the vortex on four grids, each scored against the exact
    solution on its own cells (section "NeurDE's runs against the exact solution"); both are
    registered as evidence of a solver's observed order.

## The problem

A periodic array of counter-rotating vortices in an incompressible viscous fluid. The pattern
never changes shape: viscosity only shrinks its amplitude, exponentially in time. Because the
nonlinear term is balanced exactly by the pressure, the Navier–Stokes equations are solved in
closed form. That makes this the standard check that a solver, or a diagnostic, gets
derivatives, decay rates and pressure right. Taylor (1923) gave the two-dimensional solution.
Taylor and Green (1937) studied the three-dimensional flow that grows from a related initial
condition, and its compressible, low-Mach version is a common benchmark (DeBonis 2013). That
three-dimensional flow becomes turbulent and has no closed form.

The page holds four configurations of this one flow. Two are computed from closed forms: the
vortex alone, and the vortex with an exact sound wave added to it ([An acoustic
part](#an-acoustic-part)). Two are runs of a lattice-Boltzmann solver on four grids each, scored
against the closed form ([NeurDE's runs against the exact
solution](#neurdes-runs-against-the-exact-solution)).

## What it tests

Every number a metric returns on these configurations is known in advance, or follows from a
known law, so they test whether a metric and the harness around it compute what they claim,
not how a metric behaves on turbulence. Each configuration's label in `evidence_datasets`
(`configs/cards/default.yaml`) ends "nothing about turbulence".

| Configuration | What metrics are tested on with it |
|---|---|
| `taylor_green_2d` | The harness itself, against an answer known in advance; it is a fixture, not evidence (`docs/decisions.md`). Three candidates with an exact error at every step, a wrong viscosity, a phase drift and persistence ([Candidates with a known error](#candidates-with-a-known-error)), give the thirteen metrics whose cards report an error per step an exact error-against-step curve (build-order step 9; the log, section `taylor_green_2d`). A test pins `kinetic_energy`, `enstrophy` and `palinstrophy` to their closed forms and to the decay laws $dE/dt = -2\nu\Omega$ and $d\Omega/dt = -2\nu P$ (build-order step 6). The degradation ladder on a single Fourier mode, whose degenerate cases are listed under [What the evaluation sees](#what-the-evaluation-sees) |
| `helmholtz_mixture_2d` | The two parts of a velocity's Helmholtz split, its solenoidal part (no divergence) and its dilatational part (no curl), each known in closed form: a curl-based metric such as `enstrophy` or `palinstrophy` must read the vortex alone; the degradation `scale_dilatational`, which multiplies the dilatational part by a known factor, has an exact answer for every metric; and a wrong sound speed is a candidate whose error is purely dilatational ([Known answers](#known-answers); build-order step 14; spec 10). The only stored field with a compressive part, `kinet_re5e4`, holds 1e-6 to 1e-5 of its velocity's fluctuation energy in it, too little for any of these tests (spec 10, Sect. 1) |
| `kinet_taylor_green_diffusive` | How each metric's value on a solver's error changes when the cell is halved, on four grids, read as an observed order per metric, field, time and pair of grids. The solver's error falls as the square of the cell size here, so Roy's two norms, `max_error` and `rmse`, and their rescalings should read order 2 (spec 02, Sects. 3 and 4.1; build-order step 16) |
| `kinet_taylor_green_fixed_mach` | The same, on a sequence whose error stops falling at a floor set by the Mach number, so those norms should read an order near 0: whether a metric reads a floor as a floor |

A grid sequence of this kind is how the solver-verification field evaluates an error norm:
the error against the exact solution on grids refined by a factor of two, and the rate at which
it falls, the *observed order of accuracy* $p$ of eq. (10) below (Roy 2005, Sect. 2.3.2, Eqs.
5 to 8). For every other metric run on the two NeurDE sequences the observed order is recorded
with no expected value stated.

## Why this is the right test

- **The answer is exact for the full nonlinear equations.** The velocity of eq. (3) "is an
  exact solution of the two-dimensional incompressible Navier–Stokes equations. The advective
  term is balanced by the pressure gradient, and the vortex array decays by viscous diffusion
  without changing shape" (dos Santos and Siebert 2026, Sect. 3.2, citing Taylor 1923). So
  every field, every energy and every metric's value on the reference and on each candidate is
  a closed form, and `tests/test_analytic_datasets.py` checks them through the pipeline to
  round-off ([Known answers](#known-answers)). A disagreement is a bug, not a property of the
  flow.
- **The parts of the acoustic mixture do not interact.** The linearised compressible equations
  split into a vorticity mode and a sound mode (Chu and Kovásznay 1958, abstract: "three modes
  of fluctuations exist, each one of which is a familiar type of disturbance"; an isothermal gas
  has no entropy mode), so the vortex and the sound wave of `helmholtz_mixture_2d` add to an
  exact solution of the linear equations, each part set at any energy fraction.
- **A grid sequence against an exact answer is the strictest test of a solver's error.** Roy
  (2005, Sect. 2.3, p. 134) calls the order of accuracy test "the most rigorous code
  verification test", and with the exact solution known "only two solutions are required to
  obtain the observed order of accuracy" (Sect. 2.3.2, p. 136). The NeurDE sequences give three
  pairs of grids at four times each.
- **This case at this Reynolds number is the lattice-Boltzmann field's own convergence test.**
  dos Santos and Siebert (2026, Sects. 3.2 and 4.2) run the same two-dimensional vortex at
  $\mathrm{Re} = 50$ under diffusive scaling, the Mach number falling in proportion to the inverse
  of the grid size, and find that the plain BGK collision, among others, converges "at second
  order: the error decreases by a factor of four at each refinement". So the order a metric
  should read on `kinet_taylor_green_diffusive` is known from outside this repository, and
  measured here too ([What the runs show](#what-the-runs-show)).
- **The fixed-Mach sequence has a known reason to stall.** A lattice-Boltzmann solver has two
  leading errors, one of order $h^2$ and one of order $\mathrm{Ma}^2$, and only diffusive
  scaling makes the second shrink with the first
  (`dataset_specs/02_grid_refinement_known_solution.md`, Sect. 4.0, which cites dos Santos and
  Siebert 2026 and Yu et al. 2023 for it). So the first sequence should converge at order 2 and
  the second should stop at a floor. Both do, as measured below.
- **Each run is compared on its own cells.** The exact solution is evaluated at each run's cell
  centres and saved times, so no remap onto a common grid adds an error of its own order (spec
  02, Sect. 3, rule 1), and the two agree at the initial frame to $10^{-14}$ ([How a run is
  compared](#how-a-run-is-compared)).
- **Every axis is periodic**, so every metric and degradation runs on these fields without
  boundary handling.

**Its limits.**

- **`taylor_green_2d` is one sample.** Every frame is a scalar multiple of the first, so the
  frames add no independent evidence and a statistic computed per frame takes the same value in
  each. That is why it stays out of `evidence_datasets` (`docs/decisions.md`); a candidate does
  not change that, because the truth's frames are what a card would cite (the log, decision 7
  of `taylor_green_2d`). The vorticity of `helmholtz_mixture_2d`, the vortex's alone, has the
  same property.
- **One Fourier mode.** All the energy of velocity and vorticity sits at one wavenumber, so the
  sharp spectral degradations are degenerate on it and the Gaussian impostor is a translation
  ([What the evaluation sees](#what-the-evaluation-sees)). The single mode is also why the
  solution exists: Roy (2005, Sect. 2.4, p. 136) notes that exact solutions of complex equations
  "often involve significant simplifications". Here the advective term is balanced entirely by
  the pressure, so no energy moves between scales, and nothing in these fields is turbulent,
  sharp or shocked (our reading).
- **The acoustic mixture is exact only for the linear equations.** The sum of the vortex and the
  sound wave is not a solution of the nonlinear compressible equations, in which the two modes
  interact (Chu and Kovásznay 1958, abstract); the dataset is a field with known parts, not a
  flow a solver would produce (our reading).
- **The solver is weakly compressible; the exact solution is not.** A lattice-Boltzmann solver
  "actually simulate[s] a compressible but usually isothermal fluid at some small but finite
  Mach number", whose density fluctuations are of order $\mathrm{Ma}^2$ (Dellar 2001, abstract
  and Sect. I). The run's density deviation is part of its error that these datasets do not
  score ([What the evaluation sees on these
  runs](#what-the-evaluation-sees-on-these-runs)), and part of its velocity error is
  dilatational, oscillating with a phase that differs between grids, which scatters velocity's
  per-time order ([What the runs show](#what-the-runs-show)). Its cause was not measured.
- **The solver's initial state was not checked.** Started from equilibrium populations, without
  the non-equilibrium part that carries the initial stress, a lattice-Boltzmann run of this
  vortex has errors "two to about four and a half times larger" (dos Santos and Siebert 2026,
  Sect. 3.2). Whether NeurDE's `initialization_policy: analytic` seeds that part was not checked;
  the measured order 2 is consistent with either (the log, 2026-11-27 entry of the NeurDE
  sequences).
- **No degradation ladder on the NeurDE sequences.** Each run is a candidate, so the trend in
  degradation and the impostor check of the other datasets do not apply to them.

## How it was generated

**The computed configurations.** `taylor_green_2d` and `helmholtz_mixture_2d` are computed on
the fly by the reader `TaylorGreen2D` (format `taylor_green_2d`, `fmeval/data/analytic.py`) from
the closed forms of eqs. (3), (5) and (6), and, for the acoustic part, eq. (8), at the cell
centres of the periodic box $[0, 2\pi)^2$ ([Taylor's solution](#taylors-solution) and the
sections after it; [How it is sampled](#how-it-is-sampled)). Nothing is stored. The viscosity, grid and window are reader
options, for example `+dataset.reader.nu=0.05`.

**The NeurDE runs.** The standard test of a numerical solver is its error against an exact solution on a sequence
of refined grids, whose rate of fall is the solver's observed order of accuracy. NeurDE's
lattice-Boltzmann solver (D2Q9, entropic BGK, weakly compressible and isothermal), on its branch
`perf/cleanup` at commit `d1cd353b8`, ran the vortex
of eq. (3) at $\mathrm{Re} = 50$ on $64^2$, $128^2$, $256^2$ and $512^2$ cells, each run to the
same time $1.0029\,t_d$, where $t_d = 1/(2\nu)$ is the time in which the velocity falls by $1/e$.
There are two sequences:

- **Diffusive scaling** (`kinet_taylor_green_diffusive`): the Mach number falls with the cell
  size, $\mathrm{Ma} = 0.08 \cdot 64/N$, so the solver step shrinks as $h^2$. Saved at 40 times.
- **Fixed Mach number** (`kinet_taylor_green_fixed_mach`): $\mathrm{Ma} = 0.1$ on every grid, the
  solver step shrinking as $h$. Saved at 32 times.

NeurDE ([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named
kinet; the configuration names, the reader `kinet_raw` and the data paths keep the old name. The
runs are NeurDE's; the exact solution each is scored against is computed in this repository, by
the reader `taylor_green_kinet` in `fmeval/data/analytic.py` ([How a run is
compared](#how-a-run-is-compared)).

A lattice-Boltzmann solver evolves the distribution of particles over a few discrete
velocities, nine in two dimensions for D2Q9, whose moments are the density and the momentum;
the BGK collision relaxes that distribution toward a local equilibrium, and NeurDE's entropic
stabiliser adjusts the relaxation cell by cell. Each run was converted from NeurDE's file by
`python -m fmeval.data.convert_kinet`, which keeps the initial condition as frame 0 and drops
the gauge pressure, so a diffusive run holds 41 frames and a fixed-Mach run 33. The reader
`taylor_green_kinet` maps the run's lattice units to those of eq. (3) by eq. (9)
([How a run is compared](#how-a-run-is-compared)).

The key variables, where each is set. The eight runs are case `taylor_green_vortex/Re-50k_Ma-1en1`
of NeurDE with the Reynolds number lowered to 50 and the grid, steps, Mach number and save cadence
set on each command. Each run's saved configuration differs from the $64^2$ diffusive run's,
[`tg_re50_diffusive_N64/config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_diffusive_N64/config.yaml),
only in the grid, the steps, the Mach number and the output folder named by the run's identity
key (the save cadence is on the command), and each run's command and job are in the
`RUN.txt` beside its configuration (for example
[`tg_re50_diffusive_N64/RUN.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_diffusive_N64/RUN.txt)).

| Variable | Value | Where it is set |
|---|---|---|
| Solution | Eq. (3) with the pressure of eq. (5) and the vorticity of eq. (6); in `helmholtz_mixture_2d` plus the acoustic part of eq. (8) | `TaylorGreen2D` in `fmeval/data/analytic.py` |
| Domain and boundaries | $[0, 2\pi)^2$, periodic in x and y; a NeurDE run's box of $N$ lattice units, also periodic, is mapped onto it by eq. (9) | `TaylorGreen2D.BOX`; `case.boundary_conditions.Periodic` of the case and `KinetRawTrajectory(box=2 pi)` for a run |
| Viscosity | $\nu = 0.01$ (`taylor_green_2d`, `helmholtz_mixture_2d`); $\nu = 2\pi/\mathrm{Re}$ in the units of eq. (3) for the runs | reader option `nu` (default); for the runs, `case.physics.parameters.reynolds=50` on the command, with $\mathrm{Re} = u_l N/\nu_l$ on the box side |
| Grid | $256^2$ (`taylor_green_2d`); $64^2$ (`helmholtz_mixture_2d`); $64^2$, $128^2$, $256^2$, $512^2$ for each NeurDE sequence, one per `dataset.trajectory` (`N64` to `N512`) | reader option `grid` (default) and `reader.grid` in `configs/dataset/helmholtz_mixture_2d.yaml`; `case.discretization.spatial.grid` on each run's command |
| Window | 10 frames, $t = 0$ to 50, one $t_d$ (`taylor_green_2d`); 9 frames, $t = 0$ to 1.1, half an acoustic period (`helmholtz_mixture_2d`); each run to $1.0029\,t_d$ | reader options `n_frames`, `t_start`, `t_end` (defaults) and `reader.n_frames`, `reader.t_end`; `case.discretization.temporal.grid` on each run's command (880 to 56320 steps diffusive, 704 to 5632 fixed-Mach) |
| Acoustic part | sound speed $c = 2$, the mirror image of the vortex at amplitude 1 (`{kind: potential, mode: [1, 1], amplitude: 1.0}`), longitudinal viscosity $\nu_L = 2\nu$ | `reader.sound_speed` and `reader.acoustic` in `configs/dataset/helmholtz_mixture_2d.yaml`; `longitudinal_viscosity` left at its default |
| Mach number | $0.08 \cdot 64/N$ (0.08, 0.04, 0.02, 0.01) diffusive; 0.1 fixed | `case.physics.parameters.mach` on the command |
| Lattice and collision | D2Q9 (`use_static_weights: true`), `entropic_BGK` with the `entropic` stabiliser (`max_iterations: 50`), entropic equilibrium | `case.lattice`, `case.collision` and `case.simulate_equilibrium_closure` of the case |
| Initial condition | the vortex of eq. (3) with wavenumber `k: 1`, `initialization_policy: analytic`, density 1 | `case.initial_conditions` and `case.physics.parameters` of the case |
| Saved frames of a run | every 22 to 1408 steps diffusive (40 times), every 22 to 176 steps fixed-Mach (32 times), plus the initial condition | `io.save_every_n` on the command |
| Precision | float64 | `precision.dtype` |
| Evaluated frames | all 10 of `taylor_green_2d` (the ladder is run on 3, `dataset.time.reduction=4`); all 9 of `helmholtz_mixture_2d`; four per run, $t = 0.25$, $0.5$, $0.75$ and $1.0\,t_d$: frames 10, 20, 30, 40 diffusive and 8, 16, 24, 32 fixed-Mach | `time` in `configs/dataset/kinet_taylor_green_diffusive.yaml` and `configs/dataset/kinet_taylor_green_fixed_mach.yaml`; the ladder's override in the comment block of `configs/dataset/taylor_green_2d.yaml` |
| Fields | velocity, pressure, vorticity (computed); velocity and vorticity (runs) | `fields` in each configuration and in the fragment `configs/dataset/_kinet_taylor_green.yaml` |
| Software and jobs | NeurDE `perf/cleanup` at `d1cd353b8` (whether its tree had uncommitted changes is not recorded), one A100 per job; jobs 62100815, 62101127, 62101400, 62101401 and 62101725, 133 to 552 s wall per run | each `RUN.txt` |

The runs, their identity keys and save cadences, and the conversion are listed in the log,
`docs/datasets/logs/taylor_green_vortex.md`, section `kinet_taylor_green_diffusive` and
`kinet_taylor_green_fixed_mach`; the job's own comparison with the exact solution is in
`docs/datasets/logs/kinet_runs/taylor_green_re50/_results/`
([on GitHub](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/taylor_green_re50)).

### Variations of this problem in the repository

| Configuration | What it is | Readable here |
|---|---|---|
| `taylor_green_2d` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/taylor_green_2d.yaml)) | The exact solution below, viscosity $\nu = 0.01$, on $256^2$ cells, 10 frames from $t = 0$ to $t = 50$, when the velocity has fallen to $1/e$ of its initial size | Yes, computed |
| `helmholtz_mixture_2d` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/helmholtz_mixture_2d.yaml)) | The same vortex plus its curl-free mirror image, an exact acoustic mode at sound speed 2 (section "An acoustic part"), on $64^2$ cells, 9 frames over half an acoustic period, $t = 0$ to $1.1$ | Yes, computed |
| `kinet_taylor_green_diffusive` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_taylor_green_diffusive.yaml), with the shared [fragment](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/_kinet_taylor_green.yaml); solver configurations of [$64^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_diffusive_N64/config.yaml), [$128^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_diffusive_N128/config.yaml), [$256^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_diffusive_N256/config.yaml), [$512^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_diffusive_N512/config.yaml)) | NeurDE's run of the vortex at $\mathrm{Re} = 50$ on $64^2$, $128^2$, $256^2$ and $512^2$ cells under diffusive scaling ($\mathrm{Ma} = 0.08 \cdot 64/N$), each scored against the exact solution on its own cells; chosen with `dataset.trajectory=N64` to `N512` | Yes, converted (436 MB) |
| `kinet_taylor_green_fixed_mach` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_taylor_green_fixed_mach.yaml), with the same fragment; solver configurations of [$64^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_fixedMa0p1_N64/config.yaml), [$128^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_fixedMa0p1_N128/config.yaml), [$256^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_fixedMa0p1_N256/config.yaml), [$512^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/taylor_green_re50/tg_re50_fixedMa0p1_N512/config.yaml)) | The same four grids at a fixed $\mathrm{Ma} = 0.1$, where the error stops falling | Yes, converted (351 MB) |

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/taylor_green_2d_dynamics.webm"></video>

*The vorticity of `taylor_green_2d`, the exact solution its reader computes: 101 frames from
$t = 0$ to 50, 0.5 apart, every one drawn (a stride of 1), shown at 10 per second on one colour
range shared by every frame, $[-1.9997, 1.9997]$ (the extremes of $2\sin x\sin y$ at the cell
centres), on the $256^2$ grid the metrics are tested on. The configuration evaluates 10 of these times; the video samples
the same closed form at 101 under the override `+dataset.reader.n_frames=101`, by
`python -m fmeval.cards dynamics taylor_green_2d --video vorticity --override +dataset.reader.n_frames=101`,
with the frames, the override and the colour range in
`docs/datasets/_generated/taylor_green_2d_dynamics.json`.* If the video does not play (Safari
before version 16, or Safari on iOS before 17.4),
[download it](_generated/taylor_green_2d_dynamics.webm).

On one shared colour range the four vortex cells only fade, to $1/e$ of their strength at
$t = 50$, and never move or change shape: that is the whole of the flow's dynamics, and the
reason every frame is a scalar multiple of the first.

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/helmholtz_mixture_2d_dynamics.webm"></video>

*The pressure of `helmholtz_mixture_2d`, computed by its reader: 89 frames from $t = 0$ to
1.1, 0.0125 apart, every one drawn (a stride of 1), shown at 9 per second on one colour range
shared by every frame, $[-2.304, 3.277]$, on the $64^2$ grid the metrics are tested on. The configuration evaluates 9 of
these times; the video samples the same closed form at 89 under the override
`dataset.reader.n_frames=89`, by
`python -m fmeval.cards dynamics helmholtz_mixture_2d --video pressure --override dataset.reader.n_frames=89`,
with the frames, the override and the colour range in
`docs/datasets/_generated/helmholtz_mixture_2d_dynamics.json`.* If the video does not play,
[download it](_generated/helmholtz_mixture_2d_dynamics.webm).

The pressure is the field in which the acoustic part shows as a pattern of its own. It is the
vortex's pressure of eq. (5), $(\cos 2x + \cos 2y)/4$ fading slowly, plus the acoustic
$c^2\rho'$, whose pattern is $\cos x\cos y$. At $t = 0$ the mirror image starts at rest density,
so the first frame is the vortex's pressure alone, faint on the shared range. The acoustic
density then grows in place, peaks near $t = 0.55$, a quarter of an acoustic period, with
maxima at the corners and the centre of the box, and falls back to nearly zero at $t = 1.1$: one
half-cycle of a standing wave, which oscillates where it is rather than travelling. Pressure was
chosen because each velocity component is one fixed pattern times a changing factor,
$(D - f)\sin x\cos y$ and $-(D + f)\cos x\sin y$ with $D$ and $f$ as in "Known answers" (our
derivation from eqs. (3) and (8), matched by the reader's frames: the $x$-velocity is zero at
$t = 0$ and the $y$-velocity at $t = 1.1$), so its video would only brighten or fade, and the
vorticity is the vortex's alone, which the first video shows.

There is no third video. The two NeurDE sequences evaluate their runs against the exact
solution, and their reader, `taylor_green_kinet`, returns that solution, not the run; a video
drawn from a run itself (with `dataset.format=kinet_raw`) would show the same four cells fading
over the same span, $1.0029\,t_d$ against the first video's exactly one $t_d$, because the run
differs from the exact solution by about $10^{-4}$ of the amplitude, far below what a colour
range can show. No dynamics figure is drawn for these datasets: their frames are the exact solution, which the
figures of `taylor_green_2d` below already show, and the runs differ from it by less than a
figure can show.

The figures show each field of `taylor_green_2d` at five of its ten tested times (frames 0, 2, 4,
6 and 9), on shared colour limits, on the $256^2$ grid the metrics are tested on, so the decay is visible as fading. They were drawn by
`python -m fmeval.cards dynamics taylor_green_2d`, and the numbers behind each are in the JSON
beside it under `docs/datasets/_generated/`.

![x-velocity at five times](_generated/taylor_green_2d_velocity_x.png)

![y-velocity at five times](_generated/taylor_green_2d_velocity_y.png)

![Pressure at five times](_generated/taylor_green_2d_pressure.png)

![Vorticity at five times](_generated/taylor_green_2d_vorticity.png)

The two stills below show what each NeurDE sequence scores: the exact solution beside the run, at
the last tested frame, on the run's own cells, on one colour range, with the run's difference from
the exact solution below it on its own signed range, where an error of $10^{-4}$ of the amplitude
becomes visible. Each title calls the exact solution the "reference" and the run the "prediction",
the tool's names for the two sides. The drawing tool draws one run per configuration, so each is
drawn on its configuration's default grid, `N64`, the coarsest of the four. The finer grids are
drawn the same way with `--override dataset.trajectory=N128` (to `N512`): on $512^2$ the largest
difference falls to $6.1 \times 10^{-6}$ for the diffusive run but is $1.35 \times 10^{-3}$ for
the fixed-Mach one, larger than on $64^2$, the floor described under [What it tests](#what-it-tests)
(measured for this page with the same command at the same frames).

![The exact solution beside the 64 x 64 diffusive run](_generated/kinet_taylor_green_diffusive_scored.png)

*`kinet_taylor_green_diffusive` at frame 40, $t = 3.99 = 1.0029\,t_d$, its last tested frame, on
the $64^2$ cells of the `N64` run, the grid it is tested on: the exact solution on those cells
beside the run, both on $[-0.732, 0.732]$, the difference reaching $3.9 \times 10^{-4}$; drawn by
`python -m fmeval.cards dynamics kinet_taylor_green_diffusive --scored vorticity`, with the
numbers in `docs/datasets/_generated/kinet_taylor_green_diffusive_scored.json`.*

![The exact solution beside the 64 x 64 run at Ma = 0.1](_generated/kinet_taylor_green_fixed_mach_scored.png)

*`kinet_taylor_green_fixed_mach` at frame 32, $t = 3.99 = 1.0029\,t_d$, its last tested frame, on
the $64^2$ cells of the `N64` run, the grid it is tested on: the exact solution on those cells
beside the run, both on $[-0.733, 0.733]$, the difference reaching $6.3 \times 10^{-4}$; drawn by
`python -m fmeval.cards dynamics kinet_taylor_green_fixed_mach --scored vorticity`, with the
numbers in `docs/datasets/_generated/kinet_taylor_green_fixed_mach_scored.json`.* The two errors
have different patterns, both smooth and repeating in each of the four vortex cells (our reading
of the figures). At $64^2$ the diffusive run's Mach number is 0.08 and this one's 0.1, so the two
runs differ in their Mach number as well as in their scaling.

## Candidates with a known error

The reader option `candidate` names parameters of the solution to change. The reader then
supplies, beside its own frames, the same solution with those parameters, and `evaluate.py`
scores it against the frames at every step as it scores a forecast: the rows are labelled
`forecast` and carry the step and time since the first frame (`lead_step`, `lead_time`), and
the ladder is not run except for its clean entry and the damage anchor `mean_field`, which is
itself the climatology reference (the field's spatial mean). Both sides are exact, so every
metric's error at every step is known in advance. With $D = e^{-2\nu t}$:

| Override | Candidate | Exact error on velocity |
|---|---|---|
| `'+dataset.reader.candidate={nu:0.02}'` | A wrong viscosity $\nu'$, so $D' = e^{-2\nu' t}$ | The candidate is the truth times $D'/D$: mean squared error $\tfrac14 (D - D')^2$, `nrmse` $\lvert 1 - D'/D \rvert$, `spectrum_l2` $\lvert 1 - (D'/D)^2 \rvert$ |
| `'+dataset.reader.candidate={drift:[0.03,-0.05]}'` | A phase drift: the truth translated by $\boldsymbol\delta = \mathbf{U} t$, $\mathbf{U}$ the drift | Mean squared error $\tfrac12 D^2 (1 - \cos\delta_x \cos\delta_y)$; kinetic energy, enstrophy, palinstrophy and `spectrum_l2` equal the truth's at every step |
| `'+dataset.reader.candidate={nu:0}'` | Persistence, the first frame at every step, when the window starts at $t = 0$ | The wrong-viscosity row with $D' = 1$ |

The derivations are in `dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`,
Sect. 3.3, and `tests/test_analytic_datasets.py` asserts them through the pipeline for the
thirteen metrics whose cards report an error per step, on two non-square grids, to $10^{-12}$
relative. The translated vortex solves eq. (1) only with the uniform flow $\mathbf{U}$ added,
so `drift` is meant for the candidate and the reader's own frames keep its default of zero.

## NeurDE's runs against the exact solution

The runs and their two sequences are described under [How it was
generated](#how-it-was-generated), and why the two sequences should differ under [Why this is
the right test](#why-this-is-the-right-test).

### How a run is compared

The reader `taylor_green_kinet` (`fmeval/data/analytic.py`) takes one converted run, evaluates
the exact solution of eq. (3) at the run's own cell centres and saved times, and offers the run
as its candidate, so `evaluate.py` scores the run against it at every frame, as it scores any
candidate (section "Candidates with a known error"). Every row carries the run's resolution in
`param_resolution`. NeurDE places node $i$ at $(i + \tfrac12)\,2\pi/N$, the cell centre the
reader samples: the two agree at the initial frame to $10^{-14}$, where half a cell's offset
would leave an error of order $h$.

NeurDE works in lattice units: a cell is 1 long, a solver step lasts 1, and the initial velocity
amplitude is $u_l$. The reader expresses the run in the units of eq. (3), with the box $2\pi$ and
$U_0 = 1$, from the run's own $u_l$, $\nu_l$ and box side $N$ (its `normalization_plan`):

$$
h = \frac{2\pi}{N}, \qquad \mathbf{u} = \frac{\mathbf{u}_l}{u_l}, \qquad
\omega = \frac{\omega_l}{u_l h}, \qquad t = s\,u_l h = 2\pi\,t_c, \qquad
\nu = \frac{\nu_l h}{u_l} = \frac{2\pi}{\mathrm{Re}}, \tag{9}
$$

where $s$ counts solver steps, $t_c = s\,u_l/N$ is NeurDE's clock `time_convection` (the time
the converted file stores) and $\mathrm{Re} = u_l N/\nu_l$ is NeurDE's Reynolds number on the box
side. The mapping is this repository's derivation. Without it the diffusive sequence would be
compared in lattice units, where $u_l$ halves at each refinement and every velocity error
would gain a factor $1/2$, adding one to the observed order.

The observed order between two grids of $N_k$ and $N_{k+1} = 2N_k$ cells, with error norms $L_k$
and $L_{k+1}$, is (Roy 2005, Eq. 8)

$$
p = \frac{\ln (L_k / L_{k+1})}{\ln 2}. \tag{10}
$$

Run a sequence and read its orders with

```bash
python evaluate.py -m dataset=kinet_taylor_green_diffusive \
    dataset.trajectory=N64,N128,N256,N512 'metrics=[rmse,max_error]'
```

then `fmeval.analysis.observed_order(fmeval.io.load_runs(<the four folders>),
anchor_label="mean_field")`.

### What the runs show

The root-mean-square velocity error, averaged over every saved time, divided by $U_0$, and its
observed order. These are the job's numbers (`docs/datasets/logs/kinet_runs/taylor_green_re50/
_results/`), which this reader reproduces frame by frame to $2\times10^{-11}$ relative:

| Cells | Diffusive error | Order | Fixed-Mach error | Order |
|---|---|---|---|---|
| $64^2$ | $3.240\times10^{-4}$ | | $3.872\times10^{-4}$ | |
| $128^2$ | $8.074\times10^{-5}$ | 2.00 | $4.109\times10^{-4}$ | $-0.09$ |
| $256^2$ | $2.048\times10^{-5}$ | 1.98 | $4.294\times10^{-4}$ | $-0.06$ |
| $512^2$ | $4.824\times10^{-6}$ | 2.09 | $4.274\times10^{-4}$ | 0.01 |

Read per time by `observed_order` at the four evaluated times ($t = 0.25$, $0.5$, $0.75$ and
$1.0\,t_d$), with `rmse` and `max_error`:

- **Diffusive scaling.** Vorticity gives order 1.99 to 2.01 at every time and pair of grids.
  Velocity scatters about 2, from 1.60 to 2.64, because part of its error is dilatational (its
  divergence is not zero): 2% to 64% of the error's energy, by frame and grid, measured with
  `fmeval.derived.helmholtz_split`. That part oscillates in time with a phase that differs
  between grids. Vorticity, a curl, does not see it. That the dilatational part is an acoustic
  wave is our reading, not measured.
- **Fixed Mach number.** On the two finer pairs the order is $-0.14$ to $0.01$: the error does
  not fall. On the coarsest pair it is $-1.09$ to $0.42$, negative late in the run, where the
  error grows from $64^2$ to $128^2$.

### What the evaluation sees on these runs

- **The reference frames are scalar multiples of one another**, and each run's frames differ
  from them by $10^{-4}$ of the amplitude. What these datasets measure is the error, whose
  pattern changes in time (above), and its fall across the four grids, not the frames.
- **The ladder is not run.** As for any candidate, only the clean entry and the damage anchor
  `mean_field` are kept beside the run's rows.
- **Fields.** Velocity and vorticity, the fields both sides hold. The run's density deviates
  from 1 at order $\mathrm{Ma}^2$, which is part of its error, but the exact solution of the
  incompressible equations has no density to compare it with. The run's pressure is a gauge,
  which the conversion does not keep.
- **Every metric runs on each run's own grid.** No analysis grid is set, because a remap would
  add an error of its own order to the measured one (spec 02, Sect. 3).

## An acoustic part

The vortex is purely solenoidal: its velocity has no divergence. The reader options
`amplitude`, `sound_speed`, `longitudinal_viscosity` and `acoustic` add an exact dilatational
(curl-free) part, so the two parts of the Helmholtz split of the velocity are set in closed
form with any energy fraction. On such a field a curl-based metric must read only the vortex,
and the degradation `scale_dilatational`, which multiplies the dilatational part by a known
factor, has an exact answer for every metric. This follows
`dataset_specs/10_acoustic_and_helmholtz_fields.md`, Sect. 3, whose derivations are its
author's.

### Equations

The acoustic part solves the linearised isothermal equations about a fluid at rest at density
1, with density perturbation $\rho'$, velocity $\mathbf{u}_d = \nabla\phi$, sound speed $c$ and
longitudinal viscosity $\nu_L$ (the coefficient that damps compression):

$$
\partial_t \rho' = -\nabla^2\phi, \qquad
\partial_t \phi = -c^2\rho' + \nu_L\nabla^2\phi. \tag{7}
$$

The linearised compressible equations split into a vorticity mode and a sound mode that do
not interact (Chu and Kovásznay 1958, abstract; an isothermal gas has no entropy mode), so the
vortex of eq. (3) and this field add to an exact solution of the linear equations. Each Fourier
mode of eq. (7) is a $2\times2$ linear system. With $k = |\mathbf{k}|$, $\gamma = \nu_L k^2/2$
and $\Omega = \sqrt{c^2k^2 - \gamma^2}$, its matrix exponential is

$$
\hat\rho'(t) = e^{-\gamma t}\Bigl[\hat\rho'_0\cos\Omega t + \bigl(\gamma\hat\rho'_0 + k^2\hat\phi_0\bigr)\frac{\sin\Omega t}{\Omega}\Bigr],
\quad
\hat\phi(t) = e^{-\gamma t}\Bigl[\hat\phi_0\cos\Omega t - \bigl(\gamma\hat\phi_0 + c^2\hat\rho'_0\bigr)\frac{\sin\Omega t}{\Omega}\Bigr], \tag{8}
$$

which is spec 10's Eq. (3) at $\rho_0 = 1$. The reader returns the velocity
$U\,\mathbf{u}_{TG} + \nabla\phi$, the pressure of eq. (5) times $U^2$ plus $c^2\rho'$, and the
vortex's own vorticity, which the acoustic part does not change. It stores no density. The
default $\nu_L = 2\nu$ is the value of NeurDE's D2Q9 lattice-Boltzmann scheme (spec 10, Sect.
3.1); a mode with $\nu_L k \ge 2c$ would be damped past oscillation, and the reader refuses a
grid that holds one.

Each entry of `acoustic` is a starting condition sampled at the cell centres:

- `{kind: plane, mode: [m, n], amplitude: eps}`, a travelling wave
  $\rho' = \varepsilon\cos(\mathbf{k}\cdot\mathbf{x} - ckt)$ without viscosity, $\mathbf{k} = (m, n)$;
  a standing wave is two of them with opposite modes;
- `{kind: potential, mode: [m, n], amplitude: A}`, $\phi = A\cos mx\cos ny$ at rest density. At
  $m = n = 1$ its velocity at $t = 0$ is $-A(\sin x\cos y,\ \cos x\sin y)$, the mirror image of
  the vortex's;
- `{kind: pulse, centre: [x, y], width: sigma, amplitude: eps}`, a Gaussian pulse of density at
  rest, the two-dimensional benchmark of the first computational-aeroacoustics workshop (spec
  10, Sect. 3.3), including every periodic image. Its width must lie between three cells and
  0.35, where its sampling and minimum image are exact to round-off.

### Known answers

With the mirror image at amplitude $A$ beside the vortex at $U$, $E_s = U^2e^{-4\nu t}/4$ and
$E_d = A^2 f^2/4$, $f = e^{-\gamma t}(\cos\Omega t - (\gamma/\Omega)\sin\Omega t)$ at $k^2 = 2$.
`tests/test_analytic_datasets.py` asserts each through the pipeline on two non-square grids:

| Quantity | Exact value |
|---|---|
| `enstrophy`, `palinstrophy` | the vortex's alone, $U^2e^{-4\nu t}/2$ and $U^2e^{-4\nu t}$; 0 with $U = 0$ |
| `kinetic_energy` | $E_s + E_d$: the parts are orthogonal mode by mode |
| `fmeval.derived.helmholtz_split` | each part, to $10^{-14}$ |
| `scale_dilatational` at severity $s$ | velocity $\mathbf{u}_s + \lambda\mathbf{u}_d$, $\lambda = 1 \mp s$: `kinetic_energy` $E_s + \lambda^2E_d$, `mse` on velocity $(\lambda - 1)^2E_d$; vorticity and pressure unchanged, so their `mse` is exactly 0 |
| candidate `'+dataset.reader.candidate={sound_speed:2.5}'` | the twin at the wrong frequency: `mse` on velocity $A^2(f_c - f_{c'})^2/4$, vorticity unchanged, and the error has no solenoidal part |

The test also checks eq. (7) itself with time derivatives taken by finite differences of the
reader, and the constant acoustic energy at $\nu_L = 0$. With `longitudinal_viscosity` left at
its default, a candidate with another `nu` changes both parts.

### `helmholtz_mixture_2d`

The vortex at $U = 1$ plus its mirror image at $A = 1$, $c = 2$, $\nu = 0.01$: the two halves
of the kinetic energy are equal at $t = 0$, where the $x$-velocity is exactly zero, and the
dilatational fraction falls to nearly zero at a quarter of an acoustic period and returns as
the mode reverses. The window is half an acoustic period ($\pi/\Omega = 1.11$), in which the
mirror image's factor runs from 1 to $-1$. Run the dilatational ladder with
`degradation.ladder.scale_dilatational_down.enabled=true
degradation.ladder.scale_dilatational_up.enabled=true`. Measured on 2026-11-27: every
dilatational level is a distinct experiment; vorticity and pressure read `mse` exactly 0 at every
level; the sharp filters collapse as on `taylor_green_2d`, every mode sitting at $|k| = \sqrt2$
or 2. Other fields with an acoustic part are overrides, for example a pulse alone:
`dataset=taylor_green_2d +dataset.reader.amplitude=0 +dataset.reader.sound_speed=1
'+dataset.reader.acoustic=[{kind:pulse,centre:[3.14,3.14],width:0.1,amplitude:0.01}]'
+dataset.reader.nu=0.0001`.

## Equations

### Governing equations

The incompressible Navier–Stokes equations at unit density, with velocity $\mathbf{u} = (u, v)$,
pressure $p$ and kinematic viscosity $\nu$:

$$
\partial_t \mathbf{u} + (\mathbf{u}\cdot\nabla)\,\mathbf{u} = -\nabla p + \nu\,\nabla^2\mathbf{u},
\qquad \nabla\cdot\mathbf{u} = 0. \tag{1}
$$

### Taylor's solution

Taylor (1923) writes the flow through a stream function $\psi$, with $u = -\partial_y\psi$ and
$v = \partial_x\psi$ (p. 672). For a square array of cells of side $d$ he gives (p. 674)

$$
\psi = A\cos\frac{\pi x}{d}\,\cos\frac{\pi y}{d}\;\exp\!\left(-\frac{2\pi^2\nu t}{d^2}\right). \tag{2}
$$

With $d = \pi$ and $A = 1$, this is the velocity used here on the periodic box $[0, 2\pi)^2$,
translated by $(\pi/2, -\pi/2)$:

$$
u = \sin x\,\cos y\;e^{-2\nu t}, \qquad v = -\cos x\,\sin y\;e^{-2\nu t}. \tag{3}
$$

The translation is our derivation, checked numerically: Taylor's $u(x - \pi/2,\ y + \pi/2)$
equals eq. (3) to round-off. The same velocity, with a wavenumber $k$ and amplitude $U_0$, is
dos Santos and Siebert's (2026) Eq. (21).

### Pressure (derived)

Taylor gives no pressure, so it is derived here from eq. (1).

1. **The time derivative and the viscous term cancel.** Each component of eq. (3) satisfies
   $\nabla^2 u = -2u$, so $\nu\nabla^2\mathbf{u} = -2\nu\mathbf{u} = \partial_t\mathbf{u}$.
   Eq. (1) then reduces to $(\mathbf{u}\cdot\nabla)\mathbf{u} = -\nabla p$.
2. **The advection term.** With $F = e^{-2\nu t}$,

    $$
    (\mathbf{u}\cdot\nabla)\,u = F^2\left(\sin x\cos x\cos^2 y + \sin x\cos x\sin^2 y\right)
    = \tfrac{1}{2}F^2\sin 2x, \tag{4}
    $$

    and likewise $(\mathbf{u}\cdot\nabla)\,v = \tfrac{1}{2}F^2\sin 2y$.
3. **Integrate.** From $-\partial_x p = \tfrac{1}{2}F^2\sin 2x$ and the $y$ equivalent,

    $$
    p = p_0 + \tfrac{1}{4}\left(\cos 2x + \cos 2y\right)e^{-4\nu t}. \tag{5}
    $$

The sign is positive for the velocity of eq. (3). A negative sign belongs to the other common
convention, $u = \cos x\sin y$, $v = -\sin x\cos y$. The tests check eq. (5) directly: the
full residual of eq. (1), with $\partial_t\mathbf{u}$ taken by a finite difference in time,
is below $10^{-10}$, while the opposite sign leaves a residual of 0.88. The dataset uses
$p_0 = 0$. dos Santos and Siebert (2026, Sect. 3.2) give the same pressure, with the same
positive sign, for the same velocity.

### Vorticity and energy

$$
\omega = \partial_x v - \partial_y u = 2\sin x\,\sin y\;e^{-2\nu t}, \qquad
\tfrac{1}{2}\langle |\mathbf{u}|^2 \rangle = \tfrac{1}{4}\,e^{-4\nu t}. \tag{6}
$$

Here $\langle\cdot\rangle$ is the average over the box. The dataset stores the closed-form
vorticity. The evaluation recomputes vorticity from the velocity with its own spectral
operator, as it does for every dataset, and a test checks that the two agree to $10^{-12}$.

## How it is sampled

- **Grid and boundaries.** Values are taken at cell centres of a $256^2$ grid
  (`taylor_green_2d`; `helmholtz_mixture_2d` uses $64^2$), periodic on both axes, so every
  metric and degradation runs on it.
- **Cost.** Eq. (3) and eq. (5) are a fixed spatial pattern times a decay factor. The reader
  therefore computes the pattern once and only rescales it per frame.

## What the evaluation sees

These are facts about a single Fourier mode, not defects. They were measured with
`python evaluate.py 'metrics=[mse,mae,nrmse,h1_seminorm,spectrum_l2]' dataset=taylor_green_2d`
and the default ladder on 2026-10-20.

- **Every frame is a scalar multiple of the first.** The frames add no independent evidence,
  and a statistic computed per frame takes the same value in each.
- **One energy shell.**
  - All the energy of velocity and vorticity sits at $|k| = \sqrt{2}$, and all of pressure's
    at $|k| = 2$.
  - Every calibrated cutoff therefore falls between two shells. A sharp high-pass leaves the
    field unchanged at every level, and every sharp low-pass level after the first repeats
    the first. Both are flagged and excluded.
  - The characteristic length is 181 cells for velocity and vorticity and 128 for pressure.
- **Band-limited coarsening** leaves every field unchanged at every level, because a single
  low mode survives it exactly.
- **The impostor.** The Gaussian impostor keeps each mode's amplitude and randomises its
  phase. On a single mode that is a translation, so the check for phase blindness does not
  test what it is meant to test here.
- **The large-translation probe.** It translates the field by a large random offset. A single
  mode stays partly correlated with itself after such a translation, so the probe varies
  strongly between draws, which is one reason it is not the damage anchor
  (`judgements/001`). In the measured run, the
  median mean squared error of the six draws spans a factor of 1.8 for velocity, 1.7 for
  vorticity and 5 for pressure.

## References

- Taylor, G. I. (1923). On the decay of vortices in a viscous fluid. *Philosophical Magazine*
  (6) 46(274), 671–674. <https://doi.org/10.1080/14786442308634295>. Not opened for this page
  (the publisher's page refused an automated reader on 2026-11-30); the page numbers of eq. (2)
  are as an earlier author of this page recorded them. dos Santos and Siebert (2026, their
  reference 28) cite it for the same solution.
- Chu, B.-T. and Kovásznay, L. S. G. (1958). Non-linear interactions in a viscous
  heat-conducting compressible gas. *Journal of Fluid Mechanics* 3(5), 494–514.
  <https://doi.org/10.1017/S0022112058000148> (abstract read; read again on 2026-11-30 on the
  Cambridge Core page)
- Roy, C. J. (2005). Review of code and solution verification procedures for computational
  simulation. *Journal of Computational Physics* 205(1), 131–156, Eq. 8 for the observed order.
  <https://doi.org/10.1016/j.jcp.2004.10.036>. Read on 2026-11-30 from a copy of the journal
  version: Sect. 2.3 (p. 134), Sect. 2.3.2 (pp. 135–136, Eqs. 5 and 6), Sect. 2.4 (p. 136) and
  Eq. 8.
- Taylor, G. I. and Green, A. E. (1937). Mechanism of the production of small eddies from
  large ones. *Proceedings of the Royal Society A* 158, 499–521.
  <https://doi.org/10.1098/rspa.1937.0036>. Not opened for this page (the publisher's page
  refused an automated reader on 2026-11-30).
- DeBonis, J. R. (2013). Solutions of the Taylor–Green vortex problem using high-resolution
  explicit finite difference methods. NASA/TM-2013-217850, eqs. (7)–(10) for the
  three-dimensional initial condition. <https://ntrs.nasa.gov/citations/20130011044>. Read on
  2026-11-30 from the NTRS PDF: Sect. I (a canonical problem whose vortices "eventually [break]
  down into turbulence", a case of the First International Workshop on High-Order Methods in
  CFD) and Sect. III.A (eqs. 7 to 10; Table 1, Mach number 0.1, Reynolds number 1600).
- dos Santos, L. O. E. and Siebert, D. N. (2026). Extended-regularized lattice Boltzmann
  method. arXiv:2610.31072, <https://arxiv.org/abs/2610.31072>, a preprint. Read on 2026-11-30
  in the arXiv HTML version: Sect. 3.2 (Eq. 21, the pressure, Re = 50 under diffusive scaling,
  the consistent initialisation and the effect of an equilibrium one) and Sect. 4.2 (second-order
  convergence of BGK and two regularised collisions).
- Dellar, P. J. (2001). Bulk and shear viscosities in lattice Boltzmann equations. *Phys. Rev. E*
  64, 031203. <https://doi.org/10.1103/PhysRevE.64.031203>. Read on 2026-11-30 in the author's
  copy ([people.maths.ox.ac.uk/dellar/bulk.html](https://people.maths.ox.ac.uk/dellar/bulk.html)),
  as saved on scratch earlier that day: abstract and Sect. I.
- Yu, Y., Qin, Z., Chen, S., Shu, S. and Yuan, H. (2023). Two-relaxation-time regularized
  lattice Boltzmann model for Navier–Stokes equations. arXiv:2312.10318. Cited as spec 02 read
  it; not opened for this page.
