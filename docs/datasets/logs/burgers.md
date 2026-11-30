# Log: viscous Burgers' equation (periodic, one-dimensional)

This log records why the `burgers` dataset is in its current form, for the next agent who
changes it. Its public page is `docs/datasets/burgers.md`. Entries are appended, never
rewritten.

## What the dataset is for

The pointwise norms come from numerical analysis, whose standard experiment is a scheme run on
a sequence of refined grids against an exact solution, with the observed order of accuracy
read from the errors (Roy 2005, Eq. 8). Nothing in the repository did this.
`dataset_specs/02_grid_refinement_known_solution.md`, Sect. 4.5, specified Burgers with the
Cole–Hopf solution, and its Sect. 6 put it first because it proves the observed-order path
with no solver. Build-order step 5 built it. Issue 126 holds the analysis-side computation.

## How it is treated

Nothing is stored. The reader `Burgers` (`fmeval/data/analytic.py`, registered as `burgers`)
is a `ClosedFormTrajectory` on the periodic $[0, 2\pi)$, one field, `velocity` (one channel on
a one-dimensional grid, as `sod_shock_tube` stores it). Options: `nu` (default 0.1), `scheme`
(`exact` or `central`), and the generic `grid`, `n_frames`, `t_start`, `t_end`, `candidate`.
The closed form is the Fourier–Bessel series of the page's Equation (2): the Cole–Hopf
transformation from Gesztesy and Holden (1998, Lemma 3.1, read on ar5iv), the Bessel
expansion from DLMF 10.35.2 (read); the series is spec 02's author's derivation, re-derived.
The configuration `configs/dataset/burgers.yaml` states nothing beyond the defaults.

## What part is evaluated

Decided by the agent on 2026-11-27 under step 3 of `docs/recipes/add-a-dataset.md`; Kareem may
override it. The frames are deterministic, so each is one known answer, not a sample.

- **Grid: 256 cells, native analysis grid.** The default ladder's largest translation is 16
  cells, a sixteenth of the domain; on 64 cells it would be a quarter. The grid sequence is not
  the default: it is four runs with `+dataset.reader.grid=[64],[128],[256],[512]`, each at its
  own resolution, since remapping onto a common grid would add a remap error to the order
  (spec 02, Sect. 3, rule 1). `analysis_grid.resolution` is left at its default, the native
  grid.
- **Window: 4 frames, $t = 0.5$, 1, 1.5, 2** (spec 02's 0.5, 1 and 2, evenly spaced). The front
  at $x = 0$ steepens through the window, and the error of the scheme peaks near $t = 1.5$.
- **Measured costs** on a Perlmutter login node, results under
  `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/burgers/`:
  - the 20 metrics that produce rows on a one-dimensional velocity, default ladder (86 of 91
    levels; `translate_y` has no y axis), all 4 frames: 14 s wall, 4.2 s of it in the pipeline
    (`ladder.log`); the slowest are `spectral_energy_flux` (1.7 s summed) and `tail_index`
    (0.17 s);
  - `rmse` and `max_error` against the scheme on 64, 128, 256 and 512 cells, one Hydra
    multirun of four jobs: 6.1 s wall (`sequence/run.log`).
  Nothing is stored, so no disk is used. The whole set is cheap, so it is kept whole.

## Decisions and why

1. **A new reader, not an option on an existing one** (agent). The existing one-dimensional
   reader is Sod's, an Euler solution on a bounded domain; none of the readers is a viscous
   scalar equation. The class is the constructor, one closed form and the scheme.
2. **The candidate is a numerical scheme on the reader's own cells, not the exact solution
   sampled differently** (agent; the task offered both). Sampling the exact solution as cell
   averages against point values gives order 2 too, but only the midpoint rule's, and tests no
   solver; a scheme gives numerical analysis's standard figure and is the degraded-solver
   candidate of `dataset_specs/05_initial_conditions_and_degraded_solver_runs.md` in miniature.
   It costs about the same code: one option, a right-hand side of two lines and one call to
   `scipy.integrate.solve_ivp`.
3. **Second-order centred differences in space, time integrated to tolerance** (agent). The
   method of lines with DOP853 at `rtol = 1e-10` makes the time error (7e-12 at $t = 2$ on 512
   cells, against a run at `rtol = 1e-13`) negligible against the spatial one (5e-5), so the
   observed order is the spatial order alone, without tying the time step to the grid.
   A first-order upwind scheme was not added: one known order proves the path, and a second
   scheme is a second option to maintain. It would be a one-line change of the flux.
4. **$\nu = 0.1$, refused below 0.05** (agent; $\nu = 0.1$ is spec 02's choice). The series
   cancels: its round-off grows as $\epsilon\,e^{1/\nu}$. Measured against $-\sin x$ at
   $t = 0$: 1.3e-12 at 0.1, 2.1e-8 at 0.05, 7e-4 at 0.03; against a heat-kernel quadrature of
   the same transformation at $t = 0.5$: 5e-13, 9e-9, 1e-3. Smaller viscosities need the
   integral form instead of the series. Reverse by lowering `MIN_NU` with an integral
   evaluation.
5. **60 Fourier modes** (agent). At $\nu = 0.05$, $I_{60}(10)/I_0(10) = 6 \times 10^{-44}$.
6. **The frames are computed per read** (agent). The scheme is integrated from $t = 0$ at
   every read (0.36 s to $t = 2$ on 512 cells), so `solution(time)` stays a function of time,
   as in every other reader, rather than caching frames.
7. **The observed order is computed in the test, not in the analysis** (agent, by
   instruction). See open point 1.

## Log entries

**2026-11-27, agent (build-order step 5).**

- Code: the reader `Burgers` in `fmeval/data/analytic.py`; `configs/dataset/burgers.yaml`;
  the page `docs/datasets/burgers.md` and its row in `docs/datasets/README.md`; the dynamics
  figure `docs/datasets/_generated/burgers.{png,json}`, drawn by
  `python -m fmeval.cards dynamics burgers`.
- Verified before the tests: Equation (2) against a direct quadrature of the Cole–Hopf
  heat-kernel integral at 16 points and $t = 0.5$, 1, 2 (largest difference 4.8e-13).
- Tests in `tests/test_analytic_datasets.py`: the start is $-\sin x$ (1e-11 at $\nu = 0.1$,
  1e-7 at 0.05); the residual of Equation (1) by centred differences on 512 and 1024 cells falls
  by 4 (measured 3.994 to 3.9995) at $t = 0.5$, 1, 2; the observed order of `rmse` and
  `max_error` through `pipeline.run` on 64 to 512 cells (measured 1.93 to 2.02, then within
  0.006 of 2; asserted 0.1 and 0.01); six refusals.
- Smoke runs, results above: the default-ladder panel and the grid-sequence multirun. Metrics
  without rows: `wasserstein` (density only), `persistence_distance` and
  `persistence_wasserstein` (density and vorticity), `enstrophy` and `palinstrophy`
  (vorticity, which a one-dimensional grid does not have), the six shock metrics (pressure), and
  every ensemble metric (one realisation). `increment_flatness` and `tail_index` give NaN on
  4 and 12 of 344 rows.
- Calibration (`data/calibration.csv` of the ladder run): characteristic scale 208 of 256
  cells, spread 0.11; half the energy at $k = 1$, 90% by 1.5, 99% by 3.9. So the ideal low-pass
  levels 3 and 4 repeat level 2, Butterworth low-pass level 4 repeats 3, both high-pass level 2
  repeats 1, ideal high-pass levels 1 and 2 and `coarsen_bandlimited` levels 1 and 2 change
  nothing. A property of a single steepening sine, not a fault.
- Not verified: Hopf (1950) and Cole (1951).

### 2026-11-27: registered as evidence (registration agent)

- **Registered:** `burgers` (`{periodic: true, ensemble: false}`) in `evidence_datasets` and
  `evidence_dataset_properties` of `configs/cards/default.yaml`. Kareem decided the rule on
  2026-11-26 (`dataset_specs/BUILD_ORDER.md`, "The task" and decision 9: every dataset built in
  that plan is an evaluation dataset, admitted to `evidence_datasets` with a label naming the
  kind of claim it supports); the agent chose the label.
- **Label** (completes "n frames of ..." in a card's run summary): "an analytic check: the exact
  Cole-Hopf solution of one-dimensional viscous Burgers' equation, a steepening front smoothed
  by viscosity, and nothing about turbulence".
- **Window:** the reader's defaults, kept whole: four frames, t = 0.5 to 2, on 256 cells at the
  native resolution. The grid sequence of the observed order is a multirun of overrides and
  stays so; nothing computes the order from rows yet (issue 126).
- **Not done:** no metric was run on it for a card; every metric card's *Across the experiments*
  table shows it as *not yet run* or *not applicable* with the reason (`python -m fmeval.cards
  catalog`). Producing that evidence is its own step in `BUILD_ORDER.md` and needs compute.

### 2026-11-27: the observed order computed by the analysis (step-32 agent)

- **What changed.** `fmeval.analysis.observed_order` takes the rows of the sequence's runs
  (`fmeval.io.load_runs` of the four folders) and returns p of Equation (4) per metric, field
  and time for each pair of successive grids, with `ratio` and `order_change`, the change of p
  from the next coarser pair, so the asymptotic range is read rather than assumed. The test of
  the central scheme now reads the order from it rather than computing it itself. `ROW_KEYS`
  did not gain `param_resolution`: the order is computed from the concatenated rows outside
  `analyse`, which still refuses them, now naming `observed_order`, because a grid sequence is
  not one sample.
- **Why, and who decided.** Framework limit 5 of `dataset_specs/BUILD_ORDER.md`, fixed in step
  32 under Kareem's approval of 2026-11-27 (decision 15); the design is this agent's.
- **Verified.** The test's assertions are unchanged and pass. A smoke multirun under
  `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/step32_smoke/burgers` read back
  from its four folders gives 1.93 to 2.02 on (64, 128), 1.997 to 2.005 on (128, 256) and 1.995
  to 2.001 on (256, 512), the values recorded above.
- **Supersedes** open point 1 and the line "nothing computes the order from rows yet" of the
  registration entry.

## Open points

1. No report section or card table shows the observed order; it is a function of the analysis
   that a caller reads.
2. A cell-average sampling option (the alternative of decision 2) and an upwind scheme are not
   built.

### 2026-11-30: the page brought to the dataset-page standard, with a video (page agent)

- **The page** (`docs/datasets/burgers.md`) now opens with the five sections of
  `docs/recipes/add-a-dataset.md`, step 6, in order. Existing text was moved, not rewritten, and
  no number, backticked name or link of the previous version was lost (checked by
  `/pscratch/sd/k/khegazy/tmp_dataset_pages/vortex_work/compare.py` against the previous text,
  saved at `/pscratch/sd/k/khegazy/tmp_dataset_pages/burgers_work/old_page.md`). Moved: the still
  figure and its caption from "The problem" to "The dynamics"; the table "Variations of this
  problem in the repository" and its list of reader overrides to a subsection of "How it was
  generated", the configuration gaining a GitHub link to its file, and the grid-sequence command
  of the configuration's comment block added after it. "Equations", "How it is sampled",
  "Boundaries", "What the evaluation sees" and "References" keep their headings and text;
  equation numbers are unchanged.
- **New:** two paragraphs under "The problem" (where the front forms and when, and that the page
  holds one configuration); "What it tests", from spec 02 (header, Sect. 6), build-order steps 5
  and 32, issue 126 and `configs/cards/default.yaml`; "Why this is the right test" with its
  limits; "How it was generated" with the reader and the candidate scheme, GitHub links to
  `configs/dataset/burgers.yaml`, `fmeval/data/analytic.py` and `tests/test_analytic_datasets.py`,
  and a table of key variables read from `Burgers` and the configuration; the video and its
  caption; references to Burgers (1940) and the arXiv link of Gesztesy and Holden.
- **Gaps filled, each from a source opened on 2026-11-30** (copies under
  `/pscratch/sd/k/khegazy/tmp_dataset_pages/burgers_work/src/` unless stated):
  - Lemma 3.1 and Eqs. 3.1–3.2 (the transformation) and Sect. 1, p. 4 (Burgers introduced the
    equation in 1940 "as a simple model of turbulence"; the volume and pages of Hopf 1950,
    Cole 1951 and Burgers 1940 from the reference list): Gesztesy and Holden 1998, the arXiv PDF
    (`gh1998.pdf`, text by ghostscript in `gh1998.txt`).
  - DLMF 10.35.2, re-read on the DLMF page (not saved).
  - Roy 2005, from the journal copy saved by the isentropic-vortex page agent at
    `/pscratch/sd/k/khegazy/tmp_dataset_pages/src_vortex/roy2005.txt`: the order of accuracy test
    as the most rigorous verification test (Sect. 2.3, p. 134); the asymptotic range (Sect. 2.3.2,
    p. 135); two grids suffice when the exact solution is known (Eq. 6, p. 136); round-off and
    iterative error at least 100 times below the discretisation error (p. 136); exact solutions
    of nonlinear equations are few and simplified (Sect. 2.4, p. 136); Reynolds numbers near
    unity and smooth solutions for manufactured solutions (Sect. 2.5, p. 137), which the page
    applies to this exact solution as its own reasoning; Eq. 8 (p. 140).
  - Our arithmetic and computation, marked as such on the page: the inviscid breaking time
    $t = 1$ by characteristics; the steepest slope $-3.72$ at $t \approx 1.62$, the peak velocity
    0.82 there and 0.37 at $t = 5$, measured on the exact solution on 4096 cells by the reader;
    the Reynolds number on the domain length, about 63.
- **Existing citations.** Verified this session: Gesztesy and Holden 1998 (Lemma 3.1,
  Eqs. 3.1–3.2), DLMF 10.35.2, Roy 2005 Eqs. 5 to 8 (Eq. 7 the $L_\infty$ and $L_2$ norms that
  `max_error` and `rmse` compute, p. 139), and the journal, volume and pages of
  Hopf 1950 and Cole 1951 as Gesztesy and Holden list them (they note that Hopf's printed title
  has a misprint, $\mu$ for $\mu u_{xx}$; the page keeps the corrected form). Not verified: the
  texts of Hopf 1950, Cole 1951 and Burgers 1940 (not opened; the References say so).
- **Wording corrected, no number changed.** "How it is sampled" called $\nu = 0.1$ "a Reynolds
  number of 10 on the domain". With the unit amplitude, $\mathrm{Re} = UL/\nu = 10$ holds for the
  length $L = 1/k = 1$ of the sine, not the domain's $2\pi$ (about 63); spec 02, Sect. 4.5, says
  "Re = 10 on the 2π box", which has the same slip. The page now names the length.
- **The video.**
  `python -m fmeval.cards dynamics burgers --video --override +dataset.reader.t_start=0 --override +dataset.reader.t_end=5 --override +dataset.reader.n_frames=101`
  wrote `docs/datasets/_generated/burgers_dynamics.webm` (61 276 bytes) and its JSON: the exact
  solution (a computed configuration; the reader returns the closed form, not the candidate
  scheme), velocity as a line plot, 101 frames from $t = 0$ to 5, 0.05 apart, a stride of 1, 10
  per second, 10.1 s, VP9, yuv420p, 600 by 500, axis limits $\pm 0.99992$. The reader allows any
  $0 \le$ `t_start` $\le$ `t_end` and any `n_frames` of at least one, and at $t = 0$ the series
  is accurate to 1e-12 (decision 4), so the window was widened to show the steepening (to
  $t \approx 1.6$) and the decay; $t = 5$ was chosen so the decay is clear while the frames stay
  0.05 apart without striding. Nothing evaluated changed, nothing was written to scratch or CFS,
  and it can be redrawn at any time. Two frames were extracted and looked at ($t = 0.8$ and
  4.75).
- **Not changed:** "What the evaluation sees" says the calibration puts "almost all" the
  velocity's energy in the first mode; this log's first entry says half the energy at $k = 1$
  and 90% by 1.5, which on integer wavenumbers is 90% in the first mode. Left as written.

### 2026-11-30: the specification's Reynolds number worded as the page has it (fix agent)

- **Corrected:** `dataset_specs/02_grid_refinement_known_solution.md`, Sect. 4.5, said
  "Re = 10 on the 2π box". With unit amplitude and $\nu = 0.1$ the value 10 holds for the length
  scale $1/k = 1$; on the domain length $2\pi$ it is $2\pi / 0.1 \approx 63$. The specification now
  says so, as this page's "How it was generated" does. No number changed.

### 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The still and the video redrawn with the page's commands; the stored 256 cells are the tested grid, so the numbers are unchanged. Captions now say so; the video lasts 10.1 s.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).
