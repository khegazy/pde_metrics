# Open items

One file per item, so future work is written down where a colleague will find it rather than
living in a plan document or in someone's memory. Each file states the evidence, not just the
intent: six months from now "we need a lower-Reynolds reference" is useless without the
measurement that showed why.

Write an issue while the evidence is in front of you. One written from memory later is worth
much less.

**Delete an issue once it is fully resolved.** This folder holds only what is open, so there is
no resolved list: remove the file and its row below, say in the resolving commit's message what
was done and on what evidence, and rewrite every reference to the issue so it states the reason
itself where the code or document needs it. `git log --diff-filter=D --stat -- issues/` lists
the closed issues and the commits that closed them. An issue resolved only in part stays, and
its status says first what is still open.

## Data generation required

These block criteria that are designed and implemented but cannot be exercised.

| ID | Title | Priority |
|---|---|---|
| [001](001-low-reynolds-reference.md) | The protocol specifies Re ~ 500; no such dataset exists | medium |
| [002](002-shocklet-dataset.md) | No shocklet-populated compressible turbulence | accepted, scheduled |
| [003](003-ensemble-data.md) | CRPS and spread-to-skill need ensembles — estimators built and validated on a synthetic ensemble; physical data is [004](004-independent-realizations.md) | low |
| [004](004-independent-realizations.md) | Only one seed per configuration | medium |
| [151](151-double-mach-reflection-not-free-of-artifacts.md) | The double Mach reflection's stored field, a run four times as fine block-averaged, still carries numerical artifacts (a lag under two thirds of a cell, bands of 2 %) | medium |
| [037](037-increment-flatness-has-no-damage-scale.md) | The increment flatness is zero over zero on the mean-field anchor, so it alone has no damage scale | low |
| [005](005-3d-and-cost-extrapolation.md) | All data is two-dimensional | low |
| [034](034-the-well-format-copy-is-not-published.md) | The Well-format copy is not published, so that reader's HTTP path is only covered by a fixture | low |
| [011](011-cross-dataset-comparison.md) | The Reynolds ladder has one member, Re = 5e4: four cannot be read and Re = 1e6 was withdrawn | medium |
| [084](084-weak-residual-needs-consecutive-states.md) | Residual of the equations in weak form needs states one solver step apart | high |
| [085](085-inviscid-invariants-need-other-data.md) | Helicity, potential vorticity and information transfer need data the repository does not have | unset |
| [087](087-velocity-channel-analysis-needs-a-projected-reference.md) | Velocity channel analysis needs a projected reference | unset |
| [088](088-log-density-width-needs-supersonic-data.md) | Width of the log-density distribution needs supersonic isothermal turbulence and the sound speed | unset |
| [089](089-wall-bounded-diagnostics-need-wall-data.md) | Wall-bounded flow diagnostics need a dataset with walls | unset |
| [090](090-variable-density-mixing-needs-mixing-data.md) | Variable-density mixing needs Rayleigh–Taylor or Richtmyer–Meshkov data | unset |
| [091](091-reacting-flow-diagnostics-need-reacting-data.md) | Reacting-flow diagnostics need reacting data | unset |

## Deferred functionality

Designed, hooks in place, not built.

| ID | Title | Priority |
|---|---|---|
| [126](126-forecast-runs-as-a-refinement-sequence.md) | The forecast runs at three resolutions are not yet a grid-refinement sequence: the finest is the reference itself, and the predictions' provenance is unrecorded | medium |
| [013](013-remaining-intuition-figures.md) | Outlier, invariance, triangle-inequality figures | low |
| [014](014-gradient-signal-criterion.md) | Gradient quality where L2 goes flat | medium |
| [015](015-rotation-degradation.md) | Rotation, which must rotate vector components | low |
| [016](016-mass-weighted-remap.md) | Momentum-conserving remap option | low |
| [024](024-leray-projection.md) | Solenoidal projection for the spectral operators | low |
| [066](066-wasserstein-for-signed-fields-waits-on-047.md) | The Wasserstein distance for velocity and vorticity waits on the signed-field formulation | high |
| [067](067-sinkhorn-waits-on-wasserstein.md) | Sinkhorn divergences wait on the Wasserstein distance | medium |
| [069](069-solver-consistency-needs-a-trusted-solver.md) | Consistency with one step of a trusted solver needs the solver | high |
| [070](070-admissibility-checks-are-untestable.md) | Admissibility checks: no existing experiment violates an admissibility condition | unset |
| [071](071-equivariance-needs-the-model.md) | Galilean and rotational equivariance needs the model | unset |
| [072](072-goal-oriented-error-needs-an-adjoint.md) | Goal-oriented error estimates need an adjoint solver and a declared output | unset |
| [073](073-eddy-census-waits-on-a-detector.md) | Eddy census waits on a vortex detector | medium |
| [075](075-two-point-correlation-anisotropy-is-untestable.md) | Two-point correlation: what it adds beyond spectrum_l2 is untestable | medium |
| [076](076-coherent-vortex-extraction-needs-wavelets.md) | Coherent vortex extraction needs a wavelet library, and its comparison is unspecified | high |
| [077](077-wavelet-scattering-needs-kymatio.md) | Wavelet scattering needs a scattering-transform library | high |
| [078](078-valid-prediction-time-needs-rollouts.md) | Valid prediction time needs rollouts and a temporal experiment | unset |
| [079](079-temporal-autocorrelation-needs-rollouts.md) | Temporal autocorrelation needs rollouts and a temporal experiment | unset |
| [080](080-invariant-measure-needs-long-rollouts.md) | Invariant measure and attractor comparison needs long rollouts and the model | unset |
| [094](094-dynamics-family-has-a-test-bed-but-no-rollout-input.md) | The dynamics family has a test bed (`advecting_blobs`, `per_unit_time`) but no rollout input, and the valid prediction time needs a stated threshold convention | unset |
| [096](096-several-fields-handed-to-one-metric.md) | Several fields handed to one metric together, without reusing `fields=` | unset |
| [081](081-modal-decompositions-need-trajectories.md) | Modal decompositions need time-resolved trajectories | unset |
| [082](082-pair-correlation-waits-on-features.md) | Pair-correlation function of features waits on feature extraction | medium |
| [083](083-predictive-uncertainty-needs-the-model.md) | Quality of predictive uncertainty needs a surrogate that reports uncertainty | unset |
| [147](147-no-analysis-reads-the-order-of-several-candidate-runs.md) | No analysis reads whether a metric orders several candidate runs (the degraded isotropic reruns) as their degradation does | medium |
| [149](149-observed-order-pairs-adaptive-step-runs-only-at-their-end-time.md) | `observed_order` pairs grids only at equal times, so runs with an adaptive time step (kinet's PonD vortex and oblique Riemann sequences) give their order at their end time only | low |
| [150](150-flux-plateau-is-not-read-against-the-injection-and-drag-rates.md) | The forced dataset's energy flux is not read against its measured injection and drag rates, so the field's known answer is an observation, not a check | unset |

## Method and calibration

| ID | Title | Priority |
|---|---|---|
| [031](031-saturation-never-reached.md) | Most ladder axes do not reach 90% of the way to the anchor, so `saturation_level` is blank on most rows | medium |
| [042](042-rank-interval-block-length-is-half-the-estimate.md) | The rank-correlation interval's fixed 10-frame blocks are half the estimated decorrelation, and its generator is shared across groups | medium |
| [039](039-h1-seminorm-is-not-monotone-under-coarsening.md) | Under `coarsen_bandlimited`, density is out of order in some frames for several metrics, unexplained; the `coarsen` decisions themselves are acted on | low |
| [041](041-subpixel-shift-drops-the-nyquist-mode.md) | A fractional Fourier shift drops the Nyquist mode of an even grid; negligible on the production data | low |
| [046](046-wavenumber-magnitude-is-anisotropic-on-non-square-domains.md) | The wavenumber magnitude counts cycles across each axis's own length, so a cutoff is anisotropic on a non-square domain, and a wall on only some axes makes a square grid non-square; needs a decision on the definition of `\|k\|` | low |
| [047](047-signed-field-transport-has-no-chosen-formulation.md) | Transport between signed fields: which of the four formulations to use | high |
| [048](048-sliced-wasserstein-measure-is-undefined.md) | Sliced Wasserstein distance: what measure is sliced, on a periodic domain | high |
| [049](049-negative-sobolev-order-and-length-scale.md) | Negative Sobolev norms of general order: which orders, and the inhomogeneous norm's length scale | high |
| [050](050-mollification-split-three-open-choices.md) | Splitting a field into smooth and sharp parts: three open choices | high |
| [051](051-shock-front-reference-surface-score.md) | Shock front position, speed and jump conditions: the reference-surface score is unsettled | medium |
| [052](052-isosurface-curvature-isovalue-choice.md) | Curvature statistics of level sets: which isovalue | medium |
| [053](053-discrete-differential-geometry-defines-no-metric.md) | Discrete differential geometry on meshes defines no metric | low |
| [054](054-metric-geometry-curvature-defines-no-metric.md) | Curvature without smooth structure defines no metric for flow fields | low |
| [055](055-riemann-curvature-has-no-discrete-algorithm.md) | Riemann curvature of the flow's configuration space has no discrete algorithm | low |
| [056](056-entropy-production-sign-contradiction.md) | Signed entropy production: the over-smeared-shock contradiction, and consecutive time levels | high |
| [057](057-helmholtz-split-formulation-and-testability.md) | Helmholtz split: which field is decomposed, what number is reported, and what tests it | high |
| [058](058-one-point-statistics-what-remains.md) | One-point statistics and characteristic scales: what remains that is neither built, three-dimensional, nor untestable | unset |
| [059](059-hough-transform-defines-no-distance.md) | Hough transform for eddy size defines no distance between accumulators | low |
| [060](060-vortex-criteria-define-no-comparison.md) | Vortex criteria define a detector, not a comparison | medium |
| [061](061-multiparameter-persistence-has-no-complete-invariant.md) | Multiparameter persistence: no complete invariant, research-grade tooling, and it builds on persistence | low |
| [062](062-well-groups-have-no-computable-definition.md) | Well groups have no computable definition on the page | low |
| [063](063-reeb-graph-distance-is-not-standard.md) | Reeb graphs and Morse–Smale complexes: no standard distance between graphs | medium |
| [064](064-jacobi-set-defines-no-scalar.md) | Jacobi sets define a set, not a number | medium |
| [065](065-bispectrum-distance-is-not-fixed.md) | Bispectrum and bicoherence: the distance between maps is not fixed | unset |
| [095](095-pooling-across-frames-for-distributional-estimates.md) | Pooling across frames for a distributional estimate; the contract of a series-level procedure, should a metric need one | unset |
| [104](104-equivalence-test-misreads-a-flag-valued-anchor.md) | The blindness test lists an axis as blind for a metric whose anchor is a worst-case flag value (`shock_set_distance` follows `translate_x` with rho 1 yet is listed blind to it); needs a decision | unset |
| [106](106-max-error-scores-the-density-impostor-under-the-anchor.md) | `max_error` scores the Gaussian impostor on density near the anchor because density's extreme is one deep minimum on a vortex core; why the harness's 0.955 sits below the per-frame medians near 1.02 is unexplained | unset |
| [097](097-stochastic-ladder-for-comparable-magnitudes.md) | A stochastic ladder (several draws per severity) would make response magnitudes comparable across a metric's functional forms | none set |
| [098](098-increment-w1-registered-number-is-a-convention.md) | The number `increment_w1_by_separation` registers, a normalised mean over separations, is a convention with no source | unset |
| [105](105-spectral-energy-flux-summary-is-a-convention.md) | The number `spectral_energy_flux` registers, a relative L2 distance between flux curves sampled at octaves, is a convention with no source | unset |
| [118](118-tail-exceedance-registered-threshold-is-a-convention.md) | The threshold at which `tail_exceedance` registers its frequency bias, the reference's sqrt(n)-th largest increment, is a convention with no source, and it saturates at 0 under smoothing | unset |
| [102](102-shock-set-distance-empty-and-non-positive-conventions.md) | The scores `shock_set_distance` gives an empty shock set and a non-positive pressure are conventions | unset |
| [120](120-shock-mask-overlap-both-empty-convention.md) | The score `shock_mask_overlap` gives two empty shock sets, 1, is a convention | unset |
| [127](127-crps-decomposition-has-no-settled-form-for-a-fair-ensemble-score.md) | The CRPS decomposition the field reports is not built: the recommended isotonic form needs isotonic distributional regression, and Hersbach's sums to the plug-in score, not the fair one `crps` registers | low |
| [128](128-increment-metrics-one-cell-separation-is-a-convention.md) | The one-cell separation at which `increment_w1` and `energy_distance` register their number is a convention with no source; their field reads many separations | unset |
| [132](132-hill-estimator-interval-on-spatially-correlated-increments.md) | The Hill estimator's interval, gamma / sqrt(k), assumes independent samples; its variance on spatially correlated increments is unknown, so `tail_index` reports no interval | low |
| [136](136-spectrum-l2-linear-summary-is-a-convention.md) | The number `spectrum_l2` registers, a linear relative L2 over shells, is a convention with no source, and the few lowest shells decide it | unset |
| [137](137-log-spectral-distance-is-undefined-on-empty-shells.md) | A log-spectral distance has sources but is undefined on the shells a prediction or the anchor empties; not built | unset |
| [138](138-relative-h1-has-two-implementations-in-its-field.md) | The neural-operator relative H1 error has two implementations in its field (the library's centred differences, the MNO authors' spectral weights), and the papers do not say which produced their tables | unset |
| [139](139-multiplicative-noise-makes-density-negative.md) | `multiplicative_noise` at its harshest severity makes density negative in some cells, where `wasserstein` is undefined, so that level scores NaN | unset |
| [148](148-gaussian-impostor-draws-phases-per-channel.md) | `gaussian_impostor` draws its phases per channel, so a divergence-free velocity comes out about a quarter divergent (measured 0.18 to 0.28 over ten seeds) | medium |

## Technical debt

| ID | Title | Priority |
|---|---|---|
| [020](020-import-name-collision.md) | `metrics` is a very generic top-level import name | low |
| [142](142-run-stamps-are-claimed-per-results-root.md) | Run stamps are claimed per results root, so runs started in one second under different roots share a folder name that cards cannot tell apart | low |
| [144](144-persistence-wasserstein-too-slow-on-turbulence-runs.md) | `persistence_wasserstein` is too slow to run on the turbulence evidence datasets, so its card cites only the forecast run | medium |
| [145](145-cross-metric-correlation-ranks-round-off.md) | The cross-metric correlation ranks medians that differ only by round-off, so ensemble cards report correlations between metrics of one unchanged mean | medium |
| [146](146-forecast-runs-store-no-prediction-companions.md) | A forecast run stores no prediction's point set, and a card whose only run is the forecasts has no forecast table | medium |
| [110](110-uniform-reference-nan-guard-needs-round-off-bound.md) | A uniform reference gives NaN only when its floating-point mean is exact (`spectrum_l2`) | unset |
| [032](032-prose-numbers-can-go-stale.md) | Numbers written into card prose can go stale unnoticed | medium |
| [033](033-link-rewriting-is-only-checked-for-deadness.md) | Site link rewriting is checked for dead links, not correct destinations | medium |
| [101](101-a-metric-cannot-declare-it-needs-an-absolute-positive-field.md) | A metric cannot declare that it needs an absolute, positive field; `shock_set_distance` runs on the gauge pressure of `taylor_green_2d` | low |
| [100](100-site-shows-citations-as-raw-text.md) | The documentation site shows a card's citations as raw `[@key]` and `\bibliography`, and a bundle's three reference lists disagree | medium |
| [107](107-increment-flatness-drops-a-non-finite-channel.md) | `increment_flatness` silently scores the other channels when one channel holds a NaN or an infinity | low |
| [108](108-field-gallery-hides-the-cell-a-maximum-map-is-about.md) | The report's field gallery clips the colour scale at the 0.995 quantile, saturating the worst cell a `max` map is about, and captions every map as a per-cell share | low |
| [153](153-field-drawing-ignores-the-grid-origin.md) | The shared field drawing ignores the grid's origin, so the axis values of a dataset video whose domain does not start at zero are shifted (two committed videos) | low |
| [109](109-pointwise-controls-accept-broadcastable-shapes.md) | `mae`, `mse` and `rmse` return a number for shapes numpy can broadcast, and the contract test's mismatch cannot broadcast | low |
| [113](113-not-monotone-declaration-passes-on-round-off.md) | A metric falsely declaring `monotone_under_smoothing=False` passes the contract test when Spearman's rho is 0.9999999999999999 | low |
| [114](114-cost-warning-ignores-grid-and-maps-are-computed-twice.md) | The cost warning counts frames, not grid cells, and a stored map is computed beside its metric | low |
| [099](099-derived-field-read-without-its-inputs.md) | `RecomputingTrajectory.frame` asked for vorticity without velocity keeps the solver's stored vorticity; `evaluate.py` now always reads velocity beside it | low |
| [103](103-exact-zero-axis-rule-is-discontinuous.md) | `tail_index` and `increment_flatness` leave out an axis only when it is exactly constant, so round-off on that axis changes the value by a third | unset |
| [111](111-damage-per-change-divides-by-round-off-on-ensemble-axes.md) | Damage per unit field change divides by round-off on the ensemble-dispersion axes, so the ensemble cards' profile ranking is meaningless | medium |
| [119](119-refactor-gate-fails-on-ill-conditioned-small-values.md) | A refactor gate at rtol 1e-12 cannot pass where a metric's value is ill-conditioned (`wasserstein` on near-identical pairs) | low |
| [125](125-costs-from-different-runs-are-not-comparable.md) | Costs recorded in different runs are not comparable on shared login nodes, and the catalog lists them side by side | low |
| [036](036-increment-flatness-is-not-monotone-under-smoothing.md) | Increment flatness is not monotone under smoothing on any field, so it fails the stated acceptance rule; needs a decision, not a fix | medium |
| [115](115-run-meta-records-the-git-state-at-the-end.md) | A run's `run_meta.json` records the git commit at its end, so a commit made during the run is recorded as the code that ran | medium |
| [116](116-context-cache-trusts-one-context-per-frame.md) | Four bundles cache the reference in `ctx.cache` under a fixed key, so a reused context silently returns the first reference's answer | low |
| [117](117-one-metric-error-stops-the-run.md) | One metric's error stops the whole run, a metric cannot declare the grids it accepts, and `field_gallery` orders frames as strings | low |
| [122](122-scale-dependent-does-not-say-which-constants.md) | The schema's `scale_dependent` does not say whether the constant may be negative | low |
| [022](022-sim-config-parsing.md) | Solver configs carry executable YAML tags | low |
| [023](023-vendored-kinet-drift.md) | Vendored kinet code is pinned and may drift | low |
| [045](045-retired-tracker-ids-in-code.md) | Retired tracker IDs remain in code comments, tests and six issues | low |

**The pattern for a new defect**: reproduce it, write the test, mark it `xfail(strict=True)`
naming the issue file, and write the issue with the measurement in front of you. Strict mode is
what makes the loop close — fixing the defect makes the test pass, strict mode turns an
unexpected pass into a failure, and whoever fixed it is sent back to remove the marker and the
issue. Do not delete a marker without fixing the issue it names.
