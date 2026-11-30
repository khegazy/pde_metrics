# Viscous Burgers' equation (periodic, one-dimensional)

!!! note "`burgers` is computed, not simulated"
    This configuration is the exact solution of a textbook problem, computed on the fly
    whenever a frame is read. Its purpose is the grid-refinement experiment of numerical
    analysis: a numerical scheme run on a sequence of grids is scored against the exact
    solution, and its error must fall at the scheme's known order. It is registered as
    evidence, as an analytic check (`evidence_datasets` in `configs/cards/default.yaml`), and
    it says nothing about turbulence.

## The problem

Burgers' equation is the simplest equation with both nonlinear steepening and viscous
smoothing. Started from one sine wave on a periodic interval, the wave steepens into a smooth
front of width set by the viscosity, which then decays. With the viscosity used here the front
stays resolved on a 64-cell grid, so every grid of the sequence is in the range where a
second-order scheme shows second-order convergence.

The velocity starts as $u(x, 0) = -\sin x$, so fluid on both sides moves toward $x = 0$ (the
same point as $x = 2\pi$), where the front forms and, the initial condition being odd about
that point, stays. Without viscosity the wave would break there at $t = 1$, the time at which
the characteristics, the lines $x = x_0 + u(x_0, 0)\,t$ along which an inviscid velocity is
constant, first cross: $t = 1/\max(-\partial_x u(x, 0)) = 1$ (our arithmetic, by the method of
characteristics). With the viscosity the slope stays finite: it is steepest at $t \approx 1.62$,
$\partial_x u = -3.72$, while the peak velocity has fallen to 0.82, after which the whole wave
decays (measured on the exact solution on 4096 cells, our computation).

The page holds one configuration, `burgers`, the exact solution itself. The numerical scheme
whose error the grid sequence measures is not a configuration of its own but a candidate drawn
by a reader option ([How it was generated](#how-it-was-generated)).

## What it tests

| Configuration | What metrics are tested on with it |
|---|---|
| `burgers` | **The observed order of accuracy of the pointwise norms.** With `'+dataset.reader.candidate={scheme:central}'` and the grid sequence of 64, 128, 256 and 512 cells, `rmse` and `max_error` measure a second-order scheme's error against the exact solution, and the order read from them must be 2 ([Equations](#equations), Equation (4)). Spec 02 lists the 10 pointwise and gradient norms as the metrics this experiment serves (`dataset_specs/02_grid_refinement_known_solution.md`, header). It is also the test of the harness's own observed-order path, `fmeval.analysis.observed_order`, which spec 02 (Sect. 6) puts first as "the cheapest check that the observed-order machinery in the harness works at all" (build-order steps 5 and 32; issue 126). **The default degradation ladder on a smooth steepening front.** The 20 metrics that run on a one-dimensional velocity are scored through the ladder against a field known exactly, as an analytic check ([What the evaluation sees](#what-the-evaluation-sees); `configs/cards/default.yaml`). With `'+dataset.reader.candidate={nu:0.11}'` the candidate is the exact solution at a wrong viscosity, a known physical error rather than a numerical one |

## Why this is the right test

- **The answer is exact.** The Cole–Hopf transformation turns Burgers' equation into the heat
  equation (Gesztesy and Holden 1998, Lemma 3.1, Eqs. 3.1 and 3.2), whose solution from a
  periodic start is a Fourier series with each mode damped on its own, so the velocity is the
  ratio of two series, Equation (2) below. It was checked against the same transformation
  written as a heat-kernel integral (largest difference $5 \times 10^{-13}$), and the tests check
  that it satisfies Equation (1). A metric's disagreement with its known answer is a fault of the
  metric, the scheme or the harness, not of the reference.
- **Exact solutions of nonlinear equations are rare, and this one keeps both terms.** Roy (2005,
  Sect. 2.4, p. 136) notes that "there are only a limited number of exact solutions available
  for complex equations (i.e., those with complex geometries, physics, or nonlinearity)", and
  that those found "often involve significant simplifications", such as Couette flow, where the
  diffusion term vanishes. Here neither term vanishes: the nonlinear term steepens the wave and
  the viscous term limits the steepening. Roy (2005, Sect. 2.5, p. 137), writing of manufactured
  solutions, recommends Reynolds numbers "near unity so that convective and diffusive terms are
  of the same order of magnitude", and smooth solutions, which "allow the formal order of
  accuracy to be achieved on relatively coarse meshes"; $\nu = 0.1$ is chosen in the same spirit,
  so the front is resolved on every grid of the sequence (applying his advice to an exact
  solution is our reasoning).
- **A grid sequence against an exact answer is the strictest test of a scheme's error.** Roy
  (2005, Sect. 2.3, p. 134) calls the order of accuracy test "the most rigorous code
  verification test", since it checks whether the discretization error falls at the expected
  rate, and the most sensitive to coding mistakes. With the exact solution known, two grids give an observed order (Roy 2005,
  Eq. 6, p. 136); four grids give three, so whether the grids are in the asymptotic range, "the
  range of discretization sizes ... where the lowest-order terms in the truncation error
  dominate" (Roy 2005, Sect. 2.3.2, p. 135), is read rather than assumed.
- **The order to expect is known, and nothing else enters it.** Both centred differences of
  Equation (3) are second order, so the order is 2. The time integration's error ($7 \times
  10^{-12}$ on 512 cells) is far below the spatial one ($5 \times 10^{-5}$), as Roy (2005,
  p. 136) asks of round-off and iterative error, "at least 100 times smaller than the
  discretization error". Each grid is scored on its own cells, so no remap adds an error of its
  own (spec 02, Sect. 3, rule 1).
- **It is cheap.** Nothing is stored; the four runs of the grid sequence take 6.1 s together, and
  the default ladder 14 s (the log).

**Its limits.**

- **One dimension, one scalar field, no turbulence.** The north-star case of this repository is
  many small shocks embedded in compressible turbulence (`CLAUDE.md`, "Core problem framing").
  Burgers introduced the equation "as a simple model of turbulence" (Gesztesy and Holden 1998,
  Sect. 1, citing Burgers 1940), but a single deterministic sine decaying into one front is not
  turbulence, and the evidence label says so. There is only a velocity: every metric of density,
  pressure or vorticity, the shock metrics among them, produces no rows.
- **The front is a resolved viscous layer, not a shock.** That is the point of $\nu = 0.1$, and the
  reader cannot go far below it: it refuses $\nu < 0.05$, where the series loses its precision to
  cancellation. So this dataset does not test a front thinner than a cell, where the double
  penalty of a pointwise norm is sharpest (our reading).
- **The frames are four known answers, not samples.** The problem is deterministic, so a
  per-frame rank statistic has four points.
- **Almost all the velocity's energy is in the first mode**, so several filter severities of the
  default ladder collapse onto one another ([What the evaluation sees](#what-the-evaluation-sees)).
- **One scheme, sampled at points.** The candidate is the one second-order centred scheme; an
  upwind scheme and cell-average sampling are not built (the log, open point 2).

## How it was generated

**The exact solution.** `burgers` is computed on the fly by the reader `Burgers` (format
`burgers`, a `ClosedFormTrajectory` in
[`fmeval/data/analytic.py`](https://github.com/khegazy/pde_metrics/blob/main/fmeval/data/analytic.py))
from the series of Equation (2), at the cell centres of the periodic $[0, 2\pi)$
([How it is sampled](#how-it-is-sampled)). Nothing is stored. The Bessel functions enter only as
ratios $I_n(a)/I_0(a)$, computed from SciPy's exponentially scaled `ive` so that nothing
overflows, and the first 60 modes are kept.

**The candidate scheme.** With `'+dataset.reader.candidate={scheme:central}'` the same reader
returns, as the prediction scored against the exact solution, the numerical solution of
Equation (3) on its own cells: centred differences of the flux $u^2/2$ and of
$\partial_{xx} u$, integrated in time from $-\sin x$ by `scipy.integrate.solve_ivp` (DOP853,
`rtol = 1e-10`, `atol = 1e-12`), every frame integrated from $t = 0$ at each read. The test
that reads its observed order is in
[`tests/test_analytic_datasets.py`](https://github.com/khegazy/pde_metrics/blob/main/tests/test_analytic_datasets.py).

The configuration,
[`configs/dataset/burgers.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/burgers.yaml),
states nothing beyond the reader's defaults; its comment block gives the grid-sequence command.
The key variables, where each is set:

| Variable | Value | Where it is set |
|---|---|---|
| Solution | Equation (2), the Cole–Hopf solution as a Fourier–Bessel series, 60 modes | `Burgers.solution` and `Burgers.TERMS` in `fmeval/data/analytic.py` |
| Candidate scheme | Equation (3), second-order centred differences on the reader's own cells, DOP853 at `rtol = 1e-10`, `atol = 1e-12` | reader option `scheme` (`exact` or `central`), set for the candidate by `'+dataset.reader.candidate={scheme:central}'`; `Burgers.solution` |
| Viscosity | $\nu = 0.1$; refused below 0.05 | reader option `nu` (default); `Burgers.MIN_NU` |
| Initial condition | $u(x, 0) = -\sin x$ | fixed in `Burgers` (the series' coefficients and the scheme's start) |
| Domain and boundary | $[0, 2\pi)$, periodic | `Burgers.__init__` (`length`, `boundary`) |
| Grid | 256 cells; the sequence 64, 128, 256 and 512 cells, one run per grid | reader option `grid` (default); `'+dataset.reader.grid=[64],[128],[256],[512]'` with `-m` |
| Times | 4 frames, $t = 0.5$, 1, 1.5 and 2 | reader options `n_frames`, `t_start`, `t_end` (defaults) |
| Fields | velocity, one channel | `Burgers.FIELDS`; `fields` in `configs/dataset/burgers.yaml` |
| Analysis grid | the native grid, no remap | `analysis_grid.resolution` left at its default |
| Precision | float64 | NumPy and SciPy in `Burgers.solution` |

### Variations of this problem in the repository

| Configuration | What it is | Readable here |
|---|---|---|
| `burgers` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/burgers.yaml)) | $u(x, 0) = -\sin x$ on the periodic $[0, 2\pi)$, $\nu = 0.1$, on 256 cells, 4 frames from $t = 0.5$ to $t = 2$ | Yes, computed |

**Other cases are reader overrides:**

- `'+dataset.reader.candidate={scheme:central}'`: the numerical solution of a second-order
  centred-difference scheme on the same cells, scored against the exact solution. Its error
  falls as $h^2$, $h$ the cell width.
- `'+dataset.reader.grid=[64],[128],[256],[512]'` with `-m`: the grid sequence of ratio 2, one
  run per grid, each scored on its own cells. The rows carry `param_resolution`.
- `'+dataset.reader.candidate={nu:0.11}'`: the exact solution at a wrong viscosity.

```bash
python evaluate.py -m dataset=burgers metrics=[rmse,max_error] \
  '+dataset.reader.candidate={scheme:central}' '+dataset.reader.grid=[64],[128],[256],[512]'
```

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/burgers_dynamics.webm"></video>

*The velocity of `burgers`, the exact solution its reader computes (not the candidate scheme):
101 frames from $t = 0$ to 5, 0.05 apart, every one drawn (a stride of 1), shown at 10 per
second (10 seconds) on one pair of axis limits, on the 256 cells the metrics are tested on. The configuration evaluates 4 times between
$t = 0.5$ and 2; the video samples the same exact solution from the initial sine to $t = 5$ under
the overrides `+dataset.reader.t_start=0`, `+dataset.reader.t_end=5` and
`+dataset.reader.n_frames=101`, by
`python -m fmeval.cards dynamics burgers --video --override +dataset.reader.t_start=0 --override +dataset.reader.t_end=5 --override +dataset.reader.n_frames=101`,
with the frames, the overrides and the limits in
`docs/datasets/_generated/burgers_dynamics.json`.* If the video does not play (Safari before
version 16, or Safari on iOS before 17.4), [download it](_generated/burgers_dynamics.webm).

The front sits at $x = 0$, which is the same point as $x = 2\pi$, so it is drawn in two halves,
at the left and right edges of the plot. Until about $t = 1.6$ the two halves steepen toward each
other while the crests, carried toward the front, fall from 1 to 0.82; afterwards the wave
decays, the crests falling to 0.37 by $t = 5$ and the slope at the front easing, and the
profile between the crests straightens (values from the computation under [The
problem](#the-problem); at $t = 5$, our computation on 4096 cells).

![Velocity at four times](_generated/burgers.png)

*The velocity at the four evaluated times, the frames testing uses, on the 256 cells the metrics are tested on: the front at $x = 0$ (the same point as $x = 2\pi$)
steepens and the wave decays. Drawn by `python -m fmeval.cards dynamics burgers`; the numbers are
in `docs/datasets/_generated/burgers.json`.*

## Equations

The equation on the periodic interval $[0, 2\pi)$, with viscosity $\nu$, is

$$
\partial_t u + u\,\partial_x u = \nu\,\partial_{xx} u, \qquad u(x, 0) = -\sin x. \tag{1}
$$

The Cole–Hopf transformation $u = -2\nu\,\partial_x\psi / \psi$ turns every positive solution
of the heat equation $\partial_t \psi = \nu\,\partial_{xx}\psi$ into a solution of Equation (1)
(Gesztesy and Holden 1998, Lemma 3.1, Eqs. 3.1 and 3.2). The initial condition needs
$\psi(x, 0) = \exp(-\cos x / 2\nu)$. With $a = 1/(2\nu)$ this is $\exp(a \cos(x - \pi))$, which
the expansion $e^{z\cos\theta} = I_0(z) + 2\sum_{n \ge 1} I_n(z)\cos n\theta$ (DLMF 10.35.2)
writes as a Fourier series in the modified Bessel functions $I_n$. The heat equation damps each
mode by $e^{-\nu n^2 t}$, so

$$
u(x, t) = \frac{4\nu \sum_{n \ge 1} n\,(-1)^n I_n(a)\, e^{-\nu n^2 t} \sin nx}
{I_0(a) + 2 \sum_{n \ge 1} (-1)^n I_n(a)\, e^{-\nu n^2 t} \cos nx}. \tag{2}
$$

Equation (2) is the derivation of `dataset_specs/02_grid_refinement_known_solution.md`
(Sect. 4.5), re-derived here; it was checked numerically against the same transformation
written as a heat-kernel integral (largest difference $5 \times 10^{-13}$), and the tests check
that it satisfies Equation (1).

**The candidate scheme.** On cells of width $h$ the scheme replaces the derivatives in
Equation (1) by centred differences,

$$
\frac{du_i}{dt} = -\frac{u_{i+1}^2 - u_{i-1}^2}{4h} + \nu\,\frac{u_{i+1} - 2u_i + u_{i-1}}{h^2}, \tag{3}
$$

and integrates in time to a tolerance whose error is far below the spatial one ($7 \times
10^{-12}$ against $5 \times 10^{-5}$ on 512 cells). Both differences are second order, so the
error against Equation (2) falls as $h^2$. On a sequence of grids refined by $r = 2$ the
observed order between grids $k$ and $k + 1$ is (Roy 2005, Eq. 8)

$$
p = \frac{\ln\left(L_k / L_{k+1}\right)}{\ln r}, \tag{4}
$$

with $L$ the `rmse` or the `max_error` of the candidate, and its known value is 2.

## How it is sampled

- **Domain and grid.** The periodic interval $[0, 2\pi)$ on 256 cells. Every value is the
  solution at a cell centre, and the scheme's cells are the same, so no node offset enters.
- **Viscosity.** $\nu = 0.1$, a Reynolds number of 10 for the sine's unit amplitude and unit
  length scale $1/k$, $k = 1$ its wavenumber (on the domain's length $2\pi$ it would be about 63;
  our arithmetic), the spec's choice: the front is resolved on every grid of the sequence. The
  reader refuses $\nu < 0.05$, where the series of Equation (2) cancels and loses its precision.
- **Time window.** Four frames, $t = 0.5$, 1, 1.5 and 2.

## Boundaries

The axis is **periodic**, which is the problem's own boundary condition.

## What the evaluation sees

- **The grid sequence reaches the known order.** Against the exact solution the scheme's
  observed order is 1.93 to 2.02 between 64 and 128 cells, and within 0.006 of 2 between 128,
  256 and 512 cells, for both `rmse` and `max_error` at all four times
  (`tests/test_analytic_datasets.py`). The analysis computes Equation (4) from the rows of the
  four runs, `fmeval.analysis.observed_order(fmeval.io.load_runs(<folders>),
  anchor_label="mean_field")`, with the change of the order between pairs beside it.
- **Twenty metrics run on a one-dimensional velocity.** The pointwise errors, the gradient and
  negative-norm metrics, the spectral, increment and tail metrics, and `kinetic_energy`. The
  metrics of density, vorticity or pressure, the transport and persistence metrics among them,
  and the ensemble metrics produce no rows. The calibration puts almost all the velocity's
  energy in the first mode, so several filter severities collapse onto one another. Costs and
  the calibration are in its log, `docs/datasets/logs/burgers.md`.

## References

- Gesztesy, F. and Holden, H. (1998). The Cole–Hopf and Miura transformations revisited.
  arXiv:solv-int/9812025. <https://arxiv.org/abs/solv-int/9812025>. Lemma 3.1 and Eqs. 3.1–3.2,
  read on ar5iv; re-read on 2026-11-30 in the arXiv PDF, with Sect. 1 (the transformation's
  history, and Burgers's introduction of the equation in 1940 "as a simple model of
  turbulence").
- Hopf, E. (1950). The partial differential equation $u_t + u u_x = \mu u_{xx}$.
  *Communications on Pure and Applied Mathematics* 3, 201–230. Cole, J. D. (1951). On a
  quasi-linear parabolic equation occurring in aerodynamics. *Quarterly of Applied
  Mathematics* 9, 225–236. Not opened; cited through Gesztesy and Holden.
- Burgers, J. M. (1940). Application of a model system to illustrate some points of the
  statistical theory of free turbulence. *Proceedings of the Koninklijke Nederlandse Akademie
  van Wetenschappen* 43, 2–12. Not opened; cited through Gesztesy and Holden (their ref. [9]).
- NIST Digital Library of Mathematical Functions, Eq. 10.35.2. <https://dlmf.nist.gov/10.35>.
  Re-read on 2026-11-30.
- Roy, C. J. (2005). Review of code and solution verification procedures for computational
  simulation. *Journal of Computational Physics* 205(1), 131–156.
  <https://doi.org/10.1016/j.jcp.2004.10.036>. Eqs. 5, 7 and 8, as read for
  `dataset_specs/02`; re-read on 2026-11-30 from a copy of the journal version: Sect. 2.3
  (p. 134), Sect. 2.3.2 and Eq. 6 (pp. 135–136), Sect. 2.4 (p. 136), Sect. 2.5 (p. 137) and
  Eq. 8 (p. 140).
