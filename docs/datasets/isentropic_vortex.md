# Isentropic vortex

!!! note "Simulated, scored against the computed answer: a grid sequence"
    `kinet_isentropic_vortex_mu1em5` and `kinet_isentropic_vortex_mu1em7` are runs of NeurDE's
    finite-volume solver on several grids, each scored against the exact solution on its own
    cells, so every number is that run's error. Both are registered as evidence of a solver's
    observed order of accuracy, and of nothing about turbulence.

## The problem

A vortex is carried by a uniform flow across a doubly periodic box. In the frame moving with
the flow it is a steady solution of the compressible Euler equations: the pressure gradient
holds the swirl on its circles, and the entropy $p/\rho^\gamma$ is the same everywhere, which is
why the vortex is called isentropic. So the exact solution at any time is the initial field
moved by the flow's velocity times the time. It is the standard test of a compressible solver's
order of accuracy on a smooth flow (Spiegel, Huynh & DeBonis 2015), first used by Shu to compare
high-order schemes with a second-order one (as Spiegel et al. record, Sect. IV.A). The vortex
is smooth, so a second-order scheme's error should fall as the square of the cell size.

A scheme's *order of accuracy* $p$ is the exponent in the error's fall with the cell size $h$:
on a fine enough grid the error is proportional to $h^p$, so halving the cell divides it by
$2^p$, by four for a second-order scheme. The *observed* order is the one read from runs on a
sequence of grids, $p = \ln(L_k/L_{k+1})/\ln 2$ for the error norm $L_k$ on a grid and
$L_{k+1}$ on the grid with half its cell size (Roy 2005, Sect. 2.3.2, Eqs. 5 to 8). Here the
vortex is a dip in density and pressure to about half the far-field value at its centre (Eq. 3 below gives
$\rho = 0.494$ and $p = 0.372$ there; our arithmetic) inside a swirl of peak speed
$\beta/2\pi = 0.80$, carried along the box's diagonal by the flow $(1, 1)$, so it crosses the box
of side 10 and returns to its start at $t = 10$.

## What it tests

It is the repository's compressible grid sequence against an exact answer: a smooth flow with
an exact solution at every time, run by a solver on a sequence of grids, so that the solver's
observed order of accuracy can be read and every metric's response to a discretisation error
that falls as the square of the cell measured (`dataset_specs/02_grid_refinement_known_solution.md`,
Sect. 4.2, ideal (ii); build-order step 18; the log, "What they are for"). It is the
compressible companion of the [Taylor–Green sequences](taylor_green_vortex.md): density and
pressure vary, and the error is carried by a moving vortex rather than a decaying standing
pattern (the log). Each run is scored as a candidate against the exact solution on its own
cells, so a row is one grid's error and the rows of one configuration give an order per metric,
field and pair of grids.

| Configuration | What metrics are tested on with it |
|---|---|
| `kinet_isentropic_vortex_mu1em5` | How each metric's value on a solver's error changes when the cell is halved, on three grids ($64^2$, $128^2$, $256^2$) after one full period ($t = 10$), the time the standard study reports; two orders per metric and field. The finer pair also shows the run's physical viscosity beginning to add to the discretisation error (order 1.90 against 2.00 for density `rmse`) |
| `kinet_isentropic_vortex_mu1em7` | The same on two finer grids ($256^2$, $512^2$) after a quarter period ($t = 2.5$), with the viscosity lowered a hundredfold so that the error is the scheme's alone; one order per metric and field, 1.94 to 2.00 for `rmse` and `max_error` |

What it serves, from spec 02 (its header and Sect. 3) and the log:

- the pointwise norms, for which the field's own test is exactly this one: Roy's two norms,
  `max_error` (the largest error over the cells) and `rmse` (the root-mean-square error), whose
  observed order should settle at the scheme's formal order, 2, as the cells shrink, and their
  rescalings `mse`, `mae`, `nrmse`, `vrmse` and the channel means, which do not change the order
  (spec 02, Sect. 3; Roy 2005, Sect. 2.3.2 and Figs. 3 and 4);
- the gradient norms `h1_seminorm` and `h1_relative`, which spec 02 also names; on density they
  see one smooth bump (spec 02, Sect. 4.2, "Limits");
- every other metric that runs on a doubly periodic field of density, velocity and pressure, each
  of whose observed orders is recorded with no expected value stated (the list of every metric
  run on it is generated at the end of this page).

The flow holds no shock and no front. In the repository's split of a field into a smooth part
and a sharp part ([its idea page](../ideas/norms/mollification_split.md)) this dataset is wholly
on the smooth side, where ordinary norms are the right measure, and it says nothing about the
shock metrics (our reading).

## Why this is the right test

- **The exact answer is known at every time.** The problem "is commonly used for testing the
  order of accuracy of a numerical method because it is easy to implement and the exact solution
  is known at all times" (Spiegel et al. 2015, Sect. IV.A), and that solution "is just the
  translation of the initial conditions based on propagation speed and simulation time"
  (Sect. IV.B.1). So every row's error is measured against the true answer, not against a finer
  run that has errors of its own.
- **The flow is smooth and merely carried, so the error is the solver's.** Nothing in the exact
  solution forms, steepens or decays; a run's departure from it is its discretisation error, plus
  the physical decay its small viscosity adds (the limits below). Roy (2005, Sect. 2.3.2, p. 135)
  lists what spoils an observed order: "mistakes in the computer code, solutions which are not
  sufficiently smooth, defective numerical algorithms, and numerical solutions which are not in
  the asymptotic grid convergence range", the *asymptotic range* being the cell sizes at which
  the lowest-order error term dominates. A smooth vortex removes the second cause, so a
  refinement sequence has a known answer: the order of the scheme. NeurDE's transport step, `dugks`
  in its configuration, is a discrete unified gas-kinetic scheme (DUGKS), which its authors built
  to be "of second-order accuracy in smooth region" in both space and time (Guo, Wang & Xu 2015,
  abstract and Sect. IV).
  That NeurDE's version, with its MP5 reconstruction, keeps that order is not established here
  beyond the measured orders themselves, which are near 2 (our reading).
- **Each run is compared on its own cells.** The exact solution is evaluated at each run's cell
  centres and time, so no remap onto a common grid adds an error of its own order (spec 02,
  Sect. 3, rule 1), and the reader refuses a run whose initial condition is not the vortex it
  computes ("How a run is compared" below).
- **The grids are resolved and not over-resolved.** Spiegel et al. warn that under- and
  over-resolved runs both make a computed order wrong (Sect. IV.D, recommendation 2). The coarsest
  grid has 6.4 cells per core radius, the finest 51.2 (our arithmetic), the coarsest pair
  gives order 2.000 in density `rmse`, and the finest grid's density `rmse`, $4.89 \times 10^{-6}$,
  is ten orders of magnitude above double-precision round-off, which leaves the initial condition
  exact to $4.4 \times 10^{-16}$.

**Its limits.**

- **The solver is viscous; the exact solution is not.** At the case's $\mu = 10^{-5}$ the run's
  physical decay spoils the finest pair (order 0.9 to 1.6 between $256^2$ and $512^2$), which is
  why that run is left out and the second configuration lowers the viscosity ("How it was
  generated" below). The fall from 2.00 to 1.90 between the two coarser pairs at $\mu = 10^{-5}$
  may be the same effect beginning ("What the evaluation sees" below).
- **One time per run.** Spiegel et al. recommend reading the order "at several points in time to
  make sure that the computed order of accuracy is itself accurate" (Sect. IV.D, recommendation
  3). Each configuration reads it at one time, the end time, because the solver's adaptive step
  gives the grids no other shared time (issue 149); the job's own pairing of nearest frames at
  $t \approx 2.5$ and 5 found orders close to those at the end time (the log).
- **The periodic seam.** On a periodic box the vortex's velocity does not vanish at the edges.
  Spiegel et al. show that on Shu's box, of half-side 5 as here, the jump this leaves across the
  periodic boundary sets a floor under the velocity error of their high-order runs (Sect. IV.B.1,
  Fig. 2 and Eq. 26, and Sect. IV.D, recommendation 1). By Eq. (3) the jump in the tangential
  velocity at the middle of an edge is $4.9 \times 10^{-5}$ (our arithmetic). On the runs at
  $\mu = 10^{-7}$ the largest velocity error within three cells of the seam is
  $2.0 \times 10^{-5}$ on $256^2$ and $1.9 \times 10^{-5}$ on $512^2$, so it no longer falls,
  while the largest velocity error anywhere, at the vortex, is $3.3 \times 10^{-4}$ and
  $8.2 \times 10^{-5}$ (measured for this page from the stored frames; the log, 2026-11-30 entry).
  The seam does not set the orders read here, but on a grid one step finer than $512^2$ the
  vortex's largest error, falling at order 2, would come down to the seam's (our extrapolation).
- **Smooth, inviscid physics only.** It tests the convective discretisation and not the viscous
  one, and density and pressure each carry one smooth dip (spec 02, Sect. 4.2, "Limits"). There
  is no degradation ladder: each run is a candidate, so the trend in degradation and the impostor
  check of the other datasets do not apply.

## How it was generated

NeurDE's case `isentropic_vortex/default`, run by its finite-volume PonD solver (16 discrete
velocities, NeurDE's DUGKS transport with MP5 reconstruction, Courant number 0.2, an adaptive time step, Prandtl number 0.71), on $[0, 10]^2$, periodic in both
directions, cell $i$ centred at $(i + \tfrac12) L/N$, on NeurDE's branch `perf/cleanup` at commit
`d1cd353b8`. NeurDE ([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was
previously named kinet; the configuration names, the reader `kinet_raw` and the data paths keep
the old name. The runs are NeurDE's; the exact solution they are scored against is computed in
this repository, by the reader `isentropic_vortex_kinet` in `fmeval/data/analytic.py` ("How a run
is compared" below). A kinetic solver of this kind evolves the distribution of gas particles over a small set of discrete velocities, sixteen here, whose
moments are the density, momentum and energy; the Courant number is the fraction of a cell the
fastest signal crosses in one step, and the adaptive step holds it at 0.2 as the flow changes
(our reading of `cfl: 0.2` with `temporal.type: adaptive` in the configuration).
The solver writes the case's own physical
time and velocity; its files label them as steps and cells per step, which is wrong for this
solver (`docs/datasets/logs/kinet_runs/shocks_2d/checks/facts_fields_clock_boundaries.txt`). The
runs, their commands, and the job's checks are archived under
`docs/datasets/logs/kinet_runs/shocks_2d/`
([on GitHub](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/shocks_2d)).

The solver's viscosity cannot be set to zero, while the exact solution is inviscid. At the case's
$\mu = 10^{-5}$ the order measured by the job between $256^2$ and $512^2$ at $t \approx 2.5$ falls to
0.9 to 1.6, against about 2 on the coarser pairs: on the finer grid the run's physical decay is
no longer small beside its discretisation error. Rerun at $\mu = 10^{-7}$, the same pair gives
1.94 to 2.00. So the dataset holds the two sequences whose errors are discretisation errors:
$64^2$ to $256^2$ at $\mu = 10^{-5}$, and $256^2$ and $512^2$ at $\mu = 10^{-7}$. The $512^2$ run at
$\mu = 10^{-5}$ is left out: it shares no saved time with the $256^2$ run (its end time is 2.5,
theirs 10), and against $256^2$ it measures the viscous mismatch, not the scheme.

The key variables, where each is set. Every run's saved configuration differs from the
$64^2$ run's,
[`vortex_N64_t10/config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/vortex_N64_t10/config.yaml),
only in the grid, the end time and the viscosity, and each run's exact command and job are in
the `RUN.txt` beside its configuration (for example
[`vortex_N64_t10/RUN.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/vortex_N64_t10/RUN.txt)):

| Variable | Value | Where it is set |
|---|---|---|
| Solver | NeurDE's PonD finite-volume solver, lattice D2Q16 (`use_static_weights: true`), DUGKS transport, reconstruction `scheme: mp5` with `muscl: true` and `limiter: van_leer`, Courant number 0.2 | `case.solver` and `case.lattice` of the case |
| Time step | adaptive, ending exactly on the end time | `case.discretization.temporal.type: adaptive` of the case |
| Domain and boundaries | $[0, 10]^2$, periodic in x and y | `case.discretization.spatial.length` and `case.boundary_conditions.Periodic` of the case |
| Grids | $64^2$, $128^2$, $256^2$ at $\mu = 10^{-5}$; $256^2$, $512^2$ at $\mu = 10^{-7}$ | `case.discretization.spatial.grid` on the command |
| Vortex | strength $\beta = 5$, core radius $R = 1$, centre at half the box, $(5, 5)$, carried by $\boldsymbol U = (1, 1)$, far-field $\rho = p = 1$ | `case.initial_conditions` of the case (`strength`, `radius`, `center`, `boost`, `density`, `pressure`) |
| Gas | $\gamma = 1.4$, Prandtl number 0.71 | `case.physics.parameters` of the case |
| Viscosity | dynamic viscosity $10^{-5}$ (the case's own) or $10^{-7}$ | `case.physics.parameters.dynamic_viscosity`; on the command for $10^{-7}$ |
| End time | $t = 10$ (one period) at $\mu = 10^{-5}$; $t = 2.5$ (a quarter period) at $\mu = 10^{-7}$ | `case.discretization.temporal.length` on the command |
| Saved frames of the run | every 32nd, 64th or 128th step on $64^2$, $128^2$, $256^2$ (42 frames to $t = 10$); every 128th or 256th on $256^2$, $512^2$ (12 frames to $t = 2.5$); the runs took 1290, 2583, 5166 and 1292, 2583 steps | `io.save_every_n` on the command; the counts in each `RUN.txt` |
| Precision | float64 | `precision.dtype` of the case |
| Stored frames | the initial condition and the last frame | `python -m fmeval.data.convert_kinet SRC DST --every N`, `--every 41` and `--every 11` |
| Evaluated frames | the last frame of each run | `time: {start: 1}` in `configs/dataset/_kinet_isentropic_vortex.yaml` |
| Fields | density, velocity, absolute pressure | `fields` in the same fragment |
| Software and jobs | NeurDE `perf/cleanup` at `d1cd353b83e9`, with no uncommitted changes, one A100; jobs 62108080 ($\mu = 10^{-5}$) and 62115657 ($\mu = 10^{-7}$), 233 to 760 s wall per run | each `RUN.txt` |

### Configurations

| Configuration | What it is | Readable here |
|---|---|---|
| `kinet_isentropic_vortex_mu1em5` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_isentropic_vortex_mu1em5.yaml), with the shared [fragment](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/_kinet_isentropic_vortex.yaml); solver configurations of [$64^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/vortex_N64_t10/config.yaml), [$128^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/vortex_N128_t10/config.yaml), [$256^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/vortex_N256_t10/config.yaml)) | NeurDE's case with its own viscosity $\mu = 10^{-5}$, on $64^2$, $128^2$ and $256^2$ cells, at $t = 10$, one period of the box; chosen with `dataset.trajectory=N64`, `N128`, `N256` | Yes, converted (5.6 MB) |
| `kinet_isentropic_vortex_mu1em7` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_isentropic_vortex_mu1em7.yaml), with the same fragment; solver configurations of [$256^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/vortex_N256_t2p5_mu1em7/config.yaml), [$512^2$](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/vortex_N512_t2p5_mu1em7/config.yaml)) | The same case at $\mu = 10^{-7}$ on $256^2$ and $512^2$ cells at $t = 2.5$, a quarter period; `N256`, `N512` | Yes, converted (21.0 MB) |

### What is on disk

The files are under `/global/cfs/cdirs/m4790/Data/kinet/isentropic_vortex/compressible_fluids/`,
in `Pr-71en2_vuy-1.4_visc-1en5/` and `Pr-71en2_vuy-1.4_visc-1en7/`. Each holds the run's initial
condition and its last frame, density, velocity and the absolute pressure the solver writes. A
fifth run, $512^2$ at $\mu = 10^{-5}$ to $t = 2.5$, is not converted (above), and its
configuration is archived too, in
[`vortex_N512_t2p5/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/shocks_2d/vortex_N512_t2p5).

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_isentropic_vortex_mu1em5_dynamics.webm"></video>

*The density of the solver run itself, not the exact solution, behind
`kinet_isentropic_vortex_mu1em5`: the $256^2$ run at $\mu = 10^{-5}$ (identity key `3ef597e9`),
every one of its 42 saved frames (a stride of 1), frames 0 to 41, $t = 0$ to 10, about 0.248
apart except the last, which the adaptive step lands on $t = 10$ only 0.088 after the one
before; shown at four per second on one colour range shared by every frame (0.494 to 1.00003), on the
run's own $256^2$ cells, the grid on which the configuration scores that run (it sets no coarser
analysis grid).
It was drawn from every saved frame of that run, converted to a scratch file, under the
overrides `dataset.path=<that file>`, `dataset.time.start=0`, `dataset.format=kinet_raw` and
`+dataset.reader.include_redundant=true` (the last two read the run rather than the exact
solution the configuration's reader computes), by
`python -m fmeval.cards dynamics kinet_isentropic_vortex_mu1em5 --video density --override dataset.path=/pscratch/sd/k/khegazy/tmp_dataset_pages/vortex_work/N256_mu1em5_every1.h5 --override dataset.time.start=0 --override dataset.format=kinet_raw --override +dataset.reader.include_redundant=true`,
with the frames, the overrides and the colour range in
`docs/datasets/_generated/kinet_isentropic_vortex_mu1em5_dynamics.json`. The title above each
frame names the configuration; the field is the run's.* If the video does not play (Safari
before version 16, or Safari on iOS before 17.4),
[download it](_generated/kinet_isentropic_vortex_mu1em5_dynamics.webm).

The evaluation itself uses one frame per run, the last, because the adaptive step gives the grids
no other shared time (issue 149), and its converted files hold only the initial condition and
that frame; the video draws the intermediate frames the run saved, which the evaluation does not
read, so that the motion can be seen. What it shows is the density dip of Eq. (3), about half
the far-field density at its centre, moving along the diagonal at speed $\sqrt2$, its centre
reaching the box's corner, where the periodic images meet, at $t = 5$, and back at its start at
$t = 10$. Density is shown because it is a single dip on a uniform background, where each
velocity component also carries the uniform flow (our choice). The run's error, at most
$2.3 \times 10^{-4}$ in density at $t = 4.96$ (measured for this page), is far below what the
colour range can show, so the video looks the same as the exact solution would. The $256^2$ run
was chosen as the best resolved of the three runs that saved 42 frames over a full period; the
$\mu = 10^{-7}$ runs saved 12 frames over a quarter period. The video cannot be redrawn once
scratch is purged (the log, 2026-11-30 follow-up).

The two stills below show what each configuration scores: the exact solution beside the run, at
the one tested frame, on the run's own cells, on one colour range, with the run's difference from
the exact solution below it on its own signed range, where the error the video cannot show
becomes visible. Each title calls the exact solution the "reference" and the run the
"prediction", the tool's names for the two sides. The drawing tool draws one run per
configuration, so each is drawn on its configuration's default grid, the coarsest of its
sequence; the finer grids are drawn the same way with `--override dataset.trajectory=N128` (or
`N256`, `N512`), where the largest difference falls to $4.1 \times 10^{-4}$ on $256^2$ at
$\mu = 10^{-5}$ and $3.4 \times 10^{-5}$ on $512^2$ at $\mu = 10^{-7}$ (measured for this page
with the same command).

![The exact solution beside the 64 x 64 run after one period](_generated/kinet_isentropic_vortex_mu1em5_scored.png)

*`kinet_isentropic_vortex_mu1em5` at frame 1, $t = 10$ (one period), its one tested frame, on the
$64^2$ cells of the `N64` run, the grid it is tested on: the exact density on those cells beside
the run's, both on $[0.497, 1.0008]$, the difference reaching $6.1 \times 10^{-3}$ against a dip
of about 0.5; drawn by
`python -m fmeval.cards dynamics kinet_isentropic_vortex_mu1em5 --scored density`, with the
numbers in `docs/datasets/_generated/kinet_isentropic_vortex_mu1em5_scored.json`.* The
difference is a pair of lobes of opposite sign across the vortex's centre, the shape a small
displacement or deformation of the dip leaves (our reading of the figure).

![The exact solution beside the 256 x 256 run after a quarter period](_generated/kinet_isentropic_vortex_mu1em7_scored.png)

*`kinet_isentropic_vortex_mu1em7` at frame 1, $t = 2.5$ (a quarter period), its one tested
frame, on the $256^2$ cells of the `N256` run, the grid it is tested on: the exact density on
those cells beside the run's, both on $[0.494, 1.00002]$, the difference reaching
$1.3 \times 10^{-4}$, about 45 times smaller than at $64^2$ and $\mu = 10^{-5}$; drawn by
`python -m fmeval.cards dynamics kinet_isentropic_vortex_mu1em7 --scored density`, with the
numbers in `docs/datasets/_generated/kinet_isentropic_vortex_mu1em7_scored.json`.*

## Equations

### Governing equations

The two-dimensional Euler equations of an ideal gas with $\gamma = 1.4$, in conservation form,
are equation (1) of `docs/datasets/sod_shock_tube.md` with the $y$-momentum added. The runs add
a viscosity, which the exact solution below does not have.

### The vortex

Spiegel, Huynh & DeBonis (2015, Sect. IV.A.1) superimpose on a uniform flow a perturbation of
velocity and temperature built from the Gaussian

$$
\Omega = \beta_S\, e^{f}, \qquad f = -\frac{1}{2\sigma^2}\left[\left(\frac{\bar x}{R}\right)^2
  + \left(\frac{\bar y}{R}\right)^2\right] \tag{1}
$$

(their Eqs. 20 and 21, with $\bar x = x - x_c$, $\bar y = y - y_c$ the distance from the vortex
centre, their Eq. 24), as

$$
\delta v_x = -\frac{\bar y}{R}\,\Omega, \qquad \delta v_y = \frac{\bar x}{R}\,\Omega, \qquad
\delta T = -\frac{(\gamma - 1)\,\Omega^2}{2} \tag{2}
$$

(their Eq. 22), and set $\rho = (1 + \delta T)^{1/(\gamma-1)}$ and
$p = (1 + \delta T)^{\gamma/(\gamma-1)}/\gamma$ (their Eq. 23), in units of the free-stream density,
the free-stream sound speed $a_\infty = \sqrt{\gamma p_\infty/\rho_\infty}$ and temperature. Here
$R$ is a length scale, $\sigma$ the Gaussian's width and $\beta_S$ the strength, in units of
$a_\infty$.

NeurDE writes the same vortex with the strength $\beta$ in units of the isothermal sound speed
$\sqrt{p_\infty/\rho_\infty}$, the convention of `kinet/reference/vortex.py`, which attributes it
to Shu's ICASE Report 98-32 (Sect. 4.5; that report was not opened here). With $r$ the distance
from the centre in units of $R$, $\rho_\infty = p_\infty = 1$, and $\boldsymbol U$ the carrying flow,

$$
\theta = 1 - \frac{(\gamma - 1)\,\beta^2}{8\gamma\pi^2}\, e^{1 - r^2}, \qquad
\rho = \theta^{1/(\gamma-1)}, \qquad p = \theta^{\gamma/(\gamma-1)}, \qquad
\boldsymbol u = \boldsymbol U + \frac{\beta}{2\pi}\, e^{(1 - r^2)/2}\,
  \frac{(-\bar y, \bar x)}{R}. \tag{3}
$$

This is Eqs. (1) and (2) with $\sigma = 1$ and $\beta_S = \beta\, e^{1/2}/(2\pi\sqrt\gamma)$, and
$\theta = 1 + \delta T$ (my conversion: equating the two swirl speeds gives $\beta_S$, and then
$\delta T$ equals $\theta - 1$ term by term). It is the convention the reader uses.

**Shu's parameters.** Spiegel et al.'s Table 1 gives, for Shu's version, $\rho_\infty = p_\infty
= T_\infty = 1$, $R = \sigma = 1$, the flow at $45°$ with Mach number $M_\infty = \sqrt{2/\gamma}$,
$\beta_S = M_\infty\, 5\sqrt2\, e^{1/2}/(4\pi)$, and a box of half-side $L = 5$. In Eq. (3) these
are $\beta = 5$, $\boldsymbol U = (1, 1)$ and a box of side 10, which is NeurDE's case
`isentropic_vortex/default` with the vortex at the centre, $(5, 5)$.

### The exact solution

"The exact solution to the problem is just the translation of the initial conditions based on
propagation speed and simulation time" (Spiegel et al. 2015, Sect. IV.B.1): at time $t$ the
centre is at $(x_c, y_c) + \boldsymbol U t$, and on the periodic box $\bar x$ and $\bar y$ are taken
to the nearest image. At $t = 10$ the vortex is back at its start. Five core radii from the
centre, the box's edge, the Gaussian factor $e^{(1 - r^2)/2}$ of the swirl in Eq. (3) is
$e^{-12} \approx 6 \times 10^{-6}$ of its value at one core radius and the factor $e^{1 - r^2}$
of $\theta - 1$ is $e^{-24}$ of its own
(`dataset_specs/02_grid_refinement_known_solution.md`, Sect. 4.2), so the
images' overlap is far below the errors measured here; the velocity jump it leaves across the
seam is the subject of the third limit under "Why this is the right test".

## How a run is compared

The reader `isentropic_vortex_kinet` (`fmeval/data/analytic.py`) opens a converted run, takes its
cells, its clock and its $\gamma$, and evaluates Eq. (3) there. It refuses a run whose stored initial
condition differs from Eq. (3) at $t = 0$ by more than $10^{-12}$ in any field (on these runs the
difference is at most $4.4 \times 10^{-16}$), so a run of other parameters is never scored against
the wrong vortex. The run is its candidate, and each row is labelled with `param_resolution` N,
so the runs of one configuration give the observed order
$p = \ln(L_k/L_{k+1})/\ln 2$ through `fmeval.analysis.observed_order` (Roy 2005, Eq. 8).

**One time per run.** The solver's time step adapts to the flow, so the grids save their frames at
nearby but different times (2.47998 on $64^2$ against 2.47833 on $128^2$), and `observed_order`
pairs grids only at equal times. The end time is the one time every grid of a sequence saves, so
each configuration evaluates the last frame of each run, as the standard study measures the error
after one period (Spiegel et al. 2015, Fig. 2). Issue 149 holds the limit.

```bash
python evaluate.py -m dataset=kinet_isentropic_vortex_mu1em5 dataset.trajectory=N64,N128,N256 \
    'metrics=[rmse,max_error]' paths.results=<results root>
```

## What the evaluation sees

Through the pipeline and `observed_order` (2026-11-27), `rmse` and `max_error` on each field:

| Sequence | Pair | `rmse` density | `rmse` pressure | `rmse` velocity | `max_error` density | `max_error` pressure | `max_error` velocity |
|---|---|---|---|---|---|---|---|
| $\mu = 10^{-5}$, $t = 10$ | 64 to 128 | 2.000 | 1.964 | 2.039 | 2.135 | 2.095 | 2.364 |
| $\mu = 10^{-5}$, $t = 10$ | 128 to 256 | 1.900 | 1.774 | 1.906 | 1.761 | 1.699 | 1.938 |
| $\mu = 10^{-7}$, $t = 2.5$ | 256 to 512 | 1.958 | 1.937 | 1.992 | 1.998 | 1.988 | 1.995 |

The density and pressure orders equal those of the job's own check of the runs to its three
decimals. The density `rmse` at the end time is $7.64 \times 10^{-4}$, $1.91 \times 10^{-4}$ and
$5.12 \times 10^{-5}$ on the three coarser grids, and $1.90 \times 10^{-5}$ and $4.89 \times 10^{-6}$
on the $\mu = 10^{-7}$ pair. The fall of the order from 2.00 to 1.90 between the two coarser pairs
at $\mu = 10^{-5}$ is consistent with the viscous error beginning to show on $256^2$ (my reading).

The domain is doubly periodic, so every metric of the panel that runs on density, velocity or
pressure runs here; the panel costs are in the dataset's log. No degradation ladder is run: each
run is a candidate.

## References

- Guo, Z., Wang, R. & Xu, K. (2015). Discrete unified gas kinetic scheme for all Knudsen number
  flows. II. Thermal compressible case. *Physical Review E* 91, 033313.
  <https://doi.org/10.1103/PhysRevE.91.033313>; preprint
  [arXiv:1406.5668](https://arxiv.org/abs/1406.5668), read on 2026-11-30 via ar5iv and the arXiv
  abstract page (abstract and Sect. IV, the scheme's second-order accuracy in space and time).
- Spiegel, S. C., Huynh, H. T. & DeBonis, J. R. (2015). A survey of the isentropic Euler vortex
  problem using high-order methods. AIAA Paper 2015-2444, 22nd AIAA Computational Fluid Dynamics
  Conference. <https://ntrs.nasa.gov/citations/20150018403> (read: Sect. IV.A.1, Eqs. 20 to 24,
  Table 1, Sect. IV.B.1). Read again on 2026-11-30 from the NTRS PDF: Sect. IV.A, Eqs. 20 to 24,
  Table 1, Sect. IV.B.1 with Eq. 26 and Fig. 2, and Sect. IV.D, recommendations 1 to 3.
- Shu, C.-W. (1998). Essentially non-oscillatory and weighted essentially non-oscillatory
  schemes for hyperbolic conservation laws. In *Advanced Numerical Approximation of Nonlinear
  Hyperbolic Equations*, ed. A. Quarteroni, Lecture Notes in Mathematics 1697, Springer,
  325–432: the source Spiegel et al. cite (their reference 20). NeurDE's `kinet/reference/vortex.py`
  cites the ICASE report version, Report 98-32, Sect. 4.5. Neither was opened here.
- Roy, C. J. (2005). Review of code and solution verification procedures for computational
  simulation. *Journal of Computational Physics* 205(1), 131–156.
  <https://doi.org/10.1016/j.jcp.2004.10.036>. Read on 2026-11-30 from a copy of the journal
  version: Sect. 2.3.2 (p. 135, Eqs. 5 and 6), Eq. 7 and Eq. 8 (p. 140), Figs. 3 and 4.
