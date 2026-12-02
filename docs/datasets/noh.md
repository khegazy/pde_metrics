# Noh implosion (cylindrical)

!!! note "`noh` is computed, not simulated"
    This configuration is the exact solution of a textbook problem, computed on the fly
    whenever a frame is read. It tests the metrics that need a shock or pressure against an
    answer known in advance, on a circular front whose jump never changes. It is registered as
    evidence, as an analytic check (`evidence_datasets` in `configs/cards/default.yaml`), and
    it says nothing about turbulence. A metric that needs a
    periodic domain is not run on it.

## The problem

Cold gas (zero pressure) streams radially inward at a uniform speed toward an axis. At the
axis it stagnates, and a circular shock runs outward at constant speed, leaving the gas behind
it at rest, compressed and hot. Noh (1987) posed it to expose the errors that artificial
viscosity makes at strong shocks; it is a standard test because the exact solution is
piecewise constant behind the shock and closed-form ahead of it.

Ahead of the shock the gas keeps flowing inward and piles up as it converges, so its density
rises toward the front; behind the front the gas is uniform. Liska and Wendroff (2003,
Sect. 4.5) call the solution "an infinite strength circularly symmetric shock reflecting from
the origin": infinite because the gas it runs into has no pressure.

The page holds one configuration, `noh`, the exact solution itself. Candidates with a known
error are not configurations of their own but reader options ([How it was
generated](#how-it-was-generated)).

## What it tests

| Configuration | What metrics are tested on with it |
|---|---|
| `noh` | **The shock metrics on a circular front of constant strength.** The six shock metrics, `shock_mask_overlap`, `shock_set_distance`, `shock_set_hausdorff`, `shock_set_hausdorff95`, `shock_set_masd` and `shock_set_baddeley_delta`, share one detector, which flags a cell when the pressures of its two neighbours along any grid axis differ by at least the ratio across a Mach-1.3 shock (`metrics/shock_set_distance/card.md`, Definition, Eq. 1). Before this dataset and `sedov_taylor` their only shock was Sod's, one or two cells on a line, where a displacement, a size change and a rotation cannot be told apart (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 1). Noh's front is a circle, so it crosses the grid at every angle in one frame (spec 03's need (a)), and its post-shock state is the same at every time, so the jump the detector reads never changes while the radius grows: from one frame to the next only the front's position changes (the log, "What the dataset is for"). **A known displacement.** With `'+dataset.reader.candidate={time_offset:0.3}'` every point of the front moves out by $0.3/3 = 0.1$ with the jump unchanged, and the shock-set distances must return that radius change to within a cell ([What the evaluation sees](#what-the-evaluation-sees); spec 03's need (c); build-order step 7). **A frame with no shock**, under `+dataset.reader.t_start=0 +dataset.reader.n_frames=5` (spec 03's need (d)). **The default degradation ladder on a field with a shock and an absolute pressure.** Every metric that runs on a bounded domain, the pointwise errors, `kinetic_energy`, the six shock metrics and the persistence metrics `persistence_distance` and `persistence_wasserstein` (about 5 s a frame each), is scored through the ladder against a field known exactly, as an analytic check (`configs/cards/default.yaml`; the log, "What part is evaluated") |

**How it differs from [the Sedov–Taylor blast](sedov_taylor.md) as a test.** Both are exact
circular shocks on the same grid, read by the same detector. In Sedov–Taylor the shock slows
down and weakens: its radius grows as $t^{1/2}$ and the pressure behind it falls as $1/t$, over a
structured profile, a thin dense shell around a nearly empty interior, with gas at rest ahead
of it. In Noh the shock has constant speed and constant strength, the gas behind it is uniform
and at rest, and the gas ahead of it is moving inward and is not uniform: its density rises
toward the front as $1 + t/r$, Equation (1). So Noh separates the front's position from every
other change: the pressure field is a disc of one value on a background of another, the same
two values at every time, and only its radius changes (our reading of Equations (1) and (3)).
Sedov–Taylor tests the metrics on a front whose strength changes and on a smooth profile behind
it; Noh does not.

## Why this is the right test

- **The answer is exact.** The front's radius, its speed and the states on both sides are
  closed forms, Equations (1) to (3). Liska and Wendroff (2003, Sect. 4.5) and Sutherland (2010,
  Sect. 6.1.6, Table 9) print the same solution at $\gamma = 5/3$, and the reader reproduces
  their values exactly; the tests also check its jump balance at $\gamma = 5/3$ and $1.4$ (to
  $1.4 \times 10^{-9}$) and the continuity equation ahead of the shock
  (`tests/test_analytic_datasets.py`; the log). A metric's disagreement with its known answer is
  a fault of the metric or the harness, not of the reference.
- **Only the front moves.** The post-shock state, the pressure ahead of the shock and the
  density just ahead of the front, $\rho_0 (\gamma + 1)/(\gamma - 1) = 4$, are the same at every
  time (Equations (2) and (3) at $r = D t$; our arithmetic), so the jump the detector reads is
  the same in every frame. The candidate at a later time is therefore a radial displacement of
  the front by $D\,\delta t$ at every point, with no change of strength to confound it (spec 03,
  Sect. 3.4, "Serves").
- **The front meets the grid at every angle.** The detector compares neighbours along the grid
  axes; a circle tests that choice at every angle at once, as on `sedov_taylor`. On this problem
  the angle matters to solvers too: Sutherland (2010, Sect. 6.1.6) reports "the extreme tendency
  for the Odd-Even or striping instability to set in in regions where the curved shock becomes
  aligned with the grid", which "can extend up to 30 degrees from each axis".
- **A hard problem for shock-capturing codes, with an exact answer.** Liska and Wendroff
  (2003, Sect. 4.5) call it "a difficult problem": of the eight schemes they compared, four
  failed to run on their $400 \times 400$ grid. The exact solution is the reference that a
  solver's or a surrogate's front on this problem would be measured against (our reading).
- **The shock is far above the detector's threshold, and nothing else is flagged.** The
  post-shock pressure exceeds the pressure ahead by $5.3 \times 10^6$ against the detector's ratio
  of 1.805, and the pressure is uniform on each side, so the reference set is exactly the front
  ([What the evaluation sees](#what-the-evaluation-sees)).
- **It is cheap.** Nothing is stored; the deterministic metrics on the default ladder take 31 s
  for all four frames (the log, "What part is evaluated").

**Its limits.**

- **One isolated front, no turbulence.** The north-star case of this repository is many small
  shocks embedded in compressible turbulence (`CLAUDE.md`, "Core problem framing"); here there is
  one circular shock, and the evidence label says the dataset says nothing about turbulence. A
  metric that matches shocks object by object cannot be told apart from one that pools every
  flagged cell, since there is only one object (our reading).
- **A point-sampled exact solution, not a solver's front, and none of a solver's errors.** Every
  value is the closed form at a cell centre, so the front is a step within one cell, where a
  solver smears it over several. Solvers also make errors on this problem that the exact
  solution does not have. The best known is "wall heating": most codes produce anomalous heating
  near the origin, because numerical dissipation generates entropy as the shock forms there, and
  the density near the origin drops below its correct value while the pressure stays at the
  correct level (Timmes, the Noh verification page; Liska and Wendroff 2003, Sect. 4.5, report
  "a very large error in the density at the center" from Lagrangian codes). The other is the
  striping along the grid axes above. A computed exact solution has neither: its density behind
  the front is exactly 16 up to the axis. So the dataset cannot show whether a metric detects
  either error; a candidate carrying them would have to come from a solver (our reading).
- **The pressure takes two values.** Behind the front it is $16/3$ and ahead of it $10^{-6}$,
  so a metric that reads pressure sees a uniform disc on a uniform background, and nothing here
  tests its response to a smooth pressure variation; `sedov_taylor` does (our reading).
- **The zero-pressure limit with a patch.** The exact solution has no pressure ahead of the
  shock; the stored $10^{-6}$ is held constant while the inflow's density rises, which gas
  compressed without exchanging heat would not do, so the field is inconsistent at order
  $p_0/p_2 \approx 2 \times 10^{-7}$ ([How it is sampled](#how-it-is-sampled); our reasoning).
- **$\gamma = 5/3$, not the detector's 1.4.** The detector's threshold is fixed at
  $\gamma = 1.4$, so on this field it corresponds to another Mach number (spec 03, Sect. 3.4);
  `+dataset.reader.gamma=1.4` gives the same construction at the detector's $\gamma$.
- **Four frames of one shape.** The solution depends on $r$ and $t$ only through $r/t$
  (Equation (1)), so the four frames are one pattern stretched to four radii: four known
  answers, not four independent samples, and a per-frame rank statistic has four points (the
  log, "What part is evaluated"; the stretching is our reading of Equation (1)).
- **Walls, not a periodic domain.** The spectral, increment, tail and transport metrics need a
  periodic domain and are not run (the log).
- **No frame without a shock in the configuration.** The frame at $t = 0$ is left to an
  override, because a frame where every shock metric is 0 at every severity has no rank
  correlation (the log, "What part is evaluated").
- **Not every geometric answer is pinned.** The displaced, rather than enlarged, circle of
  spec 03, Sect. 3.8, is not pinned by a test; the candidate here enlarges the circle (the log,
  open points).

## How it was generated

**The closed form.** `noh` is computed on the fly by the reader `Noh` (format `noh`, a
`ClosedFormTrajectory` in
[`fmeval/data/analytic.py`](https://github.com/khegazy/pde_metrics/blob/main/fmeval/data/analytic.py))
from Equations (1) to (3) below, at the cell centres of $[0, 2)^2$ ([How it is
sampled](#how-it-is-sampled)). No solver is run and nothing is stored. The tests that check it
are in
[`tests/test_analytic_datasets.py`](https://github.com/khegazy/pde_metrics/blob/main/tests/test_analytic_datasets.py).
The configuration,
[`configs/dataset/noh.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/noh.yaml),
states nothing beyond the reader's defaults. The key variables, where each is set:

| Variable | Value | Where it is set |
|---|---|---|
| Solution | Equations (1) to (3): Sutherland's Table 9 at $\gamma = 5/3$, and this repository's construction for other values | `Noh.front` and `Noh.solution` in `fmeval/data/analytic.py` |
| Inflow speed | $u_0 = 1$, radially inward, unchanged ahead of the shock | reader option `speed` (default) |
| Initial density | $\rho_0 = 1$; ahead of the shock $\rho_0 (1 + u_0 t/r)$, Equation (2) | reader option `density` (default) |
| Pressure ahead of the shock | $10^{-6}$, Sutherland's approximation to zero | reader option `pressure` (default) |
| Ratio of specific heats | $\gamma = 5/3$; the reader refuses $\gamma \le 1$ | reader option `gamma` (default) |
| Shock speed | $D = (\gamma - 1) u_0 / 2 = 1/3$; the front is the circle $r = D t$ | `Noh.__init__` (`Noh.shock_speed`) and `Noh.front` |
| Post-shock state | at rest, $\rho_2 = 16$, $p_2 = 16/3$, Equation (3) | `Noh.__init__` (`Noh.post_shock`) |
| Domain, grid and axis | $[0, 2)^2$ on $128^2$ cells, the axis at the centre of the square | reader options `length` and `grid` (defaults); `polar` in `fmeval/data/analytic.py` |
| Boundaries | Neumann on both axes; the reader refuses a window in which the shock reaches the edge, at $t = 3$ with the defaults (our arithmetic) | `Noh.__init__` |
| Times | 4 frames from $t = 0.5$ to $t = 2$, evenly spaced; the shock grows from 11 to 43 cells in radius | reader options `n_frames`, `t_start` and `t_end` (defaults) |
| Cell value | the closed form at the cell centre, a point value, not a cell average | `ClosedFormTrajectory` (`centres`) and `Noh.solution` |
| Fields | density, velocity (its two components, radial) and pressure, each the closed form's own | `Noh.FIELDS`; `fields` in `configs/dataset/noh.yaml` |
| Analysis grid | the native grid, no remap | `analysis_grid.resolution` left at its default |
| Precision | float64 | NumPy in `Noh.solution` |

### Variations of this problem in the repository

| Configuration | What it is | Readable here |
|---|---|---|
| `noh` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/noh.yaml)) | Sutherland's (2010) case: $\gamma = 5/3$, inflow density 1 and speed 1, pressure $10^{-6}$ ahead of the shock, at the centre of $[0, 2)^2$ on $128^2$ cells, 4 frames from $t = 0.5$ to $t = 2$ | Yes, computed |

**Other cases are reader overrides:**

- `'+dataset.reader.candidate={time_offset:0.3}'`: the solution at $t + 0.3$, every point of
  the shock displaced outward by $0.3/3 = 0.1$ at every time, with the jump unchanged.
- `+dataset.reader.gamma=1.4`: the same construction at the detector's $\gamma$, shock speed
  0.2, post-shock density 36 and pressure 7.2.
- `+dataset.reader.t_start=0 +dataset.reader.n_frames=5`: adds the frame at $t = 0$, which
  holds no shock (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 2, need (d)).

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/noh_dynamics.webm"></video>

*The density of `noh`, the exact solution its reader computes: 100 frames from $t = 0$ to 2.97,
0.03 apart, every one drawn (a stride of 1), shown at 10 per second on one colour range shared by
every frame, $[1, 16]$, on the $128^2$ cells the metrics are tested on. The configuration evaluates 4 times between
$t = 0.5$ and 2; the video samples the same exact solution from the start, before the shock has
formed, to a front 63 cells in radius, just short of the edge of the domain, which it would
reach at $t = 3$, under the overrides `+dataset.reader.t_start=0`, `+dataset.reader.t_end=2.97`
and `+dataset.reader.n_frames=100`, by
`python -m fmeval.cards dynamics noh --video density --override +dataset.reader.t_start=0 --override +dataset.reader.t_end=2.97 --override +dataset.reader.n_frames=100`,
with the frames, the overrides and the colour range in
`docs/datasets/_generated/noh_dynamics.json`.* If the video does not play (Safari before
version 16, or Safari on iOS before 17.4), [download it](_generated/noh_dynamics.webm).

The front is the edge of the uniform disc at density 16, the gas at rest behind the shock. It
moves out at constant speed, 0.01 in radius (0.64 of a cell) between frames, and the disc's
colour never changes because the post-shock state is the same at every time. Around it is a
faint halo: the inflowing gas piling up as it converges, its density rising from close to 1 far
from the axis to 4 just ahead of the front (Equations (2) and (3); our arithmetic). At $t = 0$ the
gas is uniform. The front stays inside the four cells beside the axis until $t = 0.033$, when it
reaches their centres, so the second frame shows only the pile-up on those four cells and the
disc appears from the third. The density is shown because it carries both the front and the
non-uniform state ahead of it; the pressure takes only two values and would show the front
alone, and each velocity component changes sign across the centre and vanishes along one axis.

![Pressure at four times](_generated/noh_pressure.png)

*The pressure at the four evaluated times, the frames testing uses, on the $128^2$ cells the metrics are tested on: the shock moves out at constant speed and the post-shock pressure is the same at every time. Drawn by
`python -m fmeval.cards dynamics noh`, which also draws density and both velocity
components; the numbers behind each are in `docs/datasets/_generated/noh_*.json`.*

## Equations

Sutherland (2010), Sect. 6.1.6, Table 9, prints the exact solution in the plane at
$\gamma = 5/3$, inflow density $\rho_0 = 1$ and speed $u_0 = 1$:

$$
r < t/3:\ \rho = 16,\ u = 0,\ p = 16/3; \qquad
r > t/3:\ \rho = 1 + t/r,\ u_r = -1,\ p = 0. \tag{1}
$$

Liska and Wendroff (2003, Sect. 4.5) print the same values, with the shock speed $1/3$.

For any $\gamma$, $\rho_0$ and $u_0$ the reader uses the same construction (this repository's
derivation, which the tests check against the jump conditions and the continuity equation):

1. **Ahead of the shock.** The inflow feels no pressure, so it keeps its speed, and steady
   radial inflow at speed $u_0$ conserves mass only if

   $$
   \rho = \rho_0\left(1 + \frac{u_0 t}{r}\right). \tag{2}
   $$

2. **The shock.** A shock at $r = D t$ that brings the gas to rest balances the fluxes of
   mass, momentum and energy only if

   $$
   D = \frac{\gamma - 1}{2}\,u_0, \qquad
   \rho_2 = \rho_0\left(\frac{\gamma + 1}{\gamma - 1}\right)^2, \qquad
   p_2 = \rho_2 D u_0. \tag{3}
   $$

   At $\gamma = 5/3$, $\rho_0 = u_0 = 1$ these are $1/3$, $16$ and $16/3$, Equation (1).

The post-shock state is the same at every time, so the pressure jump the detector reads never
changes while the front grows.

## How it is sampled

- **Domain and grid.** The square $[0, 2)^2$ with the axis at its centre, on $128^2$ cells:
  the full plane of Sutherland's quarter domain $(0, 1)^2$, which he closes with reflecting
  walls on the axes. Every value is the solution at a cell centre.
- **Pressure ahead of the shock.** The exact solution has zero pressure there. Sutherland
  sets $10^{-6}$ "as an approximation to zero pressure" (Sect. 6.1.6; the value is also in his
  Table 10), and the detector needs a
  positive pressure (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 2), so the reader
  stores $10^{-6}$ ahead of the shock. No pressure is derived from the density.
- **Time window.** Four frames from $t = 0.5$ to $2$, Sutherland's end time: the shock grows
  from 11 to 43 cells in radius. The reader refuses a window in which it reaches the edge.

## Boundaries

Both axes are **Neumann** (zero-gradient). The exact solution at the edge of the domain is the
inflow itself, which a solver would impose as a time-dependent boundary condition (Sutherland's
Table 10, "special" boundaries); the reader needs no boundary to evaluate it, and the
degradations act on the field extended by its mirror image, as on
[the Sod shock tube](sod_shock_tube.md#boundaries).

## What the evaluation sees

- **The shock set is a closed ring.** The detector flags 124 cells at $t = 0.5$ and 484 at
  $t = 2$, every one within one cell of the front. Its threshold is fixed at $\gamma = 1.4$
  (a Mach-1.3 ratio of 1.805), not this gas's $5/3$, so on this field it corresponds to
  another Mach number; it fires all the same, since $p_2/p_0 = 5.3 \times 10^6$.
- **A displaced front is read at cell resolution.** Against the candidate at a later time the
  average surface distance is the radius change less about half a cell, and the Hausdorff
  distance the change plus up to half a cell, at every time (`tests/test_analytic_datasets.py`).
- **Costs and calibration** are in its log, `docs/datasets/logs/noh.md`.

## References

- Liska, R. and Wendroff, B. (2003). Comparison of several difference schemes on 1D and 2D test
  problems for the Euler equations. *SIAM Journal on Scientific Computing* 25(3), 995–1017.
  <https://doi.org/10.1137/S1064827502402120>. Sect. 4.5, as `dataset_specs/03` reads it, and
  read on 2026-11-30 in the copy at
  <https://www.math.umd.edu/~tadmor/centpack/publications/files/Liska-Wendroff_1-2D_comparison_tests_SISC2003-6-centpack.pdf>
  (the PDF's text extracted with Ghostscript): the abstract and Sect. 4.5.
- Noh, W. F. (1987). Errors for calculations of strong shocks using an artificial viscosity and
  an artificial heat flux. *Journal of Computational Physics* 72(1), 78–120.
  <https://doi.org/10.1016/0021-9991(87)90074-X>. Not opened: the publisher refused an automated
  reader on 2026-11-30; the volume, issue and pages were checked against the Crossref record.
- Sutherland, R. S. (2010). A new computational fluid dynamics code I: Fyris Alpha.
  *Astrophysics and Space Science* 327, 173–206. arXiv:1003.0724, read on ar5iv: Sect. 6.1.6,
  Tables 9 and 10. <https://doi.org/10.1007/s10509-010-0336-8>; read again on 2026-11-30 in the
  arXiv PDF (text extracted with Ghostscript): Sect. 6.1.6 with Tables 9 and 10.
- Timmes, F. X. Noh verification problem. <https://cococubed.com/research_pages/noh.shtml>,
  an undated page of his website cococubed.com, which names him as its contact and no other
  author, read on 2026-11-30: "Most hydrocode implementations produce anomalous
  'wall-heating' near the origin", with the cause and the density error near the origin.
