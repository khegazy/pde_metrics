# Sedov–Taylor blast wave (cylindrical)

!!! note "`sedov_taylor` is computed, not simulated"
    This configuration is the exact similarity solution of a textbook problem, computed on the
    fly whenever a frame is read. It tests the metrics that need a shock or pressure against
    an answer known in advance, on a front that is curved and so oblique to the grid at every
    angle. It is registered as evidence, as an analytic check (`evidence_datasets` in
    `configs/cards/default.yaml`), and it says nothing about turbulence. A metric
    that needs a periodic domain is not run on it.

## The problem

A large energy $E$ per unit length is released instantly along a line in a gas of uniform
density $\rho_0$ at rest with negligible pressure. A circular shock runs outward and slows
down as it sweeps up gas. Because no length or time scale enters except through $E$ and
$\rho_0$, the flow is self-similar: every profile is a fixed shape stretched to the current
shock radius (Taylor 1950; Sedov 1959). This is the two-dimensional (cylindrical) form of the
blast wave Taylor used for the first atomic explosion, and it is a standard verification
problem for compressible codes (Kamm and Timmes 2007).

Behind the front the gas is swept into a thin dense shell: the density jumps to six times the
ambient value at the shock and falls to zero on the axis, while the pressure falls only to
about a third of its value behind the shock and stays finite there (Kamm and Timmes 2007,
Sect. 4.1: "the pressure asymptotes to a nonzero value at the origin; since the density
vanishes there, the specific internal energy grows without bound"; the values are under
[Values](#values)).

The page holds one configuration, `sedov_taylor`, the exact solution itself. Candidates with a
known error, the same blast at a later time or with another energy, are not configurations of
their own but reader options ([How it was generated](#how-it-was-generated)).

## What it tests

| Configuration | What metrics are tested on with it |
|---|---|
| `sedov_taylor` | **The shock metrics on a curved front.** The six shock metrics, `shock_mask_overlap`, `shock_set_distance`, `shock_set_hausdorff`, `shock_set_hausdorff95`, `shock_set_masd` and `shock_set_baddeley_delta`, share one detector, which flags a cell when the pressures of its two neighbours along any grid axis differ by at least the ratio across a Mach-1.3 shock (`metrics/shock_set_distance/card.md`, Definition, Eq. 1). Before this dataset their only shock was Sod's, one or two cells on a line, where a displacement, a size change and a rotation cannot be told apart (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 1). Here the front is a closed circle, so the detector's axis-by-axis test meets the front at every angle in one frame (spec 03's need (a)). **Known geometric errors.** With `'+dataset.reader.candidate={time_offset:0.2}'` every point of the front moves out by a known distance, and with `'+dataset.reader.candidate={energy:0.6}'` the front is a known factor larger; the shock-set distances must return those radius changes to within a cell ([What the evaluation sees](#what-the-evaluation-sees); spec 03's need (c), Sect. 3.8; build-order step 7). **The default degradation ladder on a field with a shock and an absolute pressure.** Every metric that runs on a bounded domain, the pointwise errors, `kinetic_energy`, the six shock metrics and the persistence metrics `persistence_distance` and `persistence_wasserstein` (the second did not finish one frame of the ladder in 600 s), is scored through the ladder against a field known exactly, as an analytic check (`configs/cards/default.yaml`; the log, "What part is evaluated") |

## Why this is the right test

- **The answer is exact.** The front's radius and speed, the jump across it and the whole
  profile behind it are closed forms, Equations (2) to (5), with one constant, $\alpha$, fixed
  by the energy, Equation (6). Kamm and Timmes (2007, Sect. 4.1 and Table 2) compare the same
  profiles with Sedov's (1959) tabulated cylindrical values at $\gamma = 1.4$, which most match
  to all four printed digits. The reader's profile satisfies the Euler equations behind the front
  (residual $3 \times 10^{-7}$ of the terms), conserves mass ($3 \times 10^{-8}$) and balances the
  fluxes across the front ($1.1 \times 10^{-8}$) (`tests/test_analytic_datasets.py`; the log).
  A metric's disagreement with its known answer is a fault of the metric or the harness, not of
  the reference.
- **The front meets the grid at every angle.** The detector compares neighbours along the grid
  axes, where Schaal and Springel (2015, Sect. 2.3.2), whose criterion it takes, compare
  neighbours "along the shock direction" (`metrics/shock_set_distance/card.md`, Definition). A
  straight front tests that choice at one angle; a circle tests it at every angle at once. Kamm
  and Timmes (2007, Sect. 1) call the constant-density Sedov blast a "stalwart test case in the
  verification of hydrodynamic codes", one that is "not a particularly strenuous test for a
  modern hydrocode, except perhaps for using Cartesian meshes to find the spherically symmetric
  solution": the round front on a square grid is the hard part.
- **The same problem is the shock finders' own test.** Schaal and Springel (2015, Sect. 3.1 and
  Fig. 1) validate the surface found by their shock finder, whose pressure criterion the detector
  here takes, on three-dimensional Sedov blasts against the analytic surface $4\pi R^2$. The
  two-dimensional counterpart is the flagged set against the circle $r = r_2(t)$ (spec 03,
  Sect. 3.1, the spec author's transfer).
- **Every geometric error has a known answer.** The solution at a later time is a physically
  consistent radial displacement of every point of the front by $r_2(t + \delta t) - r_2(t)$,
  and a blast of another energy a pure size error by $(E'/E)^{1/4}$, with every jump keeping its
  exact size (spec 03, Sect. 3.1, "Serves").
- **The shock is far above the detector's threshold, and nothing else is flagged.** The jump is
  the strong-shock one, so the post-shock pressure exceeds the ambient one by a factor above
  $10^5$ against the detector's ratio of 1.805, and the smooth profile behind the front flags
  nothing: the reference set is exactly the front ([What the evaluation
  sees](#what-the-evaluation-sees)).
- **It is cheap.** Nothing is stored; the deterministic metrics on the default ladder take 21 s
  for all four frames (the log, "What part is evaluated").

**Its limits.**

- **One isolated front, no turbulence.** The north-star case of this repository is many small
  shocks embedded in compressible turbulence (`CLAUDE.md`, "Core problem framing"); here there is
  one circular shock in a gas at rest, and the evidence label says the dataset says nothing about
  turbulence. A metric that matches shocks object by object cannot be told apart from one that
  pools every flagged cell, since there is only one object (our reading).
- **A point-sampled exact solution, not a solver's front.** Every value is the closed form at a
  cell centre, as Kamm and Timmes (2007, Sect. 4.1) also compute their standard cases, so the front is a step
  within one cell. A solver smears a front over several cells, Schaal and Springel's shock zone
  having "a typical thickness of 3–4 cells" (their Sect. 2.3.3), and spec 03 (Sect. 2, item 2)
  estimates that a Mach-2 shock spread over five cells falls below the detector's ratio. So the
  dataset tests the metrics on the sharpest possible front, not on what a solver or a surrogate
  produces (our reading).
- **The zero-pressure limit with a patch.** The similarity solution assumes no pressure ahead of
  the front; the stored ambient pressure $10^{-6}$ makes the field inconsistent at order
  $p_0/p_2$ ([How it is sampled](#how-it-is-sampled)).
- **Four frames of one shape.** The flow is self-similar, so the four frames are one profile
  stretched to four radii: four known answers, not four independent samples, and a per-frame
  rank statistic has four points (the log, "What part is evaluated"; the stretching is our
  reading of the self-similarity).
- **Walls, not a periodic domain.** The spectral, increment, tail and transport metrics need a
  periodic domain and are not run (the log); `persistence_wasserstein` did not finish one frame
  of the default ladder in 600 s.
- **No frame without a shock.** Spec 03's need (d), a reference with no shock, is not met by the
  configuration: every frame holds the ring (the log, "What the dataset is for").
- **Not every geometric answer is pinned.** The displaced, rather than enlarged, circle and
  Schaal and Springel's check of the flagged cell count against $2\pi r_2/\Delta x$ are not
  pinned by a test (the log, open points; build-order step 7).

## How it was generated

**The closed form.** `sedov_taylor` is computed on the fly by the reader `SedovTaylor` (format
`sedov_taylor`, a `ClosedFormTrajectory` in
[`fmeval/data/analytic.py`](https://github.com/khegazy/pde_metrics/blob/main/fmeval/data/analytic.py))
from Equations (2) to (6) below, at the cell centres of $[0, 2)^2$ ([How it is
sampled](#how-it-is-sampled)). No solver is run and nothing is stored. The tests that check it
are in
[`tests/test_analytic_datasets.py`](https://github.com/khegazy/pde_metrics/blob/main/tests/test_analytic_datasets.py).
The configuration,
[`configs/dataset/sedov_taylor.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/sedov_taylor.yaml),
states nothing beyond the reader's defaults. The key variables, where each is set:

| Variable | Value | Where it is set |
|---|---|---|
| Solution | Equations (2) to (5): the strong-shock jump and the similarity profile of Kamm and Timmes (2007) at $j = 2$ and uniform ambient density, the profile inverted by bisection in $\log s$ | `SedovTaylor.front`, `SedovTaylor.profile` and `SedovTaylor.solution` in `fmeval/data/analytic.py` |
| Blast energy | $E = 0.311357$ per unit length, Kamm and Timmes's standard cylindrical case | reader option `energy` (default) |
| Ambient state | $\rho_0 = 1$, at rest, with pressure $p_0 = 10^{-6}$ ahead of the front | reader options `density` and `pressure` (defaults) |
| Ratio of specific heats | $\gamma = 1.4$; the reader refuses a value outside $(1, 2)$ | reader option `gamma` (default) |
| Energy constant | $\alpha = 0.9840740$, Equation (6) by 128-point Gauss–Legendre quadrature, computed once per reader | `SedovTaylor.__init__` (`SedovTaylor.alpha`) |
| Domain, grid and blast | $[0, 2)^2$ on $128^2$ cells, the blast at the centre of the square | reader options `length` and `grid` (defaults); `polar` in `fmeval/data/analytic.py` |
| Boundaries | Neumann on both axes; the reader refuses a window in which the front reaches the edge | `SedovTaylor.__init__` |
| Times | 4 frames from $t = 0.25$ to $t = 1$, evenly spaced; the front grows from 24 to 48 cells in radius | reader options `n_frames`, `t_start` and `t_end` (defaults) |
| Cell value | the closed form at the cell centre, a point value, not a cell average | `ClosedFormTrajectory` (`centres`) and `SedovTaylor.solution` |
| Fields | density, velocity (its two components, radial) and pressure, each the closed form's own | `SedovTaylor.FIELDS`; `fields` in `configs/dataset/sedov_taylor.yaml` |
| Analysis grid | the native grid, no remap | `analysis_grid.resolution` left at its default |
| Precision | float64 | NumPy in `SedovTaylor.solution` |

### Variations of this problem in the repository

| Configuration | What it is | Readable here |
|---|---|---|
| `sedov_taylor` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/sedov_taylor.yaml)) | Kamm and Timmes's standard cylindrical case: $\gamma = 1.4$, $\rho_0 = 1$, $E = 0.311357$, ambient pressure $10^{-6}$, at the centre of $[0, 2)^2$ on $128^2$ cells, 4 frames from $t = 0.25$ to $t = 1$ | Yes, computed |

**Candidates with a known answer** are reader overrides; both sides are exact:

- `'+dataset.reader.candidate={time_offset:0.2}'`: the solution at $t + 0.2$. Every point of
  the front moves out by $r_2(t + 0.2) - r_2(t)$, and every jump keeps its exact size.
- `'+dataset.reader.candidate={energy:0.6}'`: a blast of the wrong energy, a pure size
  error: the front is $(0.6/0.311357)^{1/4} = 1.178$ times the reference's radius at every time.

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/sedov_taylor_dynamics.webm"></video>

*The density of `sedov_taylor`, the exact solution its reader computes: 100 frames from
$t = 0.016$ to 1.6, 0.016 apart, every one drawn (a stride of 1), shown at 10 per second on one
colour range shared by every frame, $[4.2 \times 10^{-10}, 5.9991]$, on the $128^2$ cells the metrics are tested on. The
configuration evaluates 4 times between $t = 0.25$ and 1; the video samples the same exact
solution from a front 6 cells in radius to one 61 cells in radius, before it reaches the
edge of the domain at $t = 1.778$, under the overrides `+dataset.reader.t_start=0.016`,
`+dataset.reader.t_end=1.6` and `+dataset.reader.n_frames=100`, by
`python -m fmeval.cards dynamics sedov_taylor --video density --override +dataset.reader.t_start=0.016 --override +dataset.reader.t_end=1.6 --override +dataset.reader.n_frames=100`,
with the frames, the overrides and the colour range in
`docs/datasets/_generated/sedov_taylor_dynamics.json`.* If the video does not play (Safari
before version 16, or Safari on iOS before 17.4),
[download it](_generated/sedov_taylor_dynamics.webm).

The front is the outer edge of a bright ring, the shell of swept-up gas at six times the ambient
density, around an interior emptied almost to vacuum. It expands quickly at first and then ever
more slowly: its radius grows as $t^{1/2}$, from 0.095 at $t = 0.016$ to 0.949 at $t = 1.6$, ten
times further, while its speed falls from 2.96 to 0.30 (Equation (2); our arithmetic). Because
the flow is self-similar, the ring keeps its shape and only grows. The density is shown because
its jump at the front is the same at every time, so the shared colour range shows the front in
every frame; the pressure behind the front falls as $1/t$, a factor of 100 across the video, so
on a shared range the late frames would be nearly blank. At the first frames the front is only a
few cells across and drawn as a stepped polygon of cells.

![Pressure at four times](_generated/sedov_taylor_pressure.png)

*The pressure at the four evaluated times, the frames testing uses, on the $128^2$ cells the metrics are tested on: the front grows as $t^{1/2}$ and its jump falls as $1/t$; behind it the pressure falls smoothly to a finite value on the axis. Drawn by
`python -m fmeval.cards dynamics sedov_taylor`, which also draws density and both velocity
components; the numbers behind each are in `docs/datasets/_generated/sedov_taylor_*.json`.*

## Equations

### Governing equations

The Euler equations of an ideal gas in cylindrical symmetry, for density $\rho$, radial
velocity $u$ and pressure $p$ (Kamm and Timmes 2007, Eqs. 1–3 with geometry index $j = 2$):

$$
\rho_t + (\rho u)_r + \frac{\rho u}{r} = 0, \qquad
u_t + u u_r + \frac{p_r}{\rho} = 0, \qquad
\left(\partial_t + u\,\partial_r\right) \ln\frac{p}{\rho^{\gamma}} = 0. \tag{1}
$$

### The front and the jump

The shock radius and speed are (Kamm and Timmes 2007, Eqs. 12–13 at $j = 2$)

$$
r_2(t) = \left(\frac{E\,t^2}{\alpha\,\rho_0}\right)^{1/4}, \qquad u_s = \frac{r_2}{2t}, \tag{2}
$$

and immediately behind it the strong-shock state (their Eqs. 14–16)

$$
\rho_2 = \rho_0\,\frac{\gamma + 1}{\gamma - 1}, \qquad
u_2 = \frac{2 u_s}{\gamma + 1}, \qquad
p_2 = \frac{2 \rho_0 u_s^2}{\gamma + 1}. \tag{3}
$$

### The profile behind the front

With $\lambda = r/r_2$, the similarity variable $V$ runs from $V_0 = 1/(2\gamma)$ on the axis to
$V_2 = 1/(\gamma + 1)$ at the shock. Writing $s = 2\gamma V - 1$ and

$$
x_1 = (\gamma + 1) V, \quad x_2 = \frac{\gamma + 1}{\gamma - 1}\, s, \quad
x_3 = (\gamma + 1)(1 - \gamma V), \quad x_4 = \frac{\gamma + 1}{\gamma - 1}(1 - 2V), \tag{4}
$$

the solution is, in parametric form,

$$
\lambda = x_1^{-1/2}\, x_2^{(\gamma - 1)/(2\gamma)}\, x_3^{-1/2}, \qquad
\frac{u}{u_2} = x_1 \lambda, \qquad
\frac{\rho}{\rho_2} = x_2^{1/\gamma} \left(\frac{x_3}{x_4}\right)^{2/(2 - \gamma)}, \qquad
\frac{p}{p_2} = x_1 \left(\frac{x_3}{x_4}\right)^{\gamma/(2 - \gamma)}. \tag{5}
$$

These are Kamm and Timmes's general expressions (their Eqs. 29–47, numbered as in Timmes's
public implementation `sedov_library_qp.f90`, which was read; the report's PDF could not be
rendered here) specialised to $j = 2$ and a uniform ambient density. The specialisation is
this repository's algebra, checked numerically against the general expressions to
$2 \times 10^{-15}$. The reader inverts $\lambda(s)$ by bisection in $\log s$, which resolves
the axis, where $\lambda \propto s^{(\gamma - 1)/(2\gamma)}$.

In the report itself, read on 2026-11-30, the same expressions are numbered differently: $V_2$
is Eq. 5 and $V_0$ Eq. 61, the exponents and combinations Eqs. 19–29, the four functions $x_1$
to $x_4$ Eqs. 30–33, and $\lambda$, $u/u_2$, $\rho/\rho_2$ and $p/p_2$ Eqs. 34 and 36–38; its
Eqs. 39–47 are the limits at two removable singularities, which do not arise here. Equation (4)
and the exponents of Equation (5) are its Eqs. 19–38 at $j = 2$, $\omega = 0$ (our algebra,
redone for this page).

### The energy constant

$\alpha$ makes the energy behind the front equal $E$. Equating $E$ with
$\int_0^{r_2} \left(\tfrac12 \rho u^2 + p/(\gamma - 1)\right) 2\pi r\,dr$ and using Equations (2)
and (3) gives

$$
\alpha = \frac{\pi}{\gamma^2 - 1} \int_0^1 \left(\frac{\rho}{\rho_2}\frac{u^2}{u_2^2}
+ \frac{p}{p_2}\right) \lambda\, d\lambda, \tag{6}
$$

which is the code's $(j - 1)\pi\,(J_1 + 2J_2/(\gamma - 1))$ (their Eq. 57). The reader integrates
it by 128-point Gauss–Legendre quadrature. The same integral at $j = 3$ reproduces Kamm and
Timmes's spherical value 0.851072 to seven digits. Equation (6) is also the report's Eq. 54,
$\alpha = 8C_0 \int_0^1 (g f^2 + h)\,\lambda^{j-1}\,d\lambda \,/\, \left((\gamma^2 - 1)(j + 2)^2\right)$
with $C_0 = 2\pi$ at $j = 2$ and $f$, $g$, $h$ the three ratios of Equation (5) (our algebra).

### Values

| quantity | value | where from |
|---|---|---|
| $\alpha$ at $\gamma = 1.4$ | 0.9840740 | Equation (6), computed here |
| $\alpha$ implied by Kamm and Timmes's printed $E = 0.311357$ and $r_2(1) = 0.75$ | 0.98404 | their Sect. 4.1, as `dataset_specs/03_two_dimensional_shocks.md`, Sect. 3.1 reads it |
| $\alpha$ as Kamm and Timmes tabulate it, cylindrical, $\gamma = 1.4$ | 0.984041 | their Table 4 |
| $r_2(1)$ with $E = 0.311357$ | 0.749994 | Equation (2) |
| $\rho_2 / \rho_0$ | 6 | Equation (3) |
| $p$ on the axis over $p_2$ | 0.3729 | Equation (5) at $V = V_0$; the same in Kamm and Timmes's Table 2 at small $\lambda$ |

The two values of $\alpha$ differ by $3.3 \times 10^{-5}$, so the front sits 6 millionths short
of 0.75 at $t = 1$. The spherical check above says the integral is right; the printed cylindrical
energy carries the difference.

Kamm and Timmes's Table 4 confirms where the difference sits: it lists the cylindrical
$\alpha = 0.984041$, the value their printed energy implies, and their Table 5 the front at
0.750000 at $t = 1$. Its spherical $\alpha$ is 0.851060, below the spherical energy 0.851072 of
their Sect. 4.1, which equals $\alpha$ when the front is at 1 at $t = 1$. For this page Equation
(6) was integrated a second way, as the report's Eq. 54 over $\log s$ with an adaptive quadrature
rather than in $\lambda$ by Gauss–Legendre: it gives 0.9840740168800 at $j = 2$, the reader's
value to $10^{-14}$, and 0.8510719 at $j = 3$ (our computation). So the repository's integral
agrees with their spherical energy and lies above both tabulated values, by $3.3 \times 10^{-5}$
cylindrical and $1.2 \times 10^{-5}$ spherical; why their table is lower was not found (our
reading; they name quadrature tolerances among the causes of small disagreements with Sedov's
tables, Sect. 4.1).

## How it is sampled

- **Domain and grid.** The square $[0, 2)^2$ with the blast at its centre, on $128^2$ cells;
  every value is the solution at a cell centre.
- **Ambient pressure.** The similarity solution assumes zero pressure ahead of the front. The
  shock detector needs a positive one (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 2),
  so the gas ahead of the front holds $p_0 = 10^{-6}$ and the profile behind it is the
  zero-pressure one. The mismatch is of order $p_0/p_2$, $10^{-5}$ at the last frame.
- **Time window.** Four frames from $t = 0.25$ to $1$: the front grows from 24 to 48 cells in
  radius. The reader refuses a window in which the front reaches the edge of the domain.
- **No pressure is derived.** The pressure is the closed form's own, Equation (5).

## Boundaries

Both axes are **Neumann** (zero-gradient). Within the window the front never reaches the
edge, so the gas at the boundary is uniform and at rest and the boundary type does not change
the solution. The degradations act on the field extended by its mirror image, as on
[the Sod shock tube](sod_shock_tube.md#boundaries).

## What the evaluation sees

- **The shock set is a closed ring.** The detector flags 268 cells at $t = 0.25$ and 540 at
  $t = 1$, every one within one cell of the front, at every angle to the grid. The post-shock
  pressure exceeds the ambient one by a factor above $10^5$, so the detector's threshold (a Mach-1.3 ratio of 1.805 at
  $\gamma = 1.4$) is far exceeded; the smooth profile behind it flags nothing.
- **A displaced front is read at cell resolution.** Against the candidate at a later time or with
  a larger energy, the average surface distance is the radius change less about half a cell, and
  the Hausdorff distance the change plus about half a cell (`tests/test_analytic_datasets.py`),
  as a straight front's $(s - \tfrac12)\Delta x$ and $s\Delta x$ are.
- **Costs and calibration** are in its log, `docs/datasets/logs/sedov_taylor.md`.

## References

- Kamm, J. R. and Timmes, F. X. (2007). On efficient generation of numerically robust Sedov
  solutions. Los Alamos report LA-UR-07-2849. <https://cococubed.com/papers/la-ur-07-2849.pdf>;
  code at <https://cococubed.com/research_pages/sedov.shtml>. Read on 2026-11-30 (the PDF's text
  extracted with Ghostscript): Sect. 1, Eqs. 1–3, 5, 12–16, 19–38, 54–57 and 61, Sect. 4.1 and
  Tables 2, 4 and 5.
- Schaal, K. and Springel, V. (2015). Shock finding on a moving mesh – I. Shock statistics in
  non-radiative cosmological simulations. *Monthly Notices of the Royal Astronomical Society*
  446(4), 3992–4007. <https://doi.org/10.1093/mnras/stu2386>; arXiv:1407.4117. Read on
  2026-11-30 in the arXiv version: Sects. 2.3.2, 2.3.3 and 3.1, and Fig. 1.
- Sedov, L. I. (1959). *Similarity and Dimensional Methods in Mechanics*. Academic Press. Not
  opened; reproduced by Kamm and Timmes.
- Taylor, G. I. (1950). The formation of a blast wave by a very intense explosion. I.
  Theoretical discussion. *Proceedings of the Royal Society A* 201(1065), 159–174.
  <https://doi.org/10.1098/rspa.1950.0049>. Not opened here; read by the author of
  `dataset_specs/03_two_dimensional_shocks.md` (summary and Eq. 38). The publisher refused an
  automated reader on 2026-11-30; the volume, issue and pages were checked against the Crossref
  record.
