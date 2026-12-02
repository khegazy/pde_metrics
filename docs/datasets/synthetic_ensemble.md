# Synthetic exchangeable ensemble

!!! note "Generated, not simulated"
    This dataset is computed from a formula and a seed. It is not a flow. It exists so that
    the probabilistic metrics have a case whose right answer is known in closed form, and the
    cards of those metrics cite it for that purpose only. It is registered as evidence as a
    calibrated null (`evidence_datasets` in `configs/cards/default.yaml`), a label every metric
    page citing it quotes.

## The problem

When this dataset was built, no ensemble of independent simulations of the same flow existed
([issue 004](https://github.com/khegazy/pde_metrics/blob/main/issues/004-independent-realizations.md)).
A probabilistic metric scores a set of predictions, an *ensemble*, against one truth. It
therefore needs a case where the correct score is known before anything is measured. This
dataset builds one. Each frame holds a truth and $N$ ensemble members, all drawn from the same
distribution:

$$
\text{truth} = b(\mathbf{x}, t) + \sigma\,\varepsilon_0, \qquad
m_i = b(\mathbf{x}, t) + \sigma\,\varepsilon_i, \quad i = 1, \dots, N. \tag{1}
$$

Every $\varepsilon$ is an independent standard normal value per cell. The deterministic part
$b$ is a periodic field with one large and one small scale, whose phase advances by a fixed
amount from frame to frame. Because the truth uses the same $\sigma$ as the members and is
drawn independently of them, it is indistinguishable from one more member. That single
property fixes the right answers:

- **Rank histogram.** The truth's rank among the members is uniform, so a rank histogram
  is flat.
- **Spread and skill.** The spread of the ensemble matches the error of its mean, so the
  spread-to-skill ratio is one, up to a finite-ensemble factor.
- **CRPS.** The continuous ranked probability score matches its closed form for a normal
  distribution.

Two words carry the argument. A truth and members are *exchangeable* when their joint
distribution is unchanged by any reordering of them, so nothing statistical singles the truth
out; independent draws from one distribution are the simplest case. An ensemble is
*calibrated* (the ensemble-forecasting literature also says *reliable*) when, over many cases,
the truth is distributed as the ensemble predicts; Leutbecher and Palmer (2007, Sect. 2.2) call
an ensemble whose members and truth are independent draws from the same distribution a
*perfect ensemble*, the finite-ensemble form of that requirement. This dataset is a perfect
ensemble by construction.

The construction and its parameters are in `fmeval/data/synthetic_ensemble.py`.

Since 2026-11-27 the repository also has an ensemble of real flow, `kinet_shear_layer_ensemble`:
16 perturbed runs of the shear layer scored against a 17th, on the page
[doubly periodic weakly compressible flow](reynolds_ladder_2d.md#a-physical-ensemble-from-three-start-states).
Issue 004 itself, runs from different initial-condition seeds, is still open.

## What it tests

Whether the ensemble metrics compute what they claim, on an ensemble whose calibration is known
exactly, and whether the ensemble ladder moves each of them the way its definition says it must.
The eight ensemble metrics (`crps`, `crps_skill_score`, `energy_score`, `ensemble_mean_rmse`,
`rank_histogram`, `rank_histogram_chi2`, `spread_skill`, `variogram_score`) score the members
against the truth. Every other metric that runs here scores the member mean against the truth,
as a deterministic metric does on any ensemble dataset in this repository, and the degradations
damage the members, never the truth (see [What the evaluation sees](#what-the-evaluation-sees)).
The list the site generates at the end of this page names every metric measured here.

**The known values on the clean ensemble**, $N = 16$ members and $\sigma = 0.15$. The
expectations are derived under [Why this is the right test](#why-this-is-the-right-test). "This
page" is our computation on the reader's 12 frames with NumPy, not a run of the metrics; "spec 08"
is the spread over 40 reader seeds of frame 0 measured with the repository's metric functions
(`dataset_specs/08_synthetic_ensemble_extensions.md`, Sect. 3.7).

| Metric | Expected value | Measured |
|---|---|---|
| `crps` (the fair estimator, Eq. 3) | $\sigma/\sqrt{\pi} = 0.0846$ | 0.0850, 12-frame mean (this page); $0.0846 \pm 0.0010$ (spec 08) |
| `spread_skill` | 1 | 0.995, 12-frame mean (this page; the `spread_skill` card quotes 0.990, which is the median of the same 12 frames); $1.0005 \pm 0.0109$ (spec 08) |
| `ensemble_mean_rmse`, and `rmse` of the member mean, the same number here | $\sigma\sqrt{(N + 1)/N} = 0.1546$ | 0.1553 (this page); $0.1546 \pm 0.0016$ (spec 08) |
| `mae` of the member mean | $\sigma\sqrt{2/\pi}\sqrt{(N + 1)/N} = 0.1234$ (our derivation: the error of the mean is normal with that standard deviation) | 0.124 ([issue 003](https://github.com/khegazy/pde_metrics/blob/main/issues/003-ensemble-data.md)) |
| `rank_histogram` (the reliability index, the summed departure from flat) | 0 in the limit; $0.050 \pm 0.009$ for one frame of $64^2$ cells, the multinomial sampling floor (spec 08) | 0.049, 12-frame mean, range 0.026 to 0.072 (this page); $0.052 \pm 0.011$ (spec 08) |
| `rank_histogram_chi2` | $\chi^2$ with 16 degrees of freedom: $16 \pm 5.7$ | $17.2 \pm 5.8$ (spec 08) |
| `energy_score` | $\sqrt{d}\,\sigma/\sqrt{2} = 6.788$ for $d = 64^2$ independent cells, a large-$d$ limit (spec 08, Sect. 3.1, its author's derivation) | $6.786 \pm 0.075$ (spec 08) |
| `crps_skill_score` | no closed form: its reference is the frame's own empirical distribution | $0.763 \pm 0.003$ (spec 08) |
| `variogram_score` | not derived: on independent cells it adds nothing beyond the per-cell scores (spec 08, Sect. 3.1) | — |

**The ladder, `ensemble_miscalibration`.** Each axis changes one property of the members, so
each metric has a direction known in advance (`configs/degradation/ensemble_miscalibration.yaml`;
spec 08, Sects. 3.2, 3.4 and 3.5):

| Axis | What it does to the members | Known response |
|---|---|---|
| `spread_inflate` (too wide) | scales every member's departure from the member mean by $1 + s$ | `spread_skill` rises by the same factor (the `spread_skill` card); the rank histogram becomes hump-shaped, the truth falling too often in the middle ranks (Gneiting, Balabdaoui and Raftery 2007, Sect. 3.1); `crps` rises, except that the mildest level lowers it slightly (below); every metric of the member mean is unchanged |
| `spread_deflate` (too narrow) | scales the departures by $1 - s$ | `spread_skill` falls by that factor; the histogram becomes U-shaped, the truth falling too often outside the ensemble (same source); `crps` rises; every metric of the member mean is unchanged |
| `bias` (shifted) | adds $s$ times the reference's fluctuation root mean square to every member | `ensemble_mean_rmse` and every metric of the member mean rise; `spread_skill` falls, since the spread is unchanged and the error grows (spec 08, Sect. 3.5, Eq. 6); the histogram slopes toward one end, "triangle-shaped" (same source); `crps` rises |
| `flow_dependence_damp`, `flow_dependence_amplify` | moves spread between cells, keeping the member mean and the frame's mean variance | `spread_skill` and `ensemble_mean_rmse` unchanged to $10^{-12}$ (asserted in `tests/test_synthetic_ensemble.py`); on the `sigma_ratio` option, where the true spread varies, `crps` and the reliability index rise (spec 08, Sect. 3.2, measured) |
| `heavy_tails`, `skew` | maps each cell's members onto a Student-t or a skewed two-piece normal, keeping each cell's mean, variance and member order | `spread_skill` and `ensemble_mean_rmse` unchanged to $10^{-12}$ (asserted); the rank histogram responds strongly, `crps` weakly (spec 08, Sect. 3.4, measured) |
| `mean_field` (the anchor) | replaces each member by its own spatial mean | the reference point of damage 1 |

Issue 003 records the means over frames at the harshest level of the first three axes:
`spread_skill` 0.199 under deflation, 3.978 under inflation and 0.378 under bias, while `mae`
(0.124) and `ensemble_mean_rmse` (0.155) do not move on either dispersion axis.

The reader's options add further known answers, each by an override of this configuration
(listed under [How it was generated](#variations-of-this-problem-in-the-repository)): the four
forecasters of Gneiting, Balabdaoui and Raftery (2007), of which the climatological one is
calibrated and useless, so `rank_histogram` and `spread_skill` pass it while `crps` ranks it last;
a spread that varies across the domain; spatially correlated noise, the only experiment here that
`energy_score` and `variogram_score` are built for; a wrong centre; and a positive density.

## Why this is the right test

**The answer is known before the metric runs.** Each expected value in the table above
follows from exchangeability alone, in one step each.

*Rank.* With the truth and $N$ members exchangeable and continuous, each of the
$(N + 1)!$ orderings is equally likely, so the truth's rank is uniform on
$0, \dots, N$ and every bin of the histogram has expectation $1/(N + 1)$ (our
reasoning, a symmetry argument; the `rank_histogram` card cites the field's sources).

*Spread and error.* For a perfect ensemble, Leutbecher and Palmer (2007, Sect. 2.2,
Eqs. 5 and 6) show that the members' variance about their own mean, with the $1/N$
normalisation, tends to $(N - 1)/N$ of the distribution's variance $\sigma^2$, and the
squared error of the member mean to $(N + 1)/N$ of it:

$$
\mathbb{E}\,s^2_{N-1} = \sigma^2, \qquad
\mathbb{E}\,(\bar m - \text{truth})^2 = \frac{N + 1}{N}\,\sigma^2 , \tag{2}
$$

where $s^2_{N-1}$ is the unbiased variance $\frac{1}{N-1}\sum_i (m_i - \bar m)^2$, the one
`spread_skill` uses. The ratio $\sqrt{(N + 1)/N}\, s / e$ of the root mean variance $s$ to
the root mean squared error $e$ is therefore one at any ensemble size; without the factor
a calibrated 16-member ensemble would read 0.970. Their Eq. 7 is the same relation
written with the $1/N$ variance, whose factor is $(N + 1)/(N - 1)$.

*CRPS.* For members exchangeable with the truth, the expected fair score is
$\mathbb{E}\lvert m_k - y\rvert - \tfrac12\mathbb{E}\lvert m_k - m_l\rvert$, and the
expected plug-in score, whose second sum keeps the zero self-pairs, is
$\mathbb{E}\lvert m_k - y\rvert - \tfrac{N - 1}{2N}\mathbb{E}\lvert m_k - m_l\rvert$
(Roberts 2026, App. A.2.3, Eqs. 35 and 31). Here both differences are normal with
variance $2\sigma^2$, so both expectations are $2\sigma/\sqrt{\pi}$, and

$$
\mathbb{E}\,\widehat{\mathrm{CRPS}}_{\text{fair}} = \frac{\sigma}{\sqrt\pi} = 0.0846, \qquad
\mathbb{E}\,\widehat{\mathrm{CRPS}}_{\text{plug-in}} = \Bigl(1 + \frac1N\Bigr)\frac{\sigma}{\sqrt\pi} = 0.0899 \tag{3}
$$

(our derivation). On the reader's frames the two estimators give 0.0850 and 0.0903 (our
computation). The gap of 6% is five times the spread of the fair score between reader
seeds, so this dataset tells the fair estimator, which `crps` implements, from the
plug-in one.

- **It catches the wrong spread estimator.** The repository's rule is that the spread is the
  square root of the mean ensemble variance, not the mean of the per-cell standard deviations
  (`CLAUDE.md`, "Implementation conventions", and the `spread_skill` card, both citing Fortin et
  al. 2014, which we could not open). The mean of square roots is smaller, by Jensen's
  inequality. On the default configuration the wrong form reads 0.978 where the right one reads
  0.995: the ratio, 0.9835, is the factor by which the mean sample standard deviation of 16
  normal values understates $\sigma$. With the noise level varying fourfold across the domain
  (`+dataset.reader.sigma=0.05 +dataset.reader.sigma_ratio=4`) the wrong form reads 0.883 where
  the right one reads 0.992, a manufactured underdispersion of 12% (our computation on the
  reader's frames).
- **Calibration and skill are separated.** Leutbecher and Palmer note that "a sample of n
  realisations from the climate distribution will constitute a perfect ensemble" (Sect. 2.2): a
  calibrated ensemble need not be a useful one. The paradigm of Gneiting, Balabdaoui and Raftery
  (2007, Sect. 1) is to maximise sharpness subject to calibration. The default configuration
  checks calibration; the `base: case_means` option, their simulation study, checks that the
  proper scores also rank sharpness.
- **The frames are independent samples of the noise.** Every frame draws fresh noise from its
  own seeds, so 12 frames are 12 independent samples of every per-frame statistic, and the tests'
  tolerances are four standard errors measured from them (the log, decision 7). Between
  successive frames the noise correlates by $-0.016$ to $0.020$ (our computation).
- **The deterministic part gives the ladder something to act on.** A field of pure noise would
  make blur, coarsening and low-pass degradations indistinguishable, so the reader adds the
  two-scale pattern $b$ (the reader's docstring).
- **It is cheap.** Nothing is stored. The full panel over the 12 frames takes about 8.4 minutes
  on a login node, 97% of it `variogram_score` (the log, "What part is evaluated").

**Its limits.**

- **It is a statistical null, not a flow.** There are no dynamics and no flow structure: the
  noise is independent from cell to cell and from frame to frame, and $b$ is a prescribed
  pattern, not a solution of any equation. A metric that passes here computes its statistic
  correctly; it says nothing about how an ensemble of real simulations behaves, whose members
  diverge through the flow's own dynamics, and whose forecast errors grow with lead time
  (Leutbecher and Palmer 2007, abstract). The ensemble
  for that is `kinet_shear_layer_ensemble`, described on
  [its page](reynolds_ladder_2d.md#a-physical-ensemble-from-three-start-states).
- **The default noise has one level and no spatial correlation.** With one $\sigma$ everywhere
  the binned spread–error diagram of the field is degenerate, and with independent cells
  `energy_score` and `variogram_score` have no correlation to judge. The `sigma_ratio` and
  `noise_length` options supply both, but have no configuration of their own (below).
- **The phase advance is not a lead time.** Spread and error do not grow from frame to frame,
  so the field's figure of spread and error against lead time cannot be drawn here (the
  `spread_skill` card, "The figures").
- **The members are Gaussian and the density is signed.** A skewed or heavy-tailed ensemble
  comes only from the `member_shape` axes, and `wasserstein`, which needs a positive density,
  returns NaN on every row unless `log_amplitude` is set.
- **The fair estimator's guarantee is for independent members.** The dispersion axes scale the
  members about their sample mean, which makes them dependent. For $N = 16$ the expected fair
  CRPS is then lowest at a scale factor of 1.138, not 1, so the mildest inflation, 1.25, scores
  slightly below the clean ensemble (spec 08, Sect. 3.5, Eq. 6, its author's derivation,
  measured within 0.9%; the `crps` card reports the same in most frames).
- **Only the default configuration is registered.** The variants are overrides; to be cited as
  evidence each needs its own configuration and label (the log, open points).

## How it was generated

**The closed form.** Nothing is simulated or stored. The reader `SyntheticEnsembleTrajectory`
(format `synthetic_ensemble`, in
[`fmeval/data/synthetic_ensemble.py`](https://github.com/khegazy/pde_metrics/blob/main/fmeval/data/synthetic_ensemble.py))
computes every frame when it is read, by Eq. (1). Its deterministic part, `base_field` in the same
module, is, on the $64^2$ grid with $X = 2\pi i/64$ and $Y = 2\pi j/64$ for cell $(i, j)$,

$$
b = \sin(X + \phi)\cos(Y + \phi) + 0.35\cos(4X + \phi) + 0.35\sin(3Y + \phi), \qquad
\phi = \omega t, \tag{4}
$$

with $t$ the frame index (a field of several channels offsets each channel's phase by 0.7; density
has one). Each noise field is drawn from its own generator, `derive_rng(seed, key, t, field)`,
with the key `reference` for the truth and `member<i>` for member $i$, so a frame reads the same
however a run reaches it. The configuration is
[`configs/dataset/synthetic_ensemble.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/synthetic_ensemble.yaml);
the tests of the reader options and their known answers are in
[`tests/test_synthetic_ensemble.py`](https://github.com/khegazy/pde_metrics/blob/main/tests/test_synthetic_ensemble.py).
The key variables, where each is set:

| Variable | Value | Where it is set |
|---|---|---|
| Construction | truth $b + \sigma\varepsilon_0$, members $b + \sigma\varepsilon_i$, Eq. (1); every $\varepsilon$ an independent standard normal value per cell | `SyntheticEnsembleTrajectory.read_frame` |
| Deterministic part | the two-scale pattern of Eq. (4) | reader option `base` (default `two_scale`); `base_field` |
| Phase advance $\omega$ | 0.35 radians per frame | reader option `omega` (default) |
| Noise level $\sigma$ | 0.15, the same for truth and members | reader option `sigma` (default) |
| Members $N$ | 16 | `reader.n_members` in the configuration |
| Frames | 12, at $t = 0, 1, \dots, 11$, all evaluated | `reader.n_frames` in the configuration |
| Domain, grid and boundaries | $64^2$ cells of unit spacing, periodic on both axes | `reader.grid` in the configuration; `SyntheticEnsembleTrajectory.grid` |
| Seed | 0; another draw of the null is `+dataset.reader.seed=<n>` | reader option `seed` (default) |
| Fields | density only, one channel; nothing derived is recomputed | `fields` and `recompute_derived: false` in the configuration |
| Analysis grid | the native $64^2$ grid, no remap | `analysis_resolution` not set in the configuration |
| Precision | float64 | NumPy in `read_frame` |

### Variations of this problem in the repository

| Configuration | What it is |
|---|---|
| `synthetic_ensemble` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/synthetic_ensemble.yaml)) | 16 members, 12 frames, $64^2$ cells, density only. $\sigma$ and the phase step keep the reader's defaults; every option can be overridden, for example `+dataset.reader.n_members=32` |

Reader options for other known answers, each off by default and set with
`+dataset.reader.<option>=...`
(`dataset_specs/08_synthetic_ensemble_extensions.md`, Section 3). With them the truth is
$T(b + \sigma(\mathbf{x})\eta_0)$ and each member $T(b + \delta\sigma(\mathbf{x}) +
\sigma(\mathbf{x})\eta_i)$:

| Option | What it changes | Known answer it gives |
|---|---|---|
| `base`: `case_means` or `zero` | $b$ becomes an independent $N(0, 1)$ value per cell, or nothing | With `sigma=1`, the ideal forecaster of Gneiting, Balabdaoui and Raftery (2007); the ladder `degradation=gneiting_forecasters` adds the other three, with exact CRPS 0.5642, 0.6144, 0.6319, 0.7979 |
| `sigma_ratio` $R \ge 1$ | $\sigma(\mathbf{x}) = \sigma R^{w}$, $w = (1 + \sin 2\pi i/n_x)/2$ along the first axis | A calibrated ensemble whose true spread varies across the domain, on the diagonal of the binned spread-error diagram; the `flow_dependence` axes move it off |
| `noise_length` $\ell$, `noise_covariance` | Noise with covariance $e^{-r/\ell}$ or $(1 + r/\ell)^{-1}$ in the torus distance $r$ (Scheuerer and Hamill 2015, Eq. 5) | Spatially correlated members and truth |
| `member_noise_length`, `member_noise_covariance` | The members' covariance alone | A wrong correlation, which `variogram_score` sees and the per-cell scores do not |
| `member_offset` $\delta$ | The members' centre, in units of $\sigma(\mathbf{x})$ | A calibrated spread around a wrong centre, on which `spread_deflate` and `spread_inflate` act |
| `log_amplitude` $\lambda$ | $T(v) = e^{\lambda v}$ on truth and members | A positive density with every rank unchanged, on which `wasserstein` runs |

None of these has a dataset configuration of its own yet. The override line of each, with the
frames and grid it needs, is in the configuration's comments.

The ensemble's seed is the reader's own `seed` option, not the run's: the reader does not need to
know the seed used to generate the data (Kareem, 2026-11-27). `run_meta.json` records it under
`reader_options`.

**What part is evaluated.** All 12 frames on the native grid. The noise of each frame is an
independent draw, so each frame is an independent sample, and 12 frames hold the Gneiting CRPS to
a standard error of about 0.0025, a seventh of the smallest gap between forecasters. A $32^2$
default would cut the full panel from about 8.4 minutes to about 1 minute and change every number
on four cards, so it was not applied (the log, "What part is evaluated"; `dataset_specs/BUILD_ORDER.md`,
decision 16).

## The dynamics

There is no video, because these frames have no dynamics a reader needs to watch, and the video
tool could not show what makes this dataset an ensemble. Two things change from frame to frame:
the pattern $b$, whose every component advances its phase by $\omega = 0.35$ radians, a
prescribed drift that no equation of motion produces; and the noise, drawn afresh in every frame,
so nothing of it carries over (successive frames of the truth correlate at 0.85, of $b$ alone at
0.90, of the noise alone at $-0.016$ to $0.020$; our computation). The video command draws one
configuration's own fields, which here means the truth only, never the members beside it; played
over the 12 frames it would last about one second and show the pattern sliding under flickering
noise. Five frames side by side show the same.

![The truth's density at five frames](_generated/synthetic_ensemble_density.png)

*The truth at five frames: the two-scale pattern drifting from frame to frame, under the
noise. Drawn by `python -m fmeval.cards dynamics synthetic_ensemble`.* The frames are the
reader's computed frames 0, 2, 5, 8 and 11, five of the 12 tested, on one colour range shared
by all five, $[-1.86, 1.99]$, on the stored $64^2$ grid the metrics are tested on; the members are
drawn in the next figure. The numbers behind the figure are in
`docs/datasets/_generated/synthetic_ensemble_density.json`.

![The truth beside four of its members](_generated/synthetic_ensemble_scored.png)

*The truth at frame 11, the last tested frame, beside the first four of the 16 members it is
scored against, on one colour range, $[-2.06, 1.95]$, with each member's difference from the
truth below it on one signed range, on the $64^2$ test grid: the same drifting pattern under
independent noise, so the differences are noise alone. Drawn by
`python -m fmeval.cards dynamics synthetic_ensemble --scored density`; the numbers are in
`docs/datasets/_generated/synthetic_ensemble_scored.json`.*

## What the evaluation sees

- **Periodic axes.** Every axis is periodic, so every metric and degradation runs on it.
- **Ensemble degradations.** On an ensemble dataset the degradations damage the members and
  never the truth.
- **Deterministic metrics** score the ensemble mean.

## References

- Gneiting, T., Balabdaoui, F. and Raftery, A. E. (2007). Probabilistic forecasts, calibration
  and sharpness. *Journal of the Royal Statistical Society B* 69(2), 243–268.
  <https://doi.org/10.1111/j.1467-9868.2007.00587.x>. Read on 2026-11-30 in the University of
  Washington copy,
  <https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jrssb.pdf> (text
  extracted with Ghostscript): Sect. 1 (sharpness subject to calibration), Sect. 2.1,
  Definition 1 (modes of calibration), and Sect. 3.1, p. 253 (the verification rank histogram;
  "Hump-shaped histograms indicate overdispersed predictive distributions", "U-shaped histograms
  often correspond to predictive distributions that are too narrow", "Triangle-shaped histograms
  are seen when the predictive distributions are biased"). Table 1, behind the `case_means`
  option, is as spec 08, Sect. 3.1, records it; not re-read here.
- Leutbecher, M. and Palmer, T. N. (2007). Ensemble forecasting. ECMWF Technical Memorandum 514,
  <https://www.ecmwf.int/sites/default/files/elibrary/2007/10729-ensemble-forecasting.pdf>,
  read on 2026-11-30 (text extracted with Ghostscript): the abstract, and Sect. 2.2, the
  "perfect ensemble" (p. 5) and Eqs. 3 to 7 (p. 6). The memorandum's title page says it was
  submitted to *J. Comp. Phys.*; the journal version, *Journal of Computational Physics*
  227(7), 3515–3539 (2008), <https://doi.org/10.1016/j.jcp.2007.02.014>, is as the
  `spread_skill` card's references record it, and was not checked.
- Roberts, C. D. (2026). Ensemble-size-dependence of deep-learning post-processing methods that
  minimize an (un)fair score: motivating examples and a proof-of-concept solution.
  arXiv:2602.15830v1, read on 2026-11-30 at <https://arxiv.org/html/2602.15830v1>: Eqs. 1 and 2
  (the plug-in and fair ensemble CRPS) and App. A.2.3, Eqs. 28 to 31 and 35 (the expectations of
  both, over many cases, when every member has the same joint law with the truth). A preprint.

Cited through the repository, not opened for this page: Scheuerer and Hamill (2015), through
spec 08, Sect. 3.3, whose author read them; Fortin et al. (2014), through `CLAUDE.md` and the
`spread_skill` card; the field's sources for the rank histogram, through the `rank_histogram`
card.
