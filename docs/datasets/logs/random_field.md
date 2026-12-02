# Log: periodic random fields with known statistics

This log records why the `random_field` dataset is in its current form, so that the next agent
who changes it does not undo a deliberate choice or repeat a dead end. Its public page is
`docs/datasets/random_field.md`. Entries are appended, never rewritten.

## What the dataset is for

The spectral, increment and tail metrics (`spectrum_l2`, `increment_w1`,
`increment_w1_by_separation`, `increment_flatness`, `energy_distance`, `tail_index`,
`tail_exceedance`) could show only that their numbers move under damage, because no dataset in
the repository had a known increment law. This dataset gives them answers known before the run:
Gaussian increments of exactly known variance at every separation, non-Gaussian fields with an
exact flatness at every separation, a heavy tail of known index, a known anisotropy, and a known
correlation in time. It is the reference the catalog's tail, phase, anisotropy and correlated-noise
clusters (G2, G3, G5, G10) and the degradations X1, X2, X4 and X6 were waiting for, and the
stationary null of spec 04, Option A3. It was specified in
`dataset_specs/09_random_fields_known_statistics.md` and built as step 10 of
`dataset_specs/BUILD_ORDER.md`.

## How it is treated

Nothing is stored. The reader `RandomField` (`fmeval/data/analytic.py`, registered as
`random_field`) is a `ClosedFormTrajectory` on the unit square, periodic on both axes, with the
fields `density`, `velocity` and `vorticity` and no pressure. Every frame filters unit white
noise from `derive_rng(seed, "random_field", frame, field)` by a transfer function built by
`band_transfer`, through `_apply_filter`. The reader options are `slopes` and `k_break` (the
spectrum), `k_min` and `k_max` (the band), `anisotropy`, `density_sigma` and `transform`
(`none`, `hermite2`, `exp`), `velocity_rms`, `multifractal_lambda`, `tau` and `tau_exponent`,
`spikes` (`{fraction, alpha, floor}`) and `seed`, plus the generic `candidate`. The one
configuration, `configs/dataset/random_field.yaml`, is spec 09's Gaussian null: 12 independent
frames on 256² cells with a shell spectrum of slope 5/3 below k = 32 and 3 above, on the band
4 ≤ |k| ≤ 120. The other families are reader overrides listed on the page.

## What part is evaluated

Decided by the step-10 agent, following Kareem's rule of 2026-11-26 (`docs/recipes/add-a-dataset.md`,
step 3). Every frame is an independent draw, so every frame is an independent sample and there
is no developed-flow window, transient or stride to choose; only the grid and the number of
frames matter. Nothing is stored, so the disk used is zero.

- **Grid: 256².** It is the analysis grid of every kinet run and the grid of the registered
  `tail_index` order k = 256, whose Gaussian value 0.0928 is the known answer. A coarser grid
  would cut the cost of the persistence metrics but change that answer and the calibration's
  room on the band.
- **Frames: 12.** The per-frame rank statistics then rest on 12 independent samples, as many as
  the 161-frame default window of `kinet_re5e4` holds (7 to 12, at an autocorrelation time of 13
  to 23 frames). At 256² one frame measures the Gaussian answers tightly: the flatness scatters
  by about 0.03 per frame and the Hill estimate by 0.0027, so 12 frames give standard errors of
  about 0.01 and 0.0008, well inside the tests' tolerances of 0.08 and 0.004. More frames would
  add cost faster than information.
- **Families run by default: the Gaussian null only.** The heavy-tailed families are compared as
  frame averages and need more independent frames: the Hermite and log-normal flatness and the
  multifractal flatness need about 48 frames for 8% to 12% (a per-frame spread of 10% to 22%),
  and the Pareto tail index about 24 frames for 7% (a per-frame spread of 7% to 10%). Their
  override lines on the page and in the configuration set those frame counts.
- **Measured cost per frame** on a Perlmutter login node, default ladder (91 variants), all
  three fields, from `fmeval.pipeline.run` on one frame: `mse` 1 s, of which 0.04 s is the
  metric and the rest the degradations; `increment_flatness` 10 s with its curves;
  `increment_w1_by_separation` 23 s; `energy_distance` 51 s; `wasserstein` (density, the
  positive field) 13 s; `persistence_distance` (density and vorticity) 142 s;
  `persistence_wasserstein` (density and vorticity) more than 30 min, after which the
  measurement was stopped. The other deterministic metrics measured (`h1_seminorm` 3 s,
  `h_minus_one` 1.6 s, `increment_w1` 4 s, and ten more below 1 s each) come to about 1.7 min
  per frame; `spectrum_l2`, `spectral_energy_flux`, `tail_index`, `tail_exceedance` and `vrmse`
  were not timed singly, and about 2 min per frame for all of them together is an estimate.
- **Projected full panel:** at 12 frames, about 25 min without the two persistence metrics,
  about 53 min with `persistence_distance`, and more than 6 h with `persistence_wasserstein`,
  which alone sets the time. Fewer frames would not fix that, and 12 is already the fewest that
  match the kinet window's independent samples; the remedy belongs to that metric (a coarser
  analysis grid for it, or a cheaper diagram distance), an open point below.

## Decisions and why

1. **A new subclass of `ClosedFormTrajectory`, not options on an existing reader** (decided in
   spec 09 by its agent and kept by the step-10 agent). Kareem's rule of 2026-11-26 asks for an
   option on an existing reader first. `synthetic_ensemble` declares an ensemble, so a
   deterministic metric would score its member mean, not the field. `advecting_blobs` already
   draws a static Gaussian background, but it has no frame-to-frame draw, no time correlation,
   no transforms and a pressure field the random fields must not have; giving it all of these
   would have made every random-field configuration a population of zero-amplitude features.
   To reverse, move the options onto `AdvectingBlobs` and its `background`.
2. **The draw is the existing `_apply_filter` on seeded white noise, and the spectrum code is
   shared with `advecting_blobs`** (the draw decided by the coordinating session in
   `BUILD_ORDER.md`, "one random-field draw"; the sharing by the step-10 agent). The spectrum
   and the normalisation that `AdvectingBlobs` built inline for its background are now the
   module function `band_transfer`, which both readers call; the per-axis stretch for the
   anisotropic family was added as an optional argument of `wavenumber_magnitude`
   (`fmeval/wavenumbers.py`), so the repository keeps one definition of |k|. The spectral
   Biot–Savart inversion `AdvectingBlobs` used is now the module function `biot_savart`, which
   both readers call. Both moves keep `advecting_blobs` bitwise unchanged: the arithmetic is the
   same operations in the same order, and its tests, which pin the defaults bit for bit, pass.
   No `gaussian_random_field` function was written. To reverse, inline the two functions back
   into `AdvectingBlobs`.
3. **One spectrum serves density and velocity** (the step-10 agent; spec 09 left it open).
   Spec 09's intermittent configuration wanted a Matérn density and a power-law velocity. The
   flatness targets of Eqs. (8), (9) and (11) of spec 09 are exact for any spectrum, so a second
   spectrum option would add code and no known answer. With the Matérn spectrum for both, the
   multifractal velocity's exact flatness still varies with separation (4.9 at one cell to 3.8
   at 64 on 256 × 192, measured from Eq. 11), so the intermittent family loses nothing it was
   built to test. To reverse, add a velocity `slopes` and `k_break` and pass them to a second
   `band_transfer` call.
4. **The spectrum is one smoothly broken power law** (the step-10 agent). Spec 09 proposed a
   power law, a sharply broken power law and a Matérn form as three options. The per-mode
   variance `k^-(beta_1 + 1) (1 + k²/k_b²)^(-(beta_2 - beta_1)/2)` is all three: one slope is a
   power law, two slopes a power law broken at k_b, and slopes (−1, 2ν + 1) exactly the Matérn
   density of Porcu et al. (2023), Eq. 23. The break is smooth rather than sharp, which changes
   no test, since every target is computed from the reader's own transfer function. To reverse,
   add a sharp-break branch to `band_transfer`.
5. **The multifractal construction applies to the velocity and vorticity only, and its scale
   is the box** (the step-10 agent). The intermittent family is a log-normal density beside a
   multifractal velocity, as spec 09 proposed, so the density keeps its own transform; the
   vorticity, being a scalar, carries the scalar target of Eq. (11). Spec 09's
   `multifractal_scale` option was dropped, its default (the box) being the only value it used.
   A time-correlated multifractal field is refused: the recursion of Eq. (7) would mix
   independent chaos fields, whose law Eq. (11) does not describe.
6. **Pareto spikes are a reader option, not the X4 `pareto_spikes` degradation** (the step-10
   agent). Spec 09 assigned them to X4, which is not built; building a degradation bundle with a
   card and calibration was outside this step, and the reader option is about ten lines through
   the candidate mechanism or the reader itself. The spikes are positive only, so the density
   stays positive; each spike still makes increments of both signs. **When X4 is built, delete
   the reader option** so the spike law has one definition. The fraction used is 2/√M, the
   catalog's G2 margin recorded in `BUILD_ORDER.md`, step 10 (spec 09 measured the estimate
   failing at 1/(2√M)), and the floor must exceed the largest Gaussian increment; the test
   checks both. The reader does not refuse a smaller fraction, since that is a condition of the
   Hill estimator, not of the field.
7. **Every frame is an Ornstein–Uhlenbeck step, and `tau = 0` is the same recursion with zero
   correlation** (spec 09's design, the step-10 agent's implementation). With `tau = 0` a frame
   is drawn directly at its index; with `tau > 0` the reader steps forward from the last frame
   read and restarts from frame 0 when an earlier frame is asked for. `tau = inf` holds the
   first frame, which is the persistence candidate.
8. **One configuration, the other families as overrides** (the step-10 agent). Spec 09
   proposed four configurations. The families differ only in reader options, and a
   configuration states a key only to change it, so each would have been a list of overrides.
   A family that is registered as evidence needs its own configuration, because the claim label
   is keyed by configuration name; add it then.
9. **Not registered as evidence, and `docs/decisions.md` not edited** (the coordinating session,
   by instruction for this step). `BUILD_ORDER.md`, "The task", says every dataset built there
   is admitted with a claim label (Kareem, 2026-11-26), and issue 044 (the run seed reaching
   the reader) should be settled first.

## Log entries

### 2026-11-26: built (step 10), by the step-10 agent

- Code: `fmeval/data/analytic.py` (`band_transfer`, `biot_savart`, `RandomField`;
  `AdvectingBlobs` now calls the two functions), `fmeval/wavenumbers.py` (the `stretch`
  argument of `wavenumber_magnitude`), `tests/analytic_fields.py` (`gaussian_mean_square`, the
  mean and spread of a Gaussian field's mean square), `tests/test_analytic_datasets.py` (nine
  tests, thirteen cases), `configs/dataset/random_field.yaml`, `docs/datasets/random_field.md`
  and its row in `docs/datasets/README.md`.
- Verified through `fmeval.pipeline.run`: the spectrum shapes against independent formulas; the
  velocity solenoidal and its curl equal to the vorticity to 1e-12; the increment variance along
  each axis (isotropic, and anisotropic with a = 2) within four exact standard errors; flatness
  3 on all three fields within 0.08; `increment_w1` between two Gaussian fields within 6%; the
  Hill population value 0.0928 within 0.004; the Pareto tail index at α = 2 and 4 within 7%;
  the Hermite, log-normal and multifractal flatness at every separation within 8%, 12% and 8%
  of 48-frame means; the Ornstein–Uhlenbeck lag correlation within four standard errors per
  frame; flatness 3 on every level of the default ladder's twelve linear operators. The
  tolerances come from measurements over several seeds, stated in each docstring.
- Evaluated part chosen (12 frames on 256², the Gaussian null by default) from per-frame costs
  measured with `fmeval.pipeline.run` on one frame of the default ladder; section "What part is
  evaluated".
- Not verified: the energy distance of spec 09 Eq. (6) and the frequency bias of
  `tail_exceedance`, which no test asserts; the calibration on the 256² configuration beyond
  three smoke runs (default ladder with 33 frames before the frame count was set to 12, 6 min for
  four metrics; the intermittent override on the quick ladder, 38 s; a seed-and-amplitude
  candidate, 4 s); the dynamics figures, which were not drawn.

### 2026-11-27: registered as evidence (registration agent)

- **Registered:** `random_field` (`{periodic: true, ensemble: false}`) in `evidence_datasets`
  and `evidence_dataset_properties` of `configs/cards/default.yaml`. Kareem decided the rule on
  2026-11-26 (`dataset_specs/BUILD_ORDER.md`, "The task" and decision 9: every dataset built in
  that plan is an evaluation dataset, admitted to `evidence_datasets` with a label naming the
  kind of claim it supports); the agent chose the label.
- **Label** (completes "n frames of ..." in a card's run summary): "a known-statistics null:
  independent Gaussian random fields of a prescribed spectrum, whose increment statistics are
  known exactly, and nothing about turbulence". Only the Gaussian null is registered; each other
  family is an override of this configuration and would need its own configuration to carry its
  own label (decision 8).
- **Window:** the configuration's 12 independent frames on 256^2 (section "What part is
  evaluated"); nothing needs a command-line setting.
- **Issue 044 still open.** `BUILD_ORDER.md` step 10 listed issue 044 (the run seed does not
  reach the reader) before registration. Registration was done under Kareem's rule,
  because it produces no number; the issue matters when evidence is produced, since a card would
  then state the run seed while the draw used the reader's own seed 0, as on the
  `synthetic_ensemble` cards. Supersedes decision 9.
- **Not done:** no metric was run on it for a card; every metric card's *Across the experiments*
  table shows it as *not yet run* or *not applicable* with the reason (`python -m fmeval.cards
  catalog`). Producing that evidence is its own step in `BUILD_ORDER.md` and needs compute.

### 2026-11-27: issue 044 closed with no change (step-32 agent)

- **Decision.** Kareem, 2026-11-27: "The reader does not need to know the seed used to generate
  the data" (decision 14 of `dataset_specs/BUILD_ORDER.md`). The reader keeps its own `seed`
  option, which `run_meta.json` records under `reader_options`; the run seed reaches the
  degradation operators only. Another draw of the null is another reader seed
  (`+dataset.reader.seed=<n>`).
- **Done.** Issue 044 deleted with its row in `issues/README.md`, and every reference that said
  something waited on it rewritten to state the decision. No code, configuration or card number
  changed.

### 2026-11-30: the page brought to the dataset-page standard, with stills and no video (page agent)

- **Reorganised** `docs/datasets/random_field.md` into the five standard sections of step 6 of
  `docs/recipes/add-a-dataset.md`, followed by the existing "Equations" and "What the tests
  assert" (with its "Boundaries" paragraph) and a new "References". The old "Configurations"
  section moved under "How it was generated" as "### Configurations", its row linked to the
  configuration on GitHub; the overrides table gained a middle column, "What it sets", stating
  each family's defining parameters; the candidate and "What part is evaluated" paragraphs moved
  with it unchanged. Two scripts
  (`/pscratch/sd/k/khegazy/tmp_dataset_pages/rf_src/compare.py` and `compare2.py`, against the
  previous text saved at `/pscratch/sd/k/khegazy/tmp_dataset_pages/rf_src/random_field_old.md`)
  found no number, backticked name, link or equation lost; every old paragraph survives verbatim
  except the four changed on purpose: the first paragraph of "The problem" (below), the
  configuration row ("(of density and velocity)" and the link added), the line introducing the
  overrides table (lengthened) and the overrides table (the new column).
- **Corrected wording, no number changed:**
  - "the kinet flows decay" in "The problem" became "the kinet flows decay, or, in the forced run
    of forced stationary two-dimensional turbulence, are known only through scaling laws". The
    forced run `kinet_forced_re40k` is stationary (`docs/datasets/forced_turbulence_2d.md`), and
    spec 09, Sect. 4, Option C says its statistics are known only as scaling laws. The claim the
    sentence makes, that no flow has a known increment law, is unchanged.
  - "shell spectrum $k^{-5/3}$ ..." in the configuration row now says "(of density and
    velocity)": the vorticity's transfer function is $2\pi\lvert\mathbf k\rvert T$
    (`RandomField.__init__`), so its shell spectrum is $k^2$ times the stated one.
  - Three terms are now defined where first used: "increment", "flatness" and "Hill estimate".
- **Written new:** a paragraph saying the dataset is a null with known statistics, not a flow;
  "What it tests", a table of statistic, metric, family and status (asserted or only derived),
  from this log ("What the dataset is for", decisions, open points), spec 09 (Sects. 1, 3.2–3.9,
  8) and `tests/test_analytic_datasets.py`; "Why this is the right test" and its limits, from the
  same and `CLAUDE.md` ("Evaluation protocol"), including the comparison with the
  `gaussian_impostor` degradation (`degradations/gaussian_impostor/degradation.py`; spec 09,
  Sects. 3.1 and 3.8); the key-variables table of "How it was generated", each row checked
  against `RandomField` and `band_transfer` in `fmeval/data/analytic.py` and the configuration;
  "The dynamics"; the references.
- **Gaps filled, with sources opened this session:**
  - Porcu, Bevilacqua, Schaback and Oates (2023), arXiv:2303.02759 on ar5iv: Eq. 9 and Eq. 23
    are the Matérn correlation and its spectral density in $d$ dimensions,
    $\propto (1 + \alpha^2 z^2)^{-(\nu + d/2)}$, as the page cites them.
  - Lakhal, Ponson, Benzaquen and Bouchaud, arXiv:2310.01927 on ar5iv: Eq. 2 (the fractional
    operator on white noise), Eq. 3 (the volatility's correlations), Eq. 4
    ($\zeta_q = qH - \tfrac{\lambda}{2}q(q-2)$), and the text's $C_\omega \approx -\lambda\log$,
    $\lambda$ multiplying the logarithm. The arXiv page states no journal reference; the page
    keeps spec 09's (Phys. Rev. Research 7, L012003), not checked.
  - Bacry, Delour and Muzy, arXiv:cond-mat/0005405 on ar5iv: Eqs. 7–10 (the walk and the
    covariance $\lambda^2\ln\rho$), 12 and 13, as cited. The journal reference is spec 09's, not
    checked.
  - Peyré and Cuturi, arXiv:1803.00567 on ar5iv: Remark 2.30, Eq. 2.36, $W_p$ on the line as
    the $L^p$ distance between quantile functions; the source of the Gaussian $W_1$ answer.
  - Boucheron and Thomas (2015), arXiv:1503.05077 on ar5iv: Sect. 1 (the Hill estimator) and
    Remark 3.4 (for a pure Pareto law, $k\hat\gamma(k)/\gamma$ is gamma of shape $k$, scale 1).
    This is the page's citation for the Hill estimate's mean $1/\alpha$ on spikes; the mean is
    our step from the gamma law, which the remark does not state in words.
  - Gillespie (1996), the published article as copied at zenodo.org/records/1233795 (PDF saved
    to `/pscratch/sd/k/khegazy/tmp_dataset_pages/rf_src/gillespie.pdf`, text extracted with
    Ghostscript): Eq. 1.10 (also Eq. 3.5a), the exact Ornstein–Uhlenbeck update for any step,
    which is Eq. (3) of the page with the stationary variance $c\tau/2$ set to the mode's.
    Spec 09 had read only its abstract.
  - Bishop, Oughton, Parashar and Perrott (2026), arXiv:2602.02865v2 (PDF saved to
    `/pscratch/sd/k/khegazy/tmp_dataset_pages/rf_src/bishop.pdf`, text extracted with
    Ghostscript): Sect. I states that $E(k) \propto k^{-\beta}$ gives $S_2 \propto
    \ell^{\beta - 1}$ for $1 < \beta < 3$. Cited for the continuum relation, which spec 09 had
    derived itself. The classical source, Babiano, Basdevant and Sadourny (1985, J. Atmos. Sci.
    42, 941–949), could not be opened (the publisher returned 403), and a NASA report with the
    same relation was a scan without text; neither is cited.
- **Computed for the page** (script
  `/pscratch/sd/k/khegazy/tmp_dataset_pages/rf_src/check.py`, and two one-line checks with the
  reader):
  - the Hill population value at $k = 256$, $n = 65\,536$, by quadrature: 0.092795, confirming
    spec 09's 0.0928;
  - the density's $S_2(\ell)/2C(0)$ from spec 09, Eq. 3, on the reader's transfer function:
    0.048, 0.1417, 0.3281, 0.6287, 0.9765, 1.0976, 0.9321, 0.9709 at $\ell = 1, 2, \dots, 128$
    cells, the same along $x$ and $y$, so local log-slopes of 1.56, 1.21, 0.94, 0.64, 0.17,
    $-0.24$ and 0.06 between successive octaves: no $r^{2/3}$ range on this band;
  - the correlation between successive density frames of the configuration: $-0.073$ to $0.127$,
    root mean square 0.058, against $(\sum T^4)^{1/2}/\sum T^2 = 0.049$ expected between
    independent draws (about 410 effective modes);
  - the density's standard deviation per frame, 0.0457 to 0.0539 over the 12 frames.
- **The figures, and why no video.** The configuration's frames are independent draws:
  `RandomField._noise` seeds frame $n$ with `derive_rng(seed, "random_field", n, field)`, and
  with `tau` 0 nothing carries from one frame to the next (`decay` is zero). A video of the 12
  frames would show 12 unrelated pictures at about one a second, which the five stills show as
  well, so none was made. `python -m fmeval.cards dynamics random_field` drew
  `docs/datasets/_generated/random_field_{density,velocity_x,velocity_y,vorticity}.png` with
  their JSON (frames 0, 2, 5, 8 and 11; density colour range $[0.79, 1.19]$); the page embeds the
  density and names the others. The tool titles them "at 5 times" and labels the panels
  "t = ..."; the caption says that these are frame indices of independent draws. The figures are
  computed, so nothing was written to scratch or CFS for them. **To reverse:** the only family
  with correlated frames is the stationary one (`tau` 8), whose modes relax in place without
  moving; `python -m fmeval.cards dynamics random_field --video density --override
  +dataset.reader.tau=8 --override dataset.reader.n_frames=201 --override
  dataset.reader.t_end=200` should draw it (not run), captioned as a stationary random process in
  which nothing is transported. The coordinator may put it to the owner.
- **Not verified:** the journal versions of every arXiv source above; the energy distance,
  `tail_exceedance` and `spectrum_l2` answers the page lists as derived but not asserted (as
  before).

## Open points

1. A configuration per family, each with its own `evidence_datasets` label, if the other
   families are to be cited.
2. Spec 09's Eq. (6) (`energy_distance`), the `tail_exceedance` bias with spikes and the
   expected `spectrum_l2` floor between two draws are derived but not asserted.
3. The Pareto option should move to the X4 `pareto_spikes` degradation when that is built.
4. The still figures are drawn (entry of 2026-11-30); there is no video, by the page agent's
   choice, which the owner may reverse (that entry, "The figures, and why no video").
5. `persistence_wasserstein` costs more than 30 min per 256² frame on the default ladder, so the
   full panel takes more than 6 h on 12 frames; whether to run it on a coarser analysis grid
   here is the team's call. Its exact per-frame cost was not measured to the end.

### 2026-11-30: the solver named NeurDE in passing (rename agent)

- **Why.** Kareem, 2026-11-30: "Make sure the simulated datasets say with what code they were generated from. For kinet, use NeurDE, I will be changing the repo name from kinet to NeurDE." The page's prose now calls the solver NeurDE. Identifiers keep `kinet`,
  because renaming them would break configurations, commands, data paths and links: configuration
  names, the readers, the converter, data paths, `kinet_runs/`, module paths such as
  `kinet/reference/...`, and anything in backticks. The repository is linked as `khegazy/kinet`,
  which GitHub redirects after a rename. `## How it was generated` says once, in the same sentence
  as every other page, that NeurDE was previously named kinet and which names keep the old one.
- **What changed.** The page is computed and names no generating code. It named the solver in
  passing twice, "the kinet flows" and "every kinet analysis"; both now say NeurDE, and the
  one-sentence note on the old name sits where it is first named in `## How it was generated`,
  under "What part is evaluated".
- **Verified:** a script compared the page before and after: every number, link and backticked
  token survives; the default test suite, `python -m fmeval.cards check --all` and
  `mkdocs build --strict` pass. No number changed.

### 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The four stills redrawn; the configuration is tested on the stored $256^2$ grid, so the numbers are unchanged but for round-off in the recomputed vorticity's mean. The caption now names the grid as the tested one. The owner has been asked whether he wants a side-by-side still here; none was drawn, because no second field is scored against a frame of this configuration.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).
