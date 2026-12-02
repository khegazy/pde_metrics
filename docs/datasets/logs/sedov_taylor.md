# Log: Sedov–Taylor blast wave (cylindrical)

This log records why the `sedov_taylor` dataset is in its current form, for the next agent who
changes it. Its public page is `docs/datasets/sedov_taylor.md`. Entries are appended, never
rewritten.

## What the dataset is for

The six shock metrics share one detector, and before this dataset their only shock was Sod's,
one or two cells on a line (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 1). The
Sedov–Taylor front is a circle, oblique to the grid at every angle in one frame, whose radius
grows as $t^{1/2}$ and whose strength falls as $1/t$; the solution at a later time is a
physically consistent radial displacement, and a blast of another energy a pure size error. It
serves needs (a) and (c) of spec 03, Sect. 2. Spec 03, Sect. 3.1 specified it; build-order
step 7 built it.

## How it is treated

Nothing is stored. The reader `SedovTaylor` (`fmeval/data/analytic.py`, registered as
`sedov_taylor`) is a `ClosedFormTrajectory` on $[0, 2)^2$ with the blast at its centre, Neumann
on both axes, fields `density`, `velocity` and `pressure`. Options: `energy`, `density`
($\rho_0$), `pressure` (ambient, ahead of the front), `gamma` in $(1, 2)$, `time_offset`,
`length`, and the generic `candidate`. The defaults are Kamm and Timmes's (2007) standard
cylindrical case. The configuration `configs/dataset/sedov_taylor.yaml` states nothing beyond
the defaults.

**Sources.** The Kamm–Timmes report's PDF was downloaded but could not be rendered (no PDF text
tool on the login node, and the fetch tool returned the compressed stream). Their public Fortran
implementation, `sedov_library_qp.f90` in `https://cococubed.com/codes/sedov/sedov.tbz`, was read
in full; the formulas in the reader are its general expressions specialised to $j = 2$,
$\omega = 0$, and the equation numbers are those its comments give.

## What part is evaluated

Decided by the agent on 2026-11-27 under step 3 of `docs/recipes/add-a-dataset.md`; Kareem may
override it. The frames are deterministic, so each is one known answer, not a sample.

- **Grid: $128^2$.** The ring holds 268 to 540 flagged cells, every angle sampled, and the shock
  metrics' answers are at cell resolution. The interior profile is smooth on this grid: the
  detector flags nothing behind the front.
- **Window: 4 frames from $t = 0.25$ to $t = 1$.** The front grows from 24 to 48 cells, and
  the post-shock pressure falls by a factor of four, so the frames differ in both radius and
  jump. $t = 1$ is Kamm and Timmes's standard time. A front much smaller than 24 cells is within
  reach of the harsher blurs' widths.
- **Measured costs** on a Perlmutter login node (load about 30), results and logs under
  `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/blast_waves/` (`measure.sh`, `per_metric.py`):
  - every deterministic metric that runs on a bounded domain except the two persistence
    metrics (the pointwise errors, `kinetic_energy` and the six shock metrics; the spectral,
    increment, tail and transport metrics need a periodic domain and are not run), default
    ladder of 91 severity levels, all 4 frames: 21 s wall;
  - `persistence_distance`, default ladder, one frame: 6.4 s wall;
  - `persistence_wasserstein`, default ladder, one frame: did not finish in 600 s (stopped): the input-dependent stall of framework limit 1 in `dataset_specs/BUILD_ORDER.md`, since the same metric scores the reference against its candidate in 0.15 s;
  - every deterministic metric against the time-offset candidate, all 4 frames: 5.7 s wall;
  - one metric on one reference-candidate pair, all three fields: 0.01 to 0.15 s.
  Nothing is stored, so no disk is used. The whole set is cheap except as noted, so it is kept
  whole rather than thinned.

## Decisions and why

1. **The full interior profile is built, not a front with a made-up interior** (agent). The
   parametric solution costs about 75 lines of code with its bisection, validation and energy
   integral, besides docstrings, which is
   little enough under the plan's code rule, and only the full profile is honest to call Sedov.
2. **A new reader, not an option on an existing one** (agent): none of the existing readers is
   a radial Euler solution. The radial geometry it shares with `noh` is one module function,
   `polar`.
3. **$\alpha$ is integrated, not taken from Kamm and Timmes's printed energy** (agent). The
   integral gives 0.9840740 at $\gamma = 1.4$, stable to $10^{-13}$ from 32 to 512 quadrature
   points; the same integral at $j = 3$ reproduces their spherical 0.851072. Their printed
   cylindrical energy 0.311357 and radius 0.75 imply 0.98404, $3.3 \times 10^{-5}$ lower, so the
   front at $t = 1$ is at 0.749994. The default energy is kept as printed so the configuration
   is recognisably theirs. Timmes's driver comments that this energy "should reach r=1 at t=1";
   the integral says 0.75, as the report's Sect. 4.1 (as spec 03 reads it) does.
4. **Bisection in $\log s$** (agent), because near the axis $\lambda \propto s^{(\gamma-1)/(2\gamma)}$
   ($s^{1/7}$ at $\gamma = 1.4$), so a cell at $\lambda = 10^{-3}$ needs $s \approx 10^{-21}$,
   below the resolution of $V$ itself in double precision. Kamm and Timmes used quadruple
   precision for the same reason.
5. **$\gamma$ restricted to $(1, 2)$** (agent). At $\gamma = 2$ the exponents $2/(2 - \gamma)$
   are singular (their removable case $\omega_3$), not coded; above 2 is untested.
6. **The ambient pressure is the stored constant $10^{-6}$** (agent). The similarity solution
   is the zero-pressure limit and the detector needs a positive pressure; the interior is the
   zero-pressure profile. The mismatch is of order $p_0/p_2$, below $10^{-5}$ in the window.
7. **The candidate is a time offset or an energy** (agent), so the front moves by
   $r_2(t + \delta t) - r_2(t)$ or scales by $(E'/E)^{1/4}$ with every jump exact.

## Log entries

**2026-11-27, agent (build-order step 7).**

- Code: the reader `SedovTaylor` and the function `polar` in `fmeval/data/analytic.py`; the
  configuration `configs/dataset/sedov_taylor.yaml`; the page `docs/datasets/sedov_taylor.md`
  and its row in `docs/datasets/README.md`; the dynamics figures, drawn by
  `python -m fmeval.cards dynamics sedov_taylor`, in `docs/datasets/_generated/`.
- Tests in `tests/test_analytic_datasets.py`, at $\gamma = 1.4$ and $5/3$ where they apply: the
  Euler equations (1) behind the front on a radial line of 20000 cells (residual 3e-7 of the
  terms, tolerance 1e-5); mass conservation (3e-8, tolerance 1e-6); the strong-shock flux balance
  at the front with $u_s = dr_2/dt$ (1.1e-8, tolerance 1e-6); $r_2(1) = 0.75$ to 1e-5; the time
  and energy candidates through the pipeline on $128 \times 96$ and $96 \times 160$, as for
  `noh`; six refusals.
- Not verified: the report's own equation numbers (the code's are used).

### 2026-11-27: registered as evidence (registration agent)

- **Registered:** `sedov_taylor` (`{periodic: false, ensemble: false}`, Neumann on both axes)
  in `evidence_datasets` and `evidence_dataset_properties` of `configs/cards/default.yaml`.
  Kareem decided the rule on 2026-11-26 (`dataset_specs/BUILD_ORDER.md`, "The task" and decision
  9: every dataset built in that plan is an evaluation dataset, admitted to `evidence_datasets`
  with a label naming the kind of claim it supports); the agent chose the label.
- **Label** (completes "n frames of ..." in a card's run summary): "an analytic check: the exact
  cylindrical Sedov-Taylor blast wave, a shock oblique to the grid at every angle, and nothing
  about turbulence".
- **Window:** the reader's defaults, kept whole: four frames from t = 0.25 to 1 on 128^2
  (section "What part is evaluated"); nothing needs a command-line setting.
- **Not done:** no metric was run on it for a card; every metric card's *Across the experiments*
  table shows it as *not yet run* or *not applicable* with the reason (`python -m fmeval.cards
  catalog`). Producing that evidence is its own step in `BUILD_ORDER.md` and needs compute.

## Open points

- Schaal and Springel's check of the flagged cell count against $2\pi r_2/\Delta x$ (spec 03,
  Sect. 3.1) is not pinned.

### 2026-11-30: the page brought to the dataset-page standard, with a video (page agent)

- **Reorganised** `docs/datasets/sedov_taylor.md` into the five standard sections of step 6 of
  `docs/recipes/add-a-dataset.md`, followed by the existing "Equations", "How it is sampled",
  "Boundaries", "What the evaluation sees" and "References". "Variations of this problem in the
  repository" and the candidate overrides moved under "How it was generated", the configuration
  linked on GitHub; the pressure figure moved under "The dynamics". A script compared the old and
  new text: no number, backticked name or link was lost, and every old line survives verbatim
  except where text was appended to it or the heading demoted.
- **Written new:** "What it tests" (from this log's "What the dataset is for" and "What part is
  evaluated", spec 03, Sects. 1, 2, 3.1 and 3.8, and build-order step 7); "Why this is the right
  test" with its limits (the same, `CLAUDE.md` "Core problem framing", and the sources below); the
  key-variables table of "How it was generated", each row checked against `SedovTaylor` in
  `fmeval/data/analytic.py` and `configs/dataset/sedov_taylor.yaml`; a paragraph under "The
  problem" on the profile's shape; the video and its description.
- **Gaps filled, with sources opened this session:**
  - Kamm and Timmes (2007), LA-UR-07-2849, downloaded from cococubed.com to scratch and its text
    extracted with Ghostscript (`gs -sDEVICE=txtwrite`), which the first entry's agent lacked.
    Read: Sect. 1 (the constant-density Sedov blast is a "stalwart test case", hard mainly "using
    Cartesian meshes"), Eqs. 1–3, 5, 12–16, 19–38, 54–57 and 61, Sect. 4.1 (the standard
    energies; solutions computed at zone centres; the pressure finite and the density zero on the
    axis; the comparison with Sedov's tables), Table 2 ($h = 0.3729$ near the axis, matching the
    page's axis pressure), Table 4 (cylindrical $\alpha = 0.984041$, spherical 0.851060) and
    Table 5 (cylindrical $r_2 = 0.750000$, $u_2 = 0.3125$, $p_2 = 0.117188$ at $t = 1$, which
    Equations (2) and (3) reproduce).
  - Schaal and Springel (2015), MNRAS 446(4), 3992–4007, arXiv:1407.4117, read in the arXiv PDF
    (Ghostscript text): Sect. 2.3.2 (neighbours "along the shock direction"), Sect. 2.3.3 (the
    shock zone's "typical thickness of 3–4 cells") and Sect. 3.1 with Fig. 1 (their finder's
    surface validated on three-dimensional Sedov blasts). Journal, volume, issue, pages and DOI
    from the Crossref record.
  - Our arithmetic, marked on the page: the front's radius and speed at the video's first and
    last times (0.095 and 0.949; 2.96 and 0.30) and the time it would reach the edge, 1.778,
    from `SedovTaylor.front`.
- **The energy constant, checked a second way.** The report's equation numbers differ from the
  code's that the page and the reader's docstring use (report: $V_2$ Eq. 5, $V_0$ Eq. 61,
  exponents and combinations Eqs. 19–29, $x_1$ to $x_4$ Eqs. 30–33, $\lambda, f, g, h$ Eqs. 34
  and 36–38, $\alpha$ Eq. 54; Eq. 57 agrees). The page keeps the code's numbers, as it labels
  them, and adds the report's. The report's Eq. 54 at $j = 2$, $C_0 = 2\pi$ is the page's
  Equation (6). A scratch script
  (`/pscratch/sd/k/khegazy/tmp_dataset_pages/sedov_work/scripts/alpha_check.py`, not committed)
  integrated Eq. 54 from the report's general Eqs. 19–38 over $\log(cV - 1)$ with SciPy's
  adaptive `quad`: 0.9840740168800456 at $j = 2$ (the reader's 0.9840740168800594) and
  0.8510718547582286 at $j = 3$. So the repository's integral matches the report's spherical
  energy 0.851072 but lies above both of the report's tabulated $\alpha$ (by $3.3 \times 10^{-5}$
  cylindrical and $1.2 \times 10^{-5}$ spherical). The cylindrical energy 0.311357 is
  consistent with their tabulated 0.984041, which is decision 3's finding from the other side.
  The page's sentence that the integral at $j = 3$ "reproduces Kamm and Timmes's spherical value
  0.851072" is kept: that value is their spherical energy, not their tabulated $\alpha$, and the
  page now says so in an added paragraph and a row of "Values". Why their table is low was not
  found.
- **Existing citations.** Verified this session against the report: Eqs. 1–3, 12–13, 14–16 and
  57 as the page cites them, the standard energies and radii of Sect. 4.1, and that the report
  reproduces Sedov's (1959) tables. Not verified: Taylor (1950), whose publisher refused an
  automated reader (HTTP 403 and a challenge page); only its volume, issue and pages were checked
  against Crossref, and the page's statements from it (self-similarity, the use for the first
  atomic explosion) stay on the spec author's reading, as the References say. Sedov (1959) not
  opened. The code's equation numbers (Eqs. 29–47) were not re-read in `sedov_library_qp.f90`.
- **The video.**
  `python -m fmeval.cards dynamics sedov_taylor --video density --override +dataset.reader.t_start=0.016 --override +dataset.reader.t_end=1.6 --override +dataset.reader.n_frames=100`
  wrote `docs/datasets/_generated/sedov_taylor_dynamics.webm` (115 088 bytes) and its JSON: the
  exact solution (a computed configuration), density, 100 frames from $t = 0.016$ to 1.6, 0.016
  apart, a stride of 1, 10 per second, 10.0 s, VP9, yuv420p, 600 by 500, colour range
  $[4.2 \times 10^{-10}, 5.9991]$. The reader accepts any positive `t_start` and any window whose
  front stays inside the domain (to $t = 1.778$), so the window was widened from a front of 6
  cells to one of 61, stopping short of the edge. Density was chosen over pressure and the
  velocity components because its jump at the front is the same at every time, so one shared
  colour range shows the front in every frame; the pressure behind the front falls as $1/t$, by
  100 across the window, and a velocity component changes sign across the centre and vanishes along one axis.
  Nothing evaluated changed, nothing was written to scratch or CFS, and it can be redrawn at any
  time. The first and last frames were extracted and looked at.

### 2026-11-30: the reader's docstring cites the report's equation numbers (fix agent)

- **Corrected:** the docstring of `SedovTaylor` in `fmeval/data/analytic.py` cited equation
  numbers as Timmes's Fortran code numbers them and said the report could not be rendered. It now
  cites the report, LA-UR-07-2849, by its own numbers, as the page's paragraph of 2026-11-30 does:
  $V_0$ Eq. 61 and $V_2$ Eq. 5 (were 18, 28), the exponents and combinations Eqs. 19–29 and
  $x_1$ to $x_4$ Eqs. 30–33 (were "combinations of Eqs. 29–37 and exponents of Eqs. 42–47"),
  $\lambda$ Eq. 34 (was 38), $u/u_2$, $\rho/\rho_2$, $p/p_2$ Eqs. 36–38 (were 39–41), and the
  energy integral the report's Eq. 54 at $j = 2$ as well as its Eq. 57. The numbers were checked
  against the text extracted from the report by the page agent
  (`/pscratch/sd/k/khegazy/tmp_dataset_pages/sedov_work/txt/kt_clean.txt`), as were Eqs. 12–16,
  the removable case $\omega_3$ (Eq. 11) and the standard spherical energy 0.851072 (Sect. 4.1),
  which the docstring now calls an energy. Docstring only; no code changed.

### 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The four stills and the video redrawn with the page's commands; the stored $128^2$ cells are the tested grid, so the numbers are unchanged. Captions now say so.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).
