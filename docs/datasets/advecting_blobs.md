# Advecting Gaussian blobs

!!! note "Computed, not simulated"
    This dataset is a formula evaluated whenever a frame is read. It tests the machinery for
    time-dependent degradations and for metrics that read how a prediction evolves, not physics.
    It is not evidence about a flow. All three configurations of the reader, `advecting_blobs`,
    `feature_population` and `transport_pairs`, are registered as evidence, as analytic checks
    with known answers, under labels that say so.

## The problem

Three bumps of density on a uniform background, each carried at its own constant velocity
across a doubly periodic square. Each bump moves rigidly, so the field is the exact solution of
the advection equation, bump by bump. The velocities differ, so the bumps' positions relative to
one another change from frame to frame. That is the property the dataset exists for. Under one
fixed blur, MSE varies by 7.5% across the 21 frames with the default seed, and by 0.7% to 7.5%
over seeds 0 to 3. With a single bump, or one shared velocity, every frame would be a translated
copy of the first, and every frame would give the same error to round-off
(`tests/test_analytic_datasets.py`).

The page holds three configurations of one reader, `AdvectingBlobs`, each a closed form
evaluated on the fly. `advecting_blobs` is the moving blobs above. `feature_population` places
a list of bumps, vortices and pressure fronts at positions given in advance, in one static
frame ([The feature population](#the-feature-population)). `transport_pairs` pairs the blobs
with the same blobs pulled back through a known optimal map, so that the quadratic Wasserstein
distance between the two densities is known exactly in every frame ([Transport pairs with a
known distance](#transport-pairs-with-a-known-distance)). None of the three is a flow: they are
checks of the harness and of the metrics against answers known in closed form.

## What it tests

Every number these configurations ask a metric for is known before the metric runs: a
displacement, a count of features and the error each one carries, or a transport distance. So
they test whether a metric, a degradation and the harness around them compute what they claim,
not how a metric behaves on a flow. Each configuration's label in `evidence_datasets`
(`configs/cards/default.yaml`) begins "an analytic check" and ends "nothing about turbulence".

| Configuration | What metrics are tested on with it |
|---|---|
| `advecting_blobs` | **Time-dependent degradations.** A ladder entry of an ordinal, uncalibrated operator whose severity 0 is the identity may set `per_unit_time: true`. Its severity is then a rate, multiplied by the time elapsed since the trajectory's first frame: a translation becomes a wrong advection speed, a displacement growing linearly in time, and noise an error growing in time. On the first frame such an entry does nothing, and its rows there are flagged as no experiment. The `response_along_time` figure shows the result, one line per level against time. **The dynamics family.** The valid prediction time, the decorrelation time, the temporal autocorrelation and the invariant measure are recorded in [issue 094](https://github.com/khegazy/pde_metrics/blob/main/issues/094-dynamics-family-has-a-test-bed-but-no-rollout-input.md), which names this dataset as their test bed. **Candidates with a known error.** A wrong advection speed, a wrong diffusivity, persistence and an unrelated realisation, each scored at every step as a forecast is, against the exact error of eq. (2) for one bump ([Candidates with a known error](#candidates-with-a-known-error); build-order step 9; `dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, Sects. 3.1 and 3.4). **The default degradation ladder** on 21 frames that differ from one another, with every metric that runs on a periodic density (the log, "What part is evaluated") |
| `feature_population` | **Single-feature candidates with known answers** for the pointwise norms (`mse` and its siblings), the increment family (`increment_w1`), the persistence pair (`persistence_distance`) and the shock metrics (`shock_set_distance`, `shock_set_hausdorff`): one feature moved, rescaled, removed, added, flipped in sign or rotated while every other stays put ([Single-feature candidates](#single-feature-candidates); [Known answers asserted by the tests](#known-answers-asserted-by-the-tests); build-order step 12; `dataset_specs/06_feature_population_generator.md`, Sects. 1 and 3.5). **The double penalty**, the central failure of pointwise norms in this repository (`CLAUDE.md`, "Core problem framing"), in the form spec 06, Sect. 1 quotes from the catalog as "the double-penalty case in its purest form, which the global translations cannot produce": one bump moved scores worse under the mean squared error than the same bump removed once the move exceeds $1.665\,w$. Four named candidates, one per family of answers, are listed with their measured values in the log, section `feature_population`. **The default degradation ladder** on one static frame of density, velocity, vorticity and pressure |
| `transport_pairs` | **`wasserstein` against the exact distance** in every one of 21 frames, on a genuinely two-dimensional map (its Hessian has off-diagonal terms) to a target with three bumps, at a density ratio of about 25 (spec 07, Sect. 3.1, "What it tests"; build-order step 13). `h_minus_one`, a different distance, reads 1.28 to 1.30 times $W_2$ on this pair (the log, 2026-11-27 entry). Other pairs with an exact answer are overrides of the same configuration, among them one mode against a uniform density, where `wasserstein` and `h_minus_one` must agree exactly ([Transport pairs with a known distance](#transport-pairs-with-a-known-distance)). The planned sliced and Sinkhorn transport metrics (issues 048 and 067) are not built; the pairs are meant to check them when they are (spec 07, Sect. 1) |

## Why this is the right test

- **The right answer is known exactly.** Every field is a closed form at the cell centres, so a
  candidate's error is known before a metric runs: for a wrong speed, a displacement
  $(\mathbf{u}' - \mathbf{u}) t$ and the mean squared error of eq. (2); for a single-feature
  edit, one known term in one field; for a transport pair, the distance of eq. (7).
  `tests/test_analytic_datasets.py` asserts these through the pipeline, mostly to $10^{-12}$ or
  $10^{-10}$ and the transport distances to $10^{-5}$. A metric that disagrees with its known
  answer has found a fault in itself or in the harness, not in the reference.
- **Each blob is an exact solution, and its error is a pure displacement.** A Gaussian carried
  at constant velocity and widened by the heat kernel solves the advection–diffusion equation
  exactly ([Equations](#equations)). A wrong speed therefore moves a bump without changing its
  shape, by a distance that grows linearly in time: the double penalty unfolding along a
  trajectory (our reading). On the log's wrong-speed experiment the mean squared error is 0 at
  $t = 0$, rises to $2.26 \times 10^{-4}$, and returns to 0 at $t = 10$, when the wrong bump has
  gone once round the domain (the log, "What part is evaluated").
- **The frames differ from one another.** The blobs move at different velocities, so an error
  measured on them changes from frame to frame ([The problem](#the-problem)); one blob, or one
  velocity, would give the same error in every frame. That is what a time-dependent degradation
  or a dynamics metric needs from its test bed (issue 094).
- **Each feature is isolated, so each edit has one known effect.** In `feature_population`
  bumps, vortices and fronts live in different fields, and features of one field are 20 widths
  apart, where a Gaussian's tail is $e^{-50}$ of its peak, below the round-off of a field of
  order 1; at 12 widths the tails measurably broke the exact answers (the log, decision 14). Each
  Gaussian is 3.2 cells wide, so its integrals over the cell centres and its spectral
  Biot–Savart inversion are exact to round-off (the log, section `feature_population`). The
  fronts' pressure ratio, 2.5, is above the shock detector's threshold of 1.805, and a front's
  tanh profile is a closed form at any sub-cell position, so a moved front never rings (the log,
  decision 10).
- **The transport distance is known without solving a transport problem.** Saumier, Agueh and
  Khouider (2015, Theorem 2.1, which they attribute to Cordero-Erausquin) state that between two
  periodic densities on the unit square there is a convex $\Psi$ whose gradient pushes one onto
  the other, with $\nabla\Psi(\mathbf{x} + \mathbf{p}) = \nabla\Psi(\mathbf{x}) + \mathbf{p}$
  for every integer vector $\mathbf{p}$, unique and invertible; they note that this makes
  $\nabla\Psi = \mathbf{x} + \nabla u$ with $u$ periodic, and that $u$ satisfies eq. (6), their
  Eq. 4. The construction runs this backwards: choose $u$, compute $f$ from eq. (6), and the
  optimal map from $f$ to $g$ is $\mathbf{x} + \nabla u$, whose cost in their Eq. 3, divided by
  the mean of $f$, is eq. (7).
  That $\nabla u$ is also the shortest displacement on the torus, so that eq. (7) is the
  distance `wasserstein` reports, is spec 07's argument (Sect. 3.1) from McCann's (2001) theorem
  on unique optimal maps on a compact manifold with the cost $d^2/2$. The tests evaluate eq. (7)
  on a grid refined four times, and `wasserstein` matches it in every frame to within
  $7 \times 10^{-7}$ (the log, section `transport_pairs`).
- **Why a manufactured map and not a translation.** The obvious exact answer, $W_2 = \lvert s
  \rvert$ for a density translated by $s$, holds on the plane but is usually wrong on the torus:
  for a density positive almost everywhere the optimal periodic map has zero mean displacement
  over the domain, so it is not the translation and costs less (spec 07, Sect. 3.3, its author's
  derivation from McCann's theorem). The manufactured map gives an exact answer for a positive,
  multi-bump density on the torus, which a translation cannot.
- **It is cheap.** Nothing is stored. Every metric but `persistence_wasserstein`, on the default
  ladder, took 75 s for the 21 frames of `advecting_blobs`; the ladder and the four candidates of
  `feature_population` are projected at about two minutes, and the whole of `transport_pairs` took
  under 20 s (the log, each configuration's "What part is evaluated").

**Its limits.**

- **None of the three is evidence about a real flow.** The blobs are a passive density carried
  by velocities that nothing produces; the vortices neither strain nor merge, the pressure is
  not in balance with the velocity, and the fronts carry no Rankine–Hugoniot states
  ([The feature population](#the-feature-population)); a transport pair is a density and its
  image under a chosen map. A metric that passes here computes what it claims; whether it ranks
  predictions of a real flow sensibly is shown elsewhere.
- **Few, smooth, isolated features.** The north-star case of this repository is many small
  shocks embedded in compressible turbulence (`CLAUDE.md`, "Core problem framing"). Here the
  features are three bumps, or eleven features placed 20 widths apart, so a metric that matches
  features one to one is never confused by crowding, overlap or a background of turbulence (our
  reading). The `background` option adds a random field, but no configuration uses it.
- **Known answers, not samples.** The frames are deterministic: the 21 frames of
  `advecting_blobs` and `transport_pairs` are 21 known answers, and how many independent samples
  they hold was not measured; `feature_population` is one frame (the log).
- **Not every answer is pinned.** The mean squared error of eq. (2) is asserted for one bump; with
  several bumps the cross terms between bumps also enter, and no test covers them. Persistence
  and the unrelated realisation were run but have no closed-form test. Several of spec 06's
  answers, among them the ellipse's rotation and the circle's distances, are not pinned (the log,
  open points).
- **`persistence_wasserstein` stalls on `advecting_blobs`** under the default 21-frame selection,
  for reasons not found (the log, "What part is evaluated"); it did not stall on
  `transport_pairs`.
- **The transport solve has a reach.** From the uniform side `wasserstein` returns NaN from a
  one-mode amplitude between 0.94 and 0.965 ([Transport pairs with a known
  distance](#transport-pairs-with-a-known-distance)); on the configured pair it converged in every
  frame (the log, section `transport_pairs`).
- **Not built.** The upwind and Lax–Friedrichs scheme candidates, the mean and spread over many
  seeds, spec 06's time-dependent and background-sweep configurations, and spec 07's exact
  background-ratio sweep, Gaussian pairs and signed fields (the log, open points).

## How it was generated

**The closed forms.** All three configurations are computed on the fly by the reader
`AdvectingBlobs` (format `advecting_blobs`, a `ClosedFormTrajectory` in
[`fmeval/data/analytic.py`](https://github.com/khegazy/pde_metrics/blob/main/fmeval/data/analytic.py))
at the cell centres of the periodic unit square: eq. (1) for the blobs, eqs. (3) and (4) and the
tanh fronts for the feature population, and eq. (6) for a transport pair, all below. No solver is
run, nothing is stored, and the only random draw is the blobs' starting centres from `seed`. The
tests that check them are in
[`tests/test_analytic_datasets.py`](https://github.com/khegazy/pde_metrics/blob/main/tests/test_analytic_datasets.py).
The configurations are
[`configs/dataset/advecting_blobs.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/advecting_blobs.yaml),
which states nothing beyond the reader's defaults,
[`configs/dataset/feature_population.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/feature_population.yaml)
and
[`configs/dataset/transport_pairs.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/transport_pairs.yaml).
The key variables, where each is set:

| Variable | Value | Where it is set |
|---|---|---|
| Solution | Eq. (1) for `advecting_blobs`; eqs. (3) and (4) and the tanh front for `feature_population`; eq. (6), with the blobs of eq. (1) as $g$, for `transport_pairs` | `AdvectingBlobs.__init__` and `AdvectingBlobs.solution` in `fmeval/data/analytic.py` |
| Domain, grid and boundaries | $[0, 1)^2$, periodic on both axes with the minimum-image distance; $64^2$ cells (`advecting_blobs`, `transport_pairs`), $128^2$ (`feature_population`) | reader option `grid` (default) and `reader.grid` in `feature_population.yaml`; `boundary` in `AdvectingBlobs.__init__` |
| Window | 21 frames from $t = 0$ to $t = 10$, 0.5 apart (`advecting_blobs`, `transport_pairs`); one frame at $t = 0$ (`feature_population`) | reader options `n_frames`, `t_start`, `t_end` (defaults); `reader.n_frames` and `reader.t_end` in `feature_population.yaml` |
| Blobs: number and velocities | three, one per velocity: $(0.05, 0)$, $(0, 0.08)$ and $(-0.06, 0.04)$ domain lengths per unit time, so they travel between 0.5 and 0.8 of the domain over the window (`advecting_blobs`, `transport_pairs`) | reader option `velocities` (default) |
| Blobs: starting centres | drawn uniformly on the square from `seed` 0: $(0.637, 0.270)$, $(0.041, 0.017)$ and $(0.813, 0.913)$ (rounded; read from the reader) | reader option `seed` (default); `numpy.random.default_rng(seed)` in `AdvectingBlobs.__init__` |
| Blobs: width, height, diffusivity | $w = 0.06$; $a = 0.1$ (`advecting_blobs`) or $a = 3$ (`transport_pairs`); $\kappa = 0$ | reader options `width`, `amplitude`, `diffusivity` (defaults); `reader.amplitude` in `transport_pairs.yaml` |
| Feature population: kinds and placement | eleven features, all at rest: four bumps (density), four vortices (vorticity, with their velocity), three fronts (pressure); the Gaussians on cell centres 0.5 apart, at $(0.25390625, 0.25390625)$ and the three other corners of that square | `reader.kinds`, `reader.velocities` and `reader.centres` in `feature_population.yaml` |
| Feature population: Gaussians | width $w = 0.025$ (3.2 cells); bump heights 1, 0.8, 0.6 and 0.3 on the level 1; vortex peaks $+1$, $-1$, $-0.5$ and $+0.5$, net circulation 0 | `reader.width` and `reader.amplitude` in `feature_population.yaml` |
| Feature population: fronts | pressure jump 1.5 on the level 1; a circle of radius 0.1; an ellipse of radius 0.12 and aspect 0.5 (0.12 by 0.06) at 30°; a stripe along $y$ of half-width 0.03125 centred at $x = 0.75$, whose fronts lie on the cell faces $x = 92/128$ and $100/128$; thickness $\delta$ a quarter cell | `reader.width`, `reader.amplitude`, `reader.aspect`, `reader.orientation` and `reader.directions` in `feature_population.yaml`; `front_thickness` (default) |
| Feature population: background | none | reader option `background` (default) |
| Transport pair: potential | Saumier et al.'s (2015, Sect. 5.1) $u = (1/k)\cos(2\pi x)\sin(2\pi y)$ at $\lambda = (2\pi)^2/k = 0.45$, written as the two oblique modes $[1, 1, 0.45, \pi/2]$ and $[1, -1, -0.45, \pi/2]$ of eq. (5), so $\sum_j \lvert a_j \rvert = 0.9 < 1$; on the candidate, the blobs being the reference | `reader.candidate` in `transport_pairs.yaml` |
| Transport pair: exact distance | $W_2$ of eq. (7), from 0.0497 to 0.0515 across the 21 frames (recomputed on a $256^2$ grid for this page) | the reader's `displacement`; eq. (7) is evaluated in `tests/test_analytic_datasets.py` |
| Candidates | none configured in `advecting_blobs` and `feature_population`; their named candidates are overrides listed in each configuration's comments and below | reader option `candidate` |
| Fields | density (`advecting_blobs`, `transport_pairs`); density, velocity, vorticity and pressure (`feature_population`) | `fields` in each configuration; `AdvectingBlobs.FIELDS` |
| Cell value | the closed form at the cell centre, a point value | `ClosedFormTrajectory` and `AdvectingBlobs.solution` |
| Analysis grid | the native grid, no remap | `analysis_grid.resolution` left at its default |
| Precision | float64 | NumPy in `AdvectingBlobs.solution` |

### Variations of this problem in the repository

| Configuration | What it is | Readable here |
|---|---|---|
| `advecting_blobs` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/advecting_blobs.yaml)) | Three bumps of width 0.06 and height 0.1 on $64^2$ cells, 21 frames from $t = 0$ to $t = 10$, velocities $(0.05, 0)$, $(0, 0.08)$ and $(-0.06, 0.04)$ domain lengths per unit time, starting centres drawn from seed 0 | Yes, computed |
| `feature_population` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/feature_population.yaml)) | One static frame on $128^2$ cells: four density bumps of height 1, 0.8, 0.6 and 0.3, four vortices of peak vorticity $+1$, $-1$, $-0.5$ and $+0.5$ with their velocity, all of width 0.025 on cell centres 0.5 apart, and three pressure fronts of jump 1.5 (a circle of radius 0.1, an ellipse 0.12 by 0.06 at 30°, a straight stripe of half-width 0.03125), described below | Yes, computed |
| `transport_pairs` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/transport_pairs.yaml)) | The default blobs at height 3 against their density pulled back through Saumier's periodic potential, a pair whose quadratic Wasserstein distance is known exactly in each of the 21 frames (0.0497 to 0.0515), described below | Yes, computed |

The grid, window, velocities, width, height, diffusivity and seed are reader options, for
example `+dataset.reader.seed=1`. One bump per velocity. The diffusivity is zero by default.
The options of the feature population are listed in its section below.

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/advecting_blobs_dynamics.webm"></video>

*The density of `advecting_blobs`, the exact solution its reader computes: 101 frames from
$t = 0$ to 10, 0.1 apart, every one drawn (a stride of 1), shown at 10 per second on one colour
range shared by every frame, $[1, 1.153]$, on the $64^2$ grid the metrics are tested on (the configuration sets no
coarser analysis grid). The configuration evaluates 21 of these times, 0.5 apart; the video samples the same closed form at 101 under the override
`+dataset.reader.n_frames=101`, by
`python -m fmeval.cards dynamics advecting_blobs --video density --override +dataset.reader.n_frames=101`,
with the frames, the override and the colour range in
`docs/datasets/_generated/advecting_blobs_dynamics.json`.* If the video does not play (Safari
before version 16, or Safari on iOS before 17.4),
[download it](_generated/advecting_blobs_dynamics.webm).

The three bumps cross the periodic square at their three velocities, leaving through one edge
and coming back through the opposite one, and move between 0.005 and 0.008 of the domain (a
third to a half of a cell) from one frame of the video to the next. Their shapes never change,
since the diffusivity is zero; only their positions relative to one another do, which is the
property the dataset exists for. The top of the colour range, 1.153, is above a single bump's
peak of 1.1 because at the end of the window the first and third bumps come within 0.088 of
each other and their tails add (our measurement on the reader's frames).

The figure shows the density at five of the 21 tested times, frames 0, 5, 10, 15 and 20, on
shared colour limits, on the $64^2$ grid the metrics are tested on. It was drawn by `python -m fmeval.cards dynamics advecting_blobs`, and the numbers behind it are in the
JSON beside it under `docs/datasets/_generated/`.

![Density at five times](_generated/advecting_blobs_density.png)

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/transport_pairs_dynamics.webm"></video>

*The density of the deformed side of `transport_pairs`, the blobs at height 3 pulled back
through Saumier's potential by eq. (6), the exact closed form its reader computes: 101 frames
from $t = 0$ to 10, 0.1 apart, every one drawn (a stride of 1), shown at 10 per second on one
colour range shared by every frame, $[0.304, 8.30]$, on the $64^2$ grid the metrics are tested on. The configuration holds
this field as its candidate, which the video command cannot draw; under the overrides
`+dataset.reader.potential=[[1,1,0.45,1.5707963267948966],[1,-1,-0.45,1.5707963267948966]]` and
`'dataset.reader.candidate={potential:null}'` the reader's own frames become that candidate,
the same pair the other way round (equal to the configuration's candidate to the bit, checked
at three times), and `+dataset.reader.n_frames=101` samples it at 101 times where the
configuration evaluates 21, by
`python -m fmeval.cards dynamics transport_pairs --video density --override '+dataset.reader.potential=[[1,1,0.45,1.5707963267948966],[1,-1,-0.45,1.5707963267948966]]' --override 'dataset.reader.candidate={potential:null}' --override +dataset.reader.n_frames=101`,
with the frames, the overrides and the colour range in
`docs/datasets/_generated/transport_pairs_dynamics.json`.* If the video does not play,
[download it](_generated/transport_pairs_dynamics.webm).

The uniform background of the blobs becomes $\det(I + D^2 u)$, a fixed pattern of denser and
emptier patches that does not move. The three bumps move as in the first video, but each sits
where the map sends it, displaced by about $-\nabla u$ from its place in the reference, and grows,
shrinks, brightens or fades as it crosses the patches (our reading of eq. (6)). The other side
of the pair, the reference, is the plain blobs at height 3, which look like the first video on
another colour range, so it has no video of its own. The exact distance between the two sides
changes from frame to frame, from 0.0497 to 0.0515 across the evaluated frames, because the
bumps cross regions that the map moves by different amounts (our reading of eq. (7)).

`feature_population` has no video. It is one static frame: nothing in it moves, so a video
would show one picture. The figure below is that frame's pressure, which holds the three
fronts; it was drawn by `python -m fmeval.cards dynamics feature_population`, which also draws
the density, both velocity components and the vorticity of the same frame, each with the
numbers behind it in a JSON beside it under `docs/datasets/_generated/`. Its features are
listed under [How it was generated](#how-it-was-generated) and described under [The feature
population](#the-feature-population).

![Pressure of feature_population, one static frame](_generated/feature_population_pressure.png)

*The pressure of `feature_population`, the exact field its reader computes, in its one static
frame ($t = 0$), the one frame tested, on the $128^2$ grid the metrics are tested on, on the colour range $[1, 2.5]$: the circle of radius 0.1 at
the lower left, the ellipse 0.12 by 0.06 at 30° above it, and the stripe along $y$ at
$x = 0.75$, each a jump of 1.5 on the level 1.*

`transport_pairs` is the one configuration here that scores a second field against its frames by
default; `advecting_blobs` and `feature_population` do so only under a `candidate` override, and
have no still of this kind.

![The plain blobs beside the field pulled back through the map](_generated/transport_pairs_scored.png)

*`transport_pairs` at frame 20, $t = 10$, its last tested frame, on the stored $64^2$ grid the
metrics are tested on: the reference, the plain blobs of amplitude 3 (`reader.amplitude`), beside its candidate, the same
blobs pulled back through the configured potential, which the title calls the "prediction" (the
tool's name for whatever is scored against the reference), both on $[0.304, 8.06]$, the difference
reaching 4.48; drawn by `python -m fmeval.cards dynamics transport_pairs --scored density`, with
the numbers in `docs/datasets/_generated/transport_pairs_scored.json`.* The difference is largest
where a bump sits at a different place on the two sides, a pair of opposite sign for each, and
faint over the background, where the candidate's patches of $\det(I + D^2 u)$ lie (our reading of
the figure).

## Equations

On the unit square $[0, 1)^2$, with $N_b$ bumps of starting centre $\mathbf{c}_b$, velocity
$\mathbf{u}_b$, height $a$, width $w$ and diffusivity $\kappa$:

$$
\rho(\mathbf{x}, t) = 1 + a \frac{w^2}{s} \sum_{b=1}^{N_b}
\exp\!\left(-\frac{\lvert \mathbf{x} - \mathbf{c}_b - \mathbf{u}_b t \rvert^2}{2 s}\right),
\qquad s = w^2 + 2 \kappa t, \tag{1}
$$

where $\lvert \cdot \rvert$ is the periodic (minimum-image) distance. Each term satisfies
$\partial_t \rho_b + \mathbf{u}_b \cdot \nabla \rho_b = \kappa \nabla^2 \rho_b$ for its own
velocity: the heat kernel of variance $2\kappa t$ widens a Gaussian of variance $w^2$ to one of
variance $s$ and keeps its mass $2\pi a w^2$. The total is a sum of such solutions, not a
solution for one velocity field. At $w = 0.06$, a bump has fallen to $8.3 \times 10^{-16}$ of
its height half a domain away, so the minimum image leaves a seam of round-off size there.
Diffusion widens the seam with the bump, to $e^{-1/(8s)}$ of its height: $5 \times 10^{-15}$
at $s = 0.0038$.

### Candidates with a known error

The reader option `candidate` names parameters to change. The reader then supplies the same
bumps with those parameters, and `evaluate.py` scores them against its own frames at every
step as it scores a forecast: the rows are labelled `forecast` with their step and time since
the first frame, and of the ladder only the clean entry and the damage anchor `mean_field`
(the climatology reference) are run.

| Override | Candidate |
|---|---|
| `'+dataset.reader.candidate={velocities:[[0.07,0.0],[0.0,0.08],[-0.06,0.04]]}'` | A wrong advection speed for the first bump |
| `'+dataset.reader.candidate={diffusivity:1e-5}'` | A wrong diffusivity |
| `'+dataset.reader.candidate={velocities:[[0,0],[0,0],[0,0]]}'` | Persistence: the first frame at every step, when the window starts at $t = 0$ and $\kappa = 0$ |
| `'+dataset.reader.candidate={seed:1}'` | An unrelated realisation: bumps from other starting centres |

For one bump the mean squared error is closed-form. With $s_i$ and heights
$a_i = a w^2 / s_i$ for the truth and the candidate, and centres
$\boldsymbol\Delta = (\mathbf{u}' - \mathbf{u}) t$ apart (our derivation, from the integral of
a product of two Gaussians):

$$
\mathrm{MSE} = \pi a_1^2 s_1 + \pi a_2^2 s_2 - \frac{4 \pi a_1 a_2 s_1 s_2}{s_1 + s_2}
\exp\!\left(-\frac{\lvert \boldsymbol\Delta \rvert^2}{2 (s_1 + s_2)}\right). \tag{2}
$$

`tests/test_analytic_datasets.py` asserts eq. (2) through the pipeline for a wrong speed, a
wrong diffusivity and both, to $10^{-10}$ relative; the density's background of 1 limits the
round-off to about $2 \times 10^{-12}$.

## The feature population

The same reader places a list of features, each in its own field, so that the answer of a metric
to a change of one feature is known before the run
(specification 06 (`dataset_specs/06_feature_population_generator.md`),
Sect. 3). Each option is either one value shared by every feature or one value per velocity,
and the number of velocities is the number of features. With the defaults the reader is the
three blobs above, bit for bit (`tests/test_analytic_datasets.py`).

| Option | Meaning | Default |
|---|---|---|
| `kinds` | `bump` (added to density), `vortex` (added to vorticity; its velocity follows) or `front` (added to pressure) | `bump` |
| `centres` | The starting centre $\mathbf{c}_j$ of each feature | drawn from `seed` |
| `width`, `amplitude` | $w_j$ and $a_j$: a Gaussian's width and peak (signed for a vortex), a front's radius or half-width and pressure jump | 0.06, 0.1 |
| `aspect`, `orientation` | $\epsilon_j > 0$, the width along $y'$ over the width along $x'$, and the angle $\phi_j$ of $x'$ from the $x$ axis | 1, 0 |
| `directions` | For a front, coprime integers $(p, q)$ along which a straight stripe runs, or $(0, 0)$ for a closed curve | closed curves |
| `front_thickness` | $\delta$, in cells of the finer axis | 0.25 |
| `background` | `{rms: {density, vorticity, pressure}, slope, k_min, k_max}`: a static Gaussian random field added to the fields named | none |

With $(x', y')$ the minimum-image offset from the centre $\mathbf{c}_j + \mathbf{u}_j t$
rotated by $-\phi_j$, a bump or a vortex is the Gaussian

$$
g_j = a_j \frac{w_j^2 \epsilon_j}{\sqrt{s_1 s_2}}
\exp\!\left(-\frac{x'^2}{2 s_1} - \frac{y'^2}{2 s_2}\right),
\qquad s_1 = w_j^2 + 2\kappa t, \quad s_2 = (\epsilon_j w_j)^2 + 2\kappa t, \tag{3}
$$

which is eq. (1) when $\epsilon_j = 1$. A Gaussian vortex whose width grows as
$w^2 + 2\nu t$ is the Lamb–Oseen vortex (Gallay and Wayne 2005, *Commun. Math. Phys.* 255,
97–129, [doi:10.1007/s00220-004-1254-9](https://doi.org/10.1007/s00220-004-1254-9),
Eqs. (7)–(8), with the viscosity restored), so the diffusivity is then the viscosity. A torus
holds no net circulation, so the stored vorticity is the sum of the vortices minus its mean,
and the velocity is its periodic Biot–Savart inversion, computed spectrally:

$$
\nabla^2 \psi = -\omega, \qquad \mathbf{u} = (\partial_y \psi, -\partial_x \psi). \tag{4}
$$

A front adds $a_j \tfrac12[1 + \tanh(-\varphi_j / \delta)]$ to the pressure, where the level set
$\varphi_j$ is negative inside: $\sqrt{\epsilon_j}\,(\sqrt{x'^2 + (y'/\epsilon_j)^2} - w_j)$ for a
closed curve, the signed distance from a circle of radius $w_j$ when $\epsilon_j = 1$; and
$\lvert ((d + P/2) \bmod P) - P/2 \rvert - w_j$ for a stripe of half-width $w_j$, with $d$ the
offset along the stripe's unit normal and $P = 1/\sqrt{p^2 + q^2}$ the spacing of its periodic
images. Density and pressure sit on the level 1. Nothing here solves the Euler equations: the
vortices neither strain nor merge, the pressure is not in balance with the velocity, and the
fronts carry no Rankine–Hugoniot states. The diffusivity is refused with a front, whose tanh
profile it would not keep.

The background draws white noise from `seed` for each field it names, filters it with
`_apply_filter` (`degradations/_shared/filters.py`) so that the modes with
$k_{\min} \le \lvert\mathbf{k}\rvert \le k_{\max}$ (cycles per domain) have variance in proportion
to $\lvert\mathbf{k}\rvert^{-(\beta + 1)}$ and the rest none, and scales it to an expected rms of
`rms`. The field is exactly Gaussian, and its shell spectrum falls as $k^{-\beta}$ up to the
count of modes per shell. A density or pressure that the background makes non-positive is
refused when the frame is read.

### Single-feature candidates

A candidate changes one entry of a per-feature list, through the same `candidate` option as
above. On `feature_population`:

| Candidate | Override |
|---|---|
| Remove the weakest bump | `'+dataset.reader.candidate={amplitude:[1.0,0.8,0.6,0,1.0,-1.0,-0.5,0.5,1.5,1.5,1.5]}'` |
| Rescale one bump | the same with `0.8` replaced, for example by `0.88` |
| Flip one vortex's sign | the same with `-0.5` replaced by `0.5` |
| Move one feature | `centres` with one pair changed |
| Give one feature a wrong velocity | `velocities` with one pair changed |
| Rotate the ellipse, or turn the stripe | `orientation` or `directions` with one entry changed |
| Add a feature | the reference holds it at amplitude 0, which adds exactly nothing to any cell; the candidate gives it its height |

A candidate that moves, scales, blurs or adds noise to everything at once is a degradation
(`translate`, `gain`, ...), run on the ladder without a candidate.

### Known answers asserted by the tests

`tests/test_analytic_datasets.py` asserts each through the pipeline on non-square grids,
following specification 06 (`dataset_specs/06_feature_population_generator.md`),
Sect. 3.5, with features at least 20 widths apart so that their tails do not overlap above
round-off:

- **The double penalty.** A bump of height $a$ moved by $s$ costs
  $\mathrm{MSE} = 2\pi w^2 a^2 (1 - e^{-s^2/4w^2})$ and removing it costs $\pi w^2 a^2$, so the
  moved bump scores worse than no bump once $s > 2\sqrt{\ln 2}\, w = 1.665\, w$; to $10^{-12}$.
- **Persistence.** Removing a bump that is not the tallest, or adding one, changes the
  bottleneck distance by half its height; a whole-cell move changes nothing; to $10^{-12}$.
- **Increments.** `increment_w1` is exactly 0 for a whole-cell move of one bump and 0 to
  round-off ($10^{-15}$) for the sign flip of a vortex centred on a cell centre, whose MSE is
  $4\pi w^2 a^2 - 4\Gamma^2$ with $\Gamma = 2\pi w^2 \lvert a\rvert$; removing a bump gives its
  exact discrete value.
- **Shock sets.** A straight front moved by $s$ whole cells has `shock_set_distance`
  $(s - \tfrac12)\Delta x$ when it lies on cell faces and $s\,\Delta x$ when it passes through
  cell centres, and `shock_set_hausdorff` $s\,\Delta x$; to $10^{-12}$.
- **Vortices and background.** The harness's spectral curl of the velocity returns the stored
  vorticity to $10^{-12}$ of its peak, with zero mean and divergence; a background has no power
  outside its band, its rms within 10% of the requested one, and cancels from a pointwise error.

## Transport pairs with a known distance

The option `potential` turns the density into one side of a pair whose quadratic Wasserstein
distance is known before any transport metric runs
(specification 07 (`dataset_specs/07_transport_known_answer_pairs.md`), Sect. 3.1). It lists
modes $[m_x, m_y, a, \varphi]$ of a periodic potential (spec 07, Eq. 4),

$$
u(\mathbf{x}) = -\sum_j \frac{a_j}{\lvert\mathbf{k}_j\rvert^2}
\cos(\mathbf{k}_j \cdot \mathbf{x} + \varphi_j), \qquad
\mathbf{k}_j = 2\pi (m_{x,j}, m_{y,j}), \qquad \sum_j \lvert a_j \rvert < 1, \tag{5}
$$

with integers $m$, and the density $g$ of eq. (1) becomes the source density of the periodic
Monge–Ampère equation in the form of Saumier, Agueh and Khouider (2015, *IMA J. Appl. Math.*
80(1), 135–157, [doi:10.1093/imamat/hxt032](https://doi.org/10.1093/imamat/hxt032), Eq. 4):

$$
f(\mathbf{x}) = g\bigl(\mathbf{x} + \nabla u(\mathbf{x})\bigr)\,
\det\bigl(I + D^2 u(\mathbf{x})\bigr). \tag{6}
$$

$\nabla u$ and $D^2 u$ are evaluated in closed form, and each bump of $g$ exactly at the displaced
point. The bound on the $a_j$ keeps $I + D^2 u$ positive definite, so
$\mathbf{x} + \nabla u$ is the optimal map from $f$ to $g$ on the torus and its displacement is
the shortest one (spec 07, Sect. 3.1, its author's argument from McCann's and
Cordero-Erausquin's theorems). The distance is then (Saumier et al., Eq. 3)

$$
W_2(f, g)^2 = \frac{\langle f\, \lvert \nabla u \rvert^2 \rangle}{\langle f \rangle}, \tag{7}
$$

with $\langle\cdot\rangle$ the mean over the domain; the reader exposes $\nabla u$ at the cell
centres as `displacement`, and the tests evaluate eq. (7) on a grid refined four times. Only the
density is mapped; a density `background`, which has no closed form at the displaced points, is
refused with a potential. The other side of the pair is the `candidate`
`{potential: null}`, or, the other way round, a plain reference with a `potential` candidate,
which is how `transport_pairs` is set up. Two special cases, with height 0 so that $g = 1$:

- **One mode** gives $f = 1 + a\cos(\mathbf{k}\cdot\mathbf{x} + \varphi)$ and (spec 07, Eq. 5)

  $$
  W_2 = \frac{a}{\sqrt 2\, \lvert\mathbf{k}\rvert} = \lVert f - 1 \rVert_{\dot H^{-1}}, \tag{8}
  $$

  for every lattice wavevector, so `wasserstein` and `h_minus_one` agree exactly at every
  amplitude, up to a density ratio of $(1 + a)/(1 - a)$.
- **Two axis modes** make $D^2 u$ diagonal and $f = p(x)\,q(y)$ a product of one-mode
  profiles. Against another product (spec 07, Eq. 8, its author's derivation),

  $$
  W_2^2(p \otimes q,\; p' \otimes q') = W_2^2(p, p') + W_2^2(q, q'), \tag{9}
  $$

  each term a distance on the circle, which `circle_w2` in `tests/analytic_fields.py` computes
  exactly (Delon, Salomon and Sobolevski 2010, *SIAM J. Appl. Math.* 70(7), 2239–2258,
  [doi:10.1137/090772708](https://doi.org/10.1137/090772708), Eq. 14, integrated piece by piece).
  A translation is the existing `translate` degradation: a product moved along one axis is at
  that axis's circle distance, below the shift on the torus.

| Pair | Overrides |
|---|---|
| Saumier's map from the blobs at height 3 (the configuration) | `dataset=transport_pairs` |
| One mode against the uniform density, eq. (8) | `dataset=transport_pairs dataset.reader.amplitude=0 'dataset.reader.candidate={potential:[[2,1,0.3,0.4]]}' +dataset.reader.n_frames=1` |
| The same from the deformed side | as above with `'+dataset.reader.potential=[[2,1,0.3,0.4]]'` and `'dataset.reader.candidate={potential:null}'` |
| A product pair, eq. (9) | `dataset=transport_pairs dataset.reader.amplitude=0 '+dataset.reader.potential=[[1,0,0.5,0],[0,2,0.3,1]]' 'dataset.reader.candidate={potential:[[1,0,0.2,2],[0,1,0.4,0]]}' +dataset.reader.n_frames=1` |

### Known answers asserted by the tests

`tests/test_analytic_datasets.py`, through the pipeline on non-square grids:

- **One mode, eq. (8).** From the deformed side `wasserstein` and `h_minus_one` equal
  $a/(\sqrt2\lvert\mathbf{k}\rvert)$ to $10^{-12}$ along an axis and obliquely, up to $a = 0.998$
  (density ratio 999); the solve is one Laplacian step. From the uniform side the solve iterates:
  within $10^{-5}$ at $a = 0.3$ on $64 \times 48$, and at least ten times closer on
  $128 \times 96$ (measured 15 to 16 times).
- **Saumier's example**, $u = (1/k)\cos(2\pi x)\sin(2\pi y)$ at $\lambda = (2\pi)^2/k = 0.45$:
  with $g = 1$ eq. (7) equals $\lambda/(2\sqrt2\,\pi)$ (spec 07, Eq. 6) to $10^{-14}$ and the
  metric matches it to $10^{-12}$; with the three moving blobs at height 3 (density ratio 25) the
  distance changes from frame to frame and the metric matches eq. (7) to $10^{-5}$ both ways
  round.
- **A product pair, eq. (9)**, to $10^{-5}$ both ways round.
- **Translations.** A translated product is at its circle distance to $10^{-5}$; the translated
  blobs, which have no closed form, lie strictly inside the certified bracket of spec 07,
  Sect. 3.3: above the circle distance of their x-marginals and below the shift.

Where the solve stops: from the uniform side it returns NaN, with its warning, from a one-mode
amplitude between 0.94 and 0.965 (density ratio 32 to 56), on four grids and two wavevectors,
and not monotonically in between, so no test pins the threshold
([the log](logs/advecting_blobs.md) has the scan).

## Boundaries

Both axes are periodic.

## References

- Delon, J., Salomon, J. and Sobolevski, A. (2010). Fast transport optimization for Monge costs
  on the circle. *SIAM Journal on Applied Mathematics* 70(7), 2239–2258.
  <https://doi.org/10.1137/090772708>; arXiv:0902.3527, read on 2026-11-30 in the arXiv HTML of
  version 3: Sect. 5, Definition 17, Eq. 14, the average cost per period of the shifted plan,
  as `circle_w2` integrates it.
- Gallay, T. and Wayne, C. E. (2005). Global stability of vortex solutions of the
  two-dimensional Navier–Stokes equation. *Communications in Mathematical Physics* 255, 97–129.
  <https://doi.org/10.1007/s00220-004-1254-9>; arXiv:math/0402449, read on 2026-11-30 on ar5iv:
  Sect. 1, Eqs. (7) and (8), the Oseen vortex, with the kinematic viscosity "rescaled to 1".
- McCann, R. J. (2001). Polar factorization of maps on Riemannian manifolds. *Geometric and
  Functional Analysis* 11(3), 589–608. <https://doi.org/10.1007/PL00001679>. Read on 2026-11-30
  in the preprint, MiS Leipzig Preprint 41/1999
  (<https://files-www.mis.mpg.de/mpi-typo3/preprints/1999/preprint1999_41.pdf>, text extracted
  with Ghostscript): the theorems "Unique Optimal Maps" and "Existence and Characterization of
  Optimal Maps", on a connected compact manifold without boundary with the cost $d^2/2$, whose
  numbers the extraction lost, and the remark that Cordero-Erausquin solved the problem on the
  flat torus independently. The step from these theorems to the torus maps here is spec 07's
  argument, not McCann's.
- Saumier, L.-P., Agueh, M. and Khouider, B. (2015). An efficient numerical algorithm for the L2
  optimal transport problem with periodic densities. *IMA Journal of Applied Mathematics* 80(1),
  135–157. <https://doi.org/10.1093/imamat/hxt032>; arXiv:1009.6039, read on 2026-11-30 in the
  arXiv PDF of version 2 (text extracted with Ghostscript), whose title ends "with Applications
  to Image processing": Sect. 2, Eq. 3 (the transport problem between periodic densities) and
  Theorem 2.1 (Cordero-Erausquin's periodic optimal map) with the remark after it; Sect. 3.1,
  Eq. 4 (the Monge–Ampère equation in $u$); Sect. 5.1 (the potential
  $u = (1/k)\cos(2\pi\gamma x_1)\sin(2\pi\gamma x_2)$). Numbers as in the arXiv version, not
  checked against the journal's.
