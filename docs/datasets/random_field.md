# Periodic random fields with known statistics

!!! note "Computed, not simulated"
    This dataset is a formula and a seed, evaluated whenever a frame is read. Its increment
    statistics are known before any metric runs, so it checks the spectral, increment and tail
    metrics against exact answers. It has no energy cascade, no flux and no coherent
    structures, so it is not evidence about a flow. It is registered as evidence as a
    known-statistics null (`evidence_datasets` in `configs/cards/default.yaml`), a label every
    metric page citing it quotes.

## The problem

No flow in the repository has a known increment law (an increment is the difference of a field
between two points a fixed separation apart): the NeurDE flows decay, or, in the forced run of
[forced stationary two-dimensional turbulence](forced_turbulence_2d.md), are known only through
scaling laws, and the other closed forms are single features whose increments are degenerate.
A periodic Gaussian random field drawn from a prescribed spectrum has Gaussian increments whose
variance is known exactly at every separation, on the grid itself. Its increment flatness (the
fourth moment of the increments over the square of the second) is therefore exactly 3, its
Hill estimate (an estimator of the tail index) at a fixed order has a population value, and the
1-Wasserstein distance between the increments of two such fields is closed-form. Three
non-Gaussian families built from the same draw keep exact answers while moving the flatness and
the tail. The construction and every answer are derived in
`dataset_specs/09_random_fields_known_statistics.md`; the tests in
`tests/test_analytic_datasets.py` assert them through the evaluation pipeline.

These fields are a null with known statistics, not a flow. The point of the dataset is that the
number a metric should report on it is known exactly, or in closed form, before the metric runs,
so the metric's estimator can be checked against that number rather than only watched as it
moves under damage. There is one configuration, `random_field`, the Gaussian null; the other
families are reader options on it, listed under [How it was generated](#how-it-was-generated).

## What it tests

Whether the spectral, increment and tail metrics compute the statistic they claim. Before this
dataset existed those metrics could show only that their numbers move under damage, because no
dataset had a known increment law (the log, "What the dataset is for"; spec 09, Sect. 1). Each
row below names a statistic, the metric that reads it, and where its known value comes from;
"asserted" means `tests/test_analytic_datasets.py` checks the metric against it through the
pipeline, with the tolerances under [What the tests assert](#what-the-tests-assert).

| Known statistic | Metric checked | Family | Known value, and its status |
|---|---|---|---|
| Expected shell spectrum | the spectrum itself; `spectrum_l2` | every family | the shape of Eq. (2) below (spec 09, Sect. 3.2). The shape is asserted; the floor of `spectrum_l2` between two independent draws is derived in spec 09, Sect. 3.2, and not asserted |
| Increment variance $S_2$ at every separation, along each axis | `mse` under a whole-cell translation, whose expected value is $S_2$ (spec 09, Sect. 3.8) | Gaussian, isotropic and anisotropic | spec 09, Eq. 3, a discrete sum on the grid; asserted |
| Gaussian increment distribution | `increment_flatness` (flatness 3), `increment_w1` (the distance between two Gaussian fields), `energy_distance` | Gaussian | flatness 3 and $\lvert\sigma_1 - \sigma_2\rvert\sqrt{2/\pi}$ asserted; the energy distance of spec 09, Eq. 6, derived and not asserted |
| Flatness away from 3, at every separation | `increment_flatness` and its curve over separations | Hermite, log-normal, multifractal | 9 at every separation; the finite sums of spec 09, Eqs. 9 and 11; asserted as frame averages |
| Tail of the increment distribution | `tail_index` | Gaussian; Pareto spikes | the Hill population value 0.0928 at $k = 256$ on $256^2$; $1/\alpha$ with spikes of index $\alpha$; asserted |
| Frequency of exceedances above a threshold | `tail_exceedance` | Gaussian; Pareto spikes | derived in spec 09, Sects. 3.2 and 3.7; not asserted |
| Known anisotropy | `mse` under translation along each axis | anisotropic | correlation lengths in the ratio 4 along $x$ and $y$; $S_2$ per axis asserted |
| Correlation in time | `mse` against the persistence candidate | stationary in time | each mode's correlation $a_{\mathbf k}^n$ at a lag of $n$ frames, Eq. (3); asserted |
| Blind axes of the degradation ladder | `increment_flatness` on every severity level | Gaussian | a linear, shift-invariant degradation keeps a Gaussian field Gaussian, so the flatness stays 3 on every level of the default ladder's linear operators (spec 09, Sect. 3.8); asserted |

The dataset is also the reference that several planned experiments and degradations wait for:
the tail, phase-randomisation, anisotropic-blur and correlated-noise entries of
`FUTURE_EXPERIMENTS_CATALOG.md` (G2, G3, G5, G10) and the degradations X1, X2, X4 and X6 that
would implement them, none of them built (the log, "What the dataset is for"). Issues 036 and 037
(an exact flatness target and an exact independent realisation for `increment_flatness`), 128
(separations in units of a known correlation length) and 132 (the spread of the Hill estimate
over many realisations) are served by it too (spec 09, header and Sect. 8).

## Why this is the right test

- **The answer is known before the metric runs, on the grid itself.** Every Gaussian frame is a
  linear filter of Gaussian white noise, so it is exactly Gaussian, and its covariance is one
  inverse transform of $T^2$, Eq. (1), with no continuum approximation (spec 09, Eqs. 1–3). The
  increment variance at every separation, and so every statistic of a Gaussian increment, is
  known to round-off. A metric that disagrees with its known value beyond its sampling error has
  found a fault in its own estimator or in the harness, not in the reference.
- **The Gaussian answers follow from that in one step each.** The flatness of a Gaussian is 3.
  On the line the 1-Wasserstein distance is the $L^1$ distance between the two quantile functions
  (Peyré and Cuturi 2019, Remark 2.30, Eq. 2.36); a Gaussian increment of standard deviation
  $\sigma$ has quantile function $\sigma\Phi^{-1}$, with $\Phi$ the standard normal distribution
  function, so two of them are $\lvert\sigma_1 - \sigma_2\rvert\,\mathbb E\lvert Z\rvert =
  \lvert\sigma_1 - \sigma_2\rvert\sqrt{2/\pi}$ apart, $Z$ a standard normal (spec 09, Eq. 5, its
  author's derivation). The Hill estimate at a fixed order converges to the population value
  $\mathbb E[\ln(X/u_p) \mid X > u_p]$ for $X = \lvert Z\rvert$ and $u_p$ its upper $p = k/n$
  quantile, which does not depend on the spectrum or the variance because the estimate is
  scale-free (spec 09, Sect. 3.2); at $k = 256$ of $n = 65\,536$ increments it is 0.0928 (spec 09,
  by quadrature; we recomputed it by quadrature for this page as 0.09279).
- **The non-Gaussian families move the flatness and the tail and keep exact answers.** For
  $h = g^2 - 1$ with $g$ of unit variance, an increment is $(a - b)(a + b)$ with $a$ and $b$ the
  two values; $a - b$ and $a + b$ are uncorrelated normals, hence independent, so the increment
  is a product of two independent normals and its flatness is $3 \times 3 = 9$ at every
  separation, whatever the spectrum (spec 09, Eq. 8, its author's derivation). The log-normal
  density's increment moments follow from the moment generating function of a bivariate normal
  (spec 09, Eq. 9). The multifractal velocity is the construction of Lakhal, Ponson, Benzaquen
  and Bouchaud (2025, Eqs. 1–4), whose structure-function exponents are
  $\zeta_q = qH - \tfrac{\lambda}{2}q(q - 2)$ (their Eq. 4), after the multifractal random walk
  of Bacry, Delour and Muzy (2001, Eqs. 7–10, with $\zeta_q$ in their Eq. 13); on a $256^2$ grid
  there is no scaling range long enough for that law, so the target is the exact finite sum of
  spec 09, Eq. 11, not the power law (spec 09, Sect. 3.6). With Pareto spikes the largest
  increments are spike increments, and for a pure Pareto sample of extreme-value index
  $\gamma = 1/\alpha$ the Hill estimate times $k/\gamma$ follows a gamma law of shape $k$ and
  scale 1 (Boucheron and Thomas 2015, Remark 3.4), so its mean is $1/\alpha$ at every order $k$;
  the spike count and floor that make the largest increments spike increments are spec 09's,
  Sect. 3.7, measured there.
- **The frames are independent samples, so the sampling error is known too.** With `tau` 0 each
  frame is a fresh draw: `derive_rng(seed, "random_field", frame, field)` seeds every frame and
  field separately. The tests therefore state their tolerances in exact standard errors of a
  12-frame or 48-frame mean. Across the configuration's 12 frames the correlation between
  successive density frames ranged from $-0.07$ to $0.13$, root mean square 0.058, against a
  spread of 0.049 expected between two independent draws of this spectrum (our computation on
  the reader's frames and transfer function).
- **A pair with the same spectrum and different increments, the reverse of the canary.** The
  repository's canary for phase-blind metrics is the `gaussian_impostor` degradation: it keeps
  the Fourier amplitudes of a reference frame and replaces their phases with those of white
  noise, so its result has the reference's spectrum and none of its phase organisation, and any
  metric that scores it near the reference sees only second-order statistics (`CLAUDE.md`,
  "Evaluation protocol"; `degradations/gaussian_impostor/degradation.py`). This dataset is not
  that degradation. It is a reference in its own right, drawn with random amplitudes and random
  phases from a prescribed expected spectrum, and so exactly Gaussian, where the impostor of a
  flow is Gaussian only asymptotically (spec 09, Sect. 3.1). Applied to a scalar field of this
  dataset, the impostor changes the field but no single-field statistic, because a Gaussian
  field's phases are already uniform and independent of its amplitudes (spec 09, Sect. 3.8, its
  author's derivation; measured flatness 2.996 ± 0.011 there). A Gaussian and a multifractal
  field from the same transfer function share their expected spectrum but not their increment
  statistics (spec 09, Sect. 3.6), so a metric that tells them apart reads more than the
  spectrum.
- **It is cheap.** Nothing is stored, and 12 frames of the full panel without the two
  persistence metrics are projected at about 25 min (the log, "What part is evaluated").

**Its limits.**

- **It is not a flow, and says nothing about how a metric reads one.** A random field has no
  dynamics: the configuration's frames are independent draws, and in the stationary family each
  Fourier mode relaxes on its own with nothing carried from place to place. It has no coherent
  structures, no shocks and no phase organisation, and its odd increment moments vanish for the
  Gaussian and multifractal families, so there is no energy flux and no third-order structure
  function; `spectral_energy_flux` reads zero in expectation and serves only as a null (spec 09,
  Sect. 3.9). A metric that passes here computes its statistic correctly; whether it ranks
  predictions of a real flow sensibly is shown on the flows.
- **The power law is a guide, not the target.** For a continuum spectrum $E(k) \propto
  k^{-\beta}$ with $1 < \beta < 3$, the second-order structure function scales as
  $r^{\beta - 1}$ (Bishop, Oughton, Parashar and Perrott 2026, Sect. I; spec 09, Sect. 3.2,
  derives the same), which is $r^{2/3}$ for $\beta = 5/3$. On this configuration's band of
  $4 \le \lvert\mathbf k\rvert \le 120$ with the break at 32 there is no such range: the local
  log-slope of the density's $S_2$ is 1.56 between 1 and 2 cells, 0.94 between 4 and 8, 0.64
  between 8 and 16, and negative between 32 and 64 cells, where the band's lower edge makes the
  covariance oscillate (our computation from spec 09, Eq. 3, on the reader's transfer
  function). The tests compare with the discrete sums, never with a power law.
- **The heavy-tailed targets are frame averages.** A per-frame flatness of a heavy-tailed field
  on few independent areas is noisy and biased low (spec 09 measured 8.84 to 8.56 per frame
  against 9 for the Hermite field, Sect. 3.5), so the Hermite, log-normal and multifractal
  answers are checked as 48-frame means within 8% to 12%, and the Pareto tail index as a 24-frame
  mean within 7%.
- **Only the Gaussian null is registered.** The other families are overrides of this
  configuration; to be cited as evidence each would need its own configuration and label (the
  log, decision 8 and open point 1).
- **Not every derived answer is pinned.** The energy distance of spec 09, Eq. 6, the
  `tail_exceedance` bias with spikes and the expected `spectrum_l2` floor between two draws are
  derived but not asserted (the log, open point 2).
- **The analysis grid must be the native grid.** Block-averaging onto a coarser analysis grid
  is a further linear filter, which would change every target (spec 09, Sect. 3.9). The
  configuration evaluates on its own $256^2$ grid.
- **`persistence_wasserstein` costs more than 30 min per frame here**, so the full panel takes
  more than 6 h on 12 frames (the log, open point 5).

## How it was generated

**The closed form.** Nothing is simulated or stored. The reader `RandomField` (format
`random_field`, a `ClosedFormTrajectory` in
[`fmeval/data/analytic.py`](https://github.com/khegazy/pde_metrics/blob/main/fmeval/data/analytic.py))
computes every frame when it is read: it draws unit white noise from the seed, filters it by
the transfer function of `band_transfer` through `_apply_filter`
(`degradations/_shared/filters.py`), and builds the fields by Eqs. (1) and (2) and the list under
[Equations](#equations); the velocity is the vorticity's periodic Biot–Savart inversion,
`biot_savart` in the same module. The tests that check it are in
[`tests/test_analytic_datasets.py`](https://github.com/khegazy/pde_metrics/blob/main/tests/test_analytic_datasets.py),
and the closed-form targets they compare with in
[`tests/analytic_fields.py`](https://github.com/khegazy/pde_metrics/blob/main/tests/analytic_fields.py).
The configuration is
[`configs/dataset/random_field.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/random_field.yaml).
The key variables, where each is set:

| Variable | Value | Where it is set |
|---|---|---|
| Construction | white noise filtered by $T$, Eq. (1); density $1 + \sigma g$; vorticity filtered by $2\pi\lvert\mathbf k\rvert T$, velocity its Biot–Savart inversion | `band_transfer`, `biot_savart` and `RandomField.solution` in `fmeval/data/analytic.py` |
| Domain, grid and boundaries | the unit square, $256^2$ cells, periodic on both axes | reader option `grid` (default); `boundary` in `RandomField.__init__` |
| Frames | 12, at $t = 0, 1, \dots, 11$; each an independent draw, since `tau` is 0 | `reader.n_frames` and `reader.t_end` in the configuration; reader option `tau` (default) |
| Spectrum | shell spectrum of density and velocity falling as $k^{-5/3}$ below $k_b = 32$ and $k^{-3}$ above, with the smooth break of Eq. (2) | `reader.slopes` and `reader.k_break` in the configuration |
| Band | $4 \le \lvert\mathbf k\rvert \le 120$ cycles per domain, no power at $\mathbf k = 0$ or on a Nyquist line | reader options `k_min` and `k_max` (defaults) |
| Anisotropy | $a = 1$, isotropic | reader option `anisotropy` (default) |
| Density | $1 + \sigma g$ with $\sigma = 0.05$, Gaussian (`transform: none`), no spikes | reader options `density_sigma`, `transform` and `spikes` (defaults) |
| Velocity | Gaussian, root mean square 0.1 per component in expectation, zero divergence; $\lambda = 0$ | reader options `velocity_rms` and `multifractal_lambda` (defaults) |
| Seed | 0; every frame and field from `derive_rng(seed, "random_field", frame, field)`; another draw of the null is `+dataset.reader.seed=<n>` | reader option `seed` (default); `RandomField._noise` |
| Fields | density, velocity, vorticity; no pressure | `fields` in the configuration; `RandomField.FIELDS` |
| Analysis grid | the native $256^2$ grid, no remap | `analysis_resolution` not set in the configuration |
| Precision | float64 | NumPy in `RandomField.solution` |

### Configurations

| Configuration | What it is | Readable here |
|---|---|---|
| `random_field` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/random_field.yaml)) | Gaussian density, velocity and vorticity on $256^2$ cells, 12 independent frames, shell spectrum (of density and velocity) $k^{-5/3}$ below $k = 32$ and $k^{-3}$ above, on the band $4 \le \lvert k \rvert \le 120$ | Yes, computed |

The other families are reader options on the same configuration. Each override line is
appended after `dataset=random_field`; the middle column is what it sets.

| Family | What it sets | Override |
|---|---|---|
| Stationary in time (Ornstein–Uhlenbeck modes) | correlation time 8 frames at $k_{\min}$, falling as $\lvert\mathbf k\rvert^{-2/3}$ (the default `tau_exponent`), 201 frames one unit apart; spectrum as configured | `+dataset.reader.tau=8 dataset.reader.n_frames=201 dataset.reader.t_end=200` |
| Anisotropic (Matérn, length 8 cells, ratio 4) | Matérn spectrum of smoothness $\nu = 1$ (slopes $-1$ and $2\nu + 1 = 3$) and length $\rho = 8$ cells ($k_b = 256\sqrt{2\nu}/(2\pi\rho) = 7.2$), band from $k = 1$, stretch $a = 2$, so correlation lengths in the ratio $a^2 = 4$ | `dataset.reader.slopes=[-1,3] dataset.reader.k_break=7.2 +dataset.reader.k_min=1 +dataset.reader.anisotropy=2` |
| Intermittent (log-normal density, multifractal velocity) | Matérn, $\nu = 1$, $\rho = 4$ cells ($k_b = 14.4$), band from $k = 1$; density $\exp(\sigma g - \sigma^2/2)$ with $\sigma = 0.5$; velocity and vorticity multifractal with $\lambda = 0.05$; 48 frames | `dataset.reader.slopes=[-1,3] dataset.reader.k_break=14.4 +dataset.reader.k_min=1 +dataset.reader.transform=exp +dataset.reader.density_sigma=0.5 +dataset.reader.multifractal_lambda=0.05 dataset.reader.n_frames=48 dataset.reader.t_end=47` |
| Flatness exactly 9 | density $1 + \sigma(g^2 - 1)$ with $\sigma = 0.3$; spectrum as configured; 48 frames | `+dataset.reader.transform=hermite2 +dataset.reader.density_sigma=0.3 dataset.reader.n_frames=48 dataset.reader.t_end=47` |
| Pareto spikes of index 2 on density | $1/128 = 2/\sqrt{M}$ of the density cells raised by 0.3 times a Pareto variable of index $\alpha = 2$; 24 frames | `'+dataset.reader.spikes={fraction:0.0078125,alpha:2,floor:0.3}' dataset.reader.n_frames=24 dataset.reader.t_end=23` |

A candidate with a known error is the reader option `candidate`, scored against the reader's
frames as a forecast is: `'+dataset.reader.candidate={seed:1,density_sigma:0.075}'` is an
independent realisation at 1.5 times the density amplitude, and with `tau` set,
`'+dataset.reader.candidate={tau:inf}'` repeats the first frame (persistence).

**What part is evaluated.** Each frame is an independent draw, so each is an independent sample.
The configuration keeps 12 frames on $256^2$, the grid of every NeurDE analysis and of the
registered `tail_index` order; the intermittent and Pareto families need more frames, because
their answers are frame averages of heavy-tailed statistics, and their override lines say how
many. NeurDE ([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named
kinet; the configuration names, the reader `kinet_raw` and the data paths keep the old name. The
measured costs and the reasons are in the configuration's comments.

## The dynamics

There is no video, because these fields have no dynamics. The configuration's 12 frames are
independent draws, each from its own seed, labelled $t = 0, 1, \dots, 11$ only because every
dataset in the repository is read as a sequence of frames. Played one after another they would
be a sequence of unrelated samples, which five of them side by side show as well.

![Density of five independent draws](_generated/random_field_density.png)

*The density of `random_field`, the reader's computed frames 0, 2, 5, 8 and 11: five
independent draws of the same Gaussian field, on one colour range shared by all five,
$[0.79, 1.19]$, on the stored $256^2$ grid the metrics are tested on; all 12 frames are tested. The figure's title says "times" and its panels say
"t = ...", because the drawing tool labels every dataset that way; here the label is the frame
index, and no frame follows from another. Drawn by
`python -m fmeval.cards dynamics random_field`, which draws the two velocity components and the
vorticity in figures of their own; the numbers behind each figure are in
`docs/datasets/_generated/random_field_*.json`.*

The draws differ in where their patches of high and low density lie, and are alike in
everything statistical: each has mean 1 and a standard deviation between 0.046 and 0.054 over the
12 frames, against the configured $\sigma = 0.05$ (our measurement on the reader's frames). The
velocity components look like the density, with each component's patches stretched along its
own direction; the vorticity, whose shell spectrum rises with $k$ up to the break, looks like
fine-grained noise at this scale (our reading of the figures).

## Equations

On the unit square with $M$ cells, every frame filters unit white noise $w$ by a transfer
function $T$:

$$
g = \mathcal{F}^{-1}\left[T_{\mathbf k}\, \mathcal{F}[w]_{\mathbf k}\right], \qquad
C(\mathbf r) = \mathbb{E}[g(\mathbf x)\, g(\mathbf x + \mathbf r)] = \mathcal{F}^{-1}\left[T^2\right](\mathbf r). \tag{1}
$$

The field is exactly Gaussian, being linear in $w$, and its covariance is known on the grid
(spec 09, Eqs. 1–2). On the band $k_{\min} \le \lvert \mathbf k \rvert \le k_{\max}$, in cycles
per domain, the per-mode variance is

$$
T_{\mathbf k}^2 \propto \kappa^{-(\beta_1 + 1)} \left(1 + \kappa^2 / k_b^2\right)^{-(\beta_2 - \beta_1)/2},
\qquad \kappa = \sqrt{(a k_x)^2 + (k_y / a)^2}, \tag{2}
$$

so the shell spectrum falls as $k^{-\beta_1}$ and, above $k_b$, as $k^{-\beta_2}$. With
$\beta_1 = -1$ and $\beta_2 = 2\nu + 1$ this is the Matérn spectral density
$(1 + \alpha^2 \lvert 2\pi\mathbf k \rvert^2)^{-(\nu + 1)}$ of two dimensions (Porcu,
Bevilacqua, Schaback and Oates 2023, arXiv:2303.02759, Eq. 23), with $k_b = 1/(2\pi\alpha)$.
The stretch $a$ multiplies the correlation lengths along $x$ by $a$ and divides those along $y$
by it. $T$ is scaled so $g$ has unit expected variance, and $k_{\max}$ lies below every Nyquist
line, so the harness's spectral curl of the velocity returns the stored vorticity.

The fields are:

- density $1 + \sigma g$; or $1 + \sigma(g^2 - 1)$, whose increments have flatness exactly 9 at
  every separation (spec 09, Eq. 8); or $\exp(\sigma g - \sigma^2/2)$, log-normal, whose
  increment moments are a finite sum (spec 09, Eq. 9);
- vorticity drawn by Eq. (1) with transfer $2\pi\lvert\mathbf k\rvert T$, and velocity its
  periodic Biot–Savart inversion through a stream function, so the velocity has the spectrum of
  Eq. (2) and zero divergence;
- with $\lambda > 0$, the vorticity's white noise replaced by $s\, e^{\omega - V}$, with $s$
  independent white noise and $\omega$ a Gaussian field of covariance $\lambda K_0(2\pi r)$,
  about $-\lambda \ln r$ below the box size, and variance $V$: the multifractal construction of
  Lakhal, Ponson, Benzaquen and Bouchaud (2025, Phys. Rev. Research 7, L012003, Eqs. 1–4), after
  Bacry, Delour and Muzy (2001, Phys. Rev. E 64, 026103, Eqs. 7–10). Its expected spectrum is
  the Gaussian field's, and its increment flatness at every separation is a finite sum
  (spec 09, Eq. 11);
- with `spikes`, a fraction of the density cells raised by a floor times a Pareto variable of
  index $\alpha$, so the Hill estimate reads $1/\alpha$ when the fraction is at least
  $2/\sqrt{M}$ (spec 09, Sect. 3.7).

With `tau` $> 0$, each Fourier mode is an Ornstein–Uhlenbeck process sampled exactly at the
frame spacing $\Delta t$ (spec 09, Eq. 7):

$$
\hat g_{\mathbf k}(t_{n+1}) = a_{\mathbf k}\, \hat g_{\mathbf k}(t_n)
+ \sqrt{1 - a_{\mathbf k}^2}\; T_{\mathbf k}\, \hat w^{(n+1)}_{\mathbf k}, \qquad
a_{\mathbf k} = e^{-\Delta t / \tau_{\mathbf k}}, \quad
\tau_{\mathbf k} = \tau \left(\lvert \mathbf k \rvert / k_{\min}\right)^{-p}, \tag{3}
$$

started from the stationary law, so every frame has the law of an independent one and each
mode's correlation at a lag of $n$ frames is $a_{\mathbf k}^n$. Eq. (3) is Gillespie's (1996,
Eq. 1.10) exact update of an Ornstein–Uhlenbeck process of relaxation time $\tau_{\mathbf k}$,
valid for any step $\Delta t$, with his stationary variance $c\tau/2$ set to the mode's variance.

## What the tests assert

Through the pipeline, on non-square grids except where a stated value needs $256^2$:

| Known answer | Tolerance |
|---|---|
| Increment variance along each axis, spec 09 Eq. 3, through `mse` under whole-cell translation, isotropic and anisotropic | four exact standard errors of a 12-frame mean |
| Increment flatness 3 on density, velocity and vorticity | 0.08 |
| `increment_w1` between two Gaussian fields, $\lvert\sigma_1 - \sigma_2\rvert\sqrt{2/\pi}$ | 6% |
| `tail_index` of a Gaussian field, 0.0928 at $k = 256$ on $256^2$ | 0.004 |
| `tail_index` with Pareto spikes, $1/\alpha$ at $\alpha = 2$ and 4 | 7% |
| Flatness at every separation: 9 (Hermite), the log-normal sum, the multifractal sum | 8%, 12%, 8% of a 48-frame mean |
| Ornstein–Uhlenbeck lag correlation, through `mse` against the persistence candidate | four exact standard errors per frame |
| Flatness 3 on every severity level of the default ladder's linear operators | four standard errors of each level's mean |

The heavy-tailed flatness is noisy and biased low per frame on few independent areas, so its
targets are frame averages; the tolerances and the measurements behind them are in each test's
docstring.

**Boundaries.** Periodic on both axes. Spectral and increment metrics need nothing else.

## References

- Bacry, E., Delour, J. and Muzy, J. F. (2001). Multifractal random walk. *Physical Review E*
  64, 026103. <https://doi.org/10.1103/PhysRevE.64.026103>; arXiv:cond-mat/0005405, read on
  2026-11-30 on ar5iv: Eqs. 7–10 (the walk $\sum_k \epsilon[k]\,e^{\omega[k]}$ with
  $\mathrm{Cov}(\omega[k_1], \omega[k_2]) = \lambda^2 \ln\rho[\lvert k_1 - k_2\rvert]$), Eq. 12
  (the even moments) and Eq. 13 ($\zeta_q = (q - q(q-2)\lambda^2)/2$). Their $\lambda^2$ plays
  the role of Lakhal et al.'s $\lambda$. The journal reference is as spec 09 records it; the
  arXiv page read does not state it, and the numbers were not checked against the journal's.
- Bishop, M. A., Oughton, S., Parashar, T. N. and Perrott, Y. C. (2026). Direct power spectral
  density estimation from structure functions without Fourier transforms. arXiv:2602.02865v2,
  read on 2026-11-30 in the arXiv PDF (text extracted with Ghostscript): Sect. I, "In the case
  of a stationary, homogeneous process with a PSD that has a range of wavenumbers that is a
  power-law $E(k) \propto k^{-\beta}$, the second-order SF $S(\ell) \propto \ell^{\eta}$ is
  expected to scale with $\eta = \beta - 1$ within specific bounds $1 < \beta < 3$." A preprint,
  which cites earlier sources for the relation; those were not read.
- Boucheron, S. and Thomas, M. (2015). Tail index estimation, concentration and adaptivity.
  *Electronic Journal of Statistics* 9(2), 2751–2792. <https://doi.org/10.1214/15-EJS1088>;
  arXiv:1503.05077, read on 2026-11-30 on ar5iv: Sect. 1 (the Hill estimator) and Remark 3.4
  (for a pure Pareto law of index $\gamma$, $k\hat\gamma(k)/\gamma$ is gamma-distributed with
  shape $k$ and scale 1).
- Gillespie, D. T. (1996). Exact numerical simulation of the Ornstein–Uhlenbeck process and its
  integral. *Physical Review E* 54(2), 2084–2091. <https://doi.org/10.1103/PhysRevE.54.2084>.
  Read on 2026-11-30 in the copy of the published article at
  <https://zenodo.org/records/1233795> (text extracted with Ghostscript): Eq. 1.10, the exact
  update $X(t + \Delta t) = X(t)e^{-\Delta t/\tau} + [\tfrac{c\tau}{2}(1 - e^{-2\Delta t/\tau})]^{1/2} n$,
  restated as Eq. 3.5a.
- Lakhal, S., Ponson, L., Benzaquen, M. and Bouchaud, J.-P. (2025). Wrapping and unwrapping
  multifractal fields. *Physical Review Research* 7, L012003.
  <https://doi.org/10.1103/PhysRevResearch.7.L012003>; arXiv:2310.01927, read on 2026-11-30 on
  ar5iv: Eq. 2 (the fractional operator $(-\Delta)^{-(H + d/2)/2}$ applied to white noise),
  Eq. 3 (the correlations of the volatility $\sigma = e^{\omega}$), Eq. 4
  ($\zeta_q = qH - \tfrac{\lambda}{2}q(q - 2)$), and the text giving
  $C_\omega \approx -\lambda\log(\delta r/\xi_\omega)$ below $\xi_\omega$. The journal reference
  is as spec 09 records it; the arXiv page read does not state it.
- Peyré, G. and Cuturi, M. (2019). Computational optimal transport. *Foundations and Trends in
  Machine Learning* 11(5–6), 355–607. <https://doi.org/10.1561/2200000073>; arXiv:1803.00567,
  read on 2026-11-30 on ar5iv: Remark 2.30, Eq. 2.36 ($W_p$ on the line as the $L^p$ distance
  between quantile functions).
- Porcu, E., Bevilacqua, M., Schaback, R. and Oates, C. J. (2023). The Matérn model: a journey
  through statistics, numerical analysis and machine learning. arXiv:2303.02759, read on
  2026-11-30 on ar5iv: Eq. 9 (the Matérn correlation function) and Eq. 23 (its spectral density
  in $d$ dimensions, $\propto (1 + \alpha^2 z^2)^{-(\nu + d/2)}$). Its journal version was not
  checked.
