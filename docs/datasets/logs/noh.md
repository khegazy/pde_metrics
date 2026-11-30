# Log: Noh implosion (cylindrical)

This log records why the `noh` dataset is in its current form, for the next agent who changes
it. Its public page is `docs/datasets/noh.md`. Entries are appended, never rewritten.

## What the dataset is for

The six shock metrics share one detector, and before this dataset their only shock was Sod's,
one or two cells on a line, where a displacement, a size change and a rotation cannot be told
apart (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 1). Noh's front is a circle, so it
crosses the grid at every angle in one frame, and its post-shock state is the same at every
time, so the jump the detector reads never changes while the radius grows: a displacement with
nothing else changing. It serves needs (a) and (c) of spec 03, Sect. 2, and need (d) through its
frame at $t = 0$. Spec 03, Sect. 3.4 specified it; build-order step 7 built it.

## How it is treated

Nothing is stored. The reader `Noh` (`fmeval/data/analytic.py`, registered as `noh`) is a
`ClosedFormTrajectory` on the square $[0, 2)^2$ with the axis at its centre, Neumann on both
axes, fields `density`, `velocity` and `pressure`. Options: `gamma`, `density` (the inflow's
$\rho_0$), `speed` ($u_0$), `pressure` (the pressure ahead of the shock), `time_offset`,
`length`, and the generic `candidate`. The closed form, Sutherland (2010), Sect. 6.1.6, Table 9,
was read on ar5iv; Noh (1987) was not opened. The configuration `configs/dataset/noh.yaml`
states nothing beyond the defaults.

## What part is evaluated

Decided by the agent on 2026-11-27 under step 3 of `docs/recipes/add-a-dataset.md`; Kareem may
override it. The frames are deterministic, so each is one known answer, not a sample.

- **Grid: $128^2$.** The ring holds 124 to 484 flagged cells, every angle sampled, and the
  shock metrics' known answers are at cell resolution, so a finer grid adds cost and no answer.
- **Window: 4 frames from $t = 0.5$ to $t = 2$** (Sutherland's end time). At $t = 0.5$ the
  ring is 11 cells in radius, wide enough that the default ladder's 16-cell translation is a
  measurable displacement against a ring 21 cells across; earlier frames would put the whole ring
  inside a blur. The frame at $t = 0$, with no shock, is left to an override, because a frame
  where every shock metric is 0 at every severity has no rank correlation.
- **Measured costs** on a Perlmutter login node (load about 30), results and logs under
  `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/blast_waves/` (`measure.sh`, `per_metric.py`):
  - every deterministic metric that runs on a bounded domain except the two persistence
    metrics (the pointwise errors, `kinetic_energy` and the six shock metrics; the spectral,
    increment, tail and transport metrics need a periodic domain and are not run), default
    ladder of 91 severity levels, all 4 frames: 31 s wall;
  - `persistence_distance`, default ladder, one frame: 5.0 s wall;
  - `persistence_wasserstein`, default ladder, one frame: 5.2 s;
  - every deterministic metric against the time-offset candidate, all 4 frames: 5.4 s wall;
  - one metric on one reference-candidate pair, all three fields: 0.01 to 0.15 s.
  Nothing is stored, so no disk is used. The whole set is cheap except as noted, so it is kept
  whole rather than thinned.

## Decisions and why

1. **A new reader, not an option on an existing one** (agent). The existing readers are Sod's
   (one-dimensional), Taylor–Green, the blobs and the random fields; none is a radial Euler
   solution, and the blobs' tanh fronts are not a flow. The radial geometry it shares with
   `sedov_taylor` is one module function, `polar`.
2. **General $\gamma$, $\rho_0$ and $u_0$** (agent). Sutherland prints only $\gamma = 5/3$,
   $\rho_0 = u_0 = 1$. The general form is derived on the page (Equations 2 and 3) and checked by
   the tests against the jump conditions and the continuity equation, so the detector's own
   $\gamma = 1.4$ is one override away. Reverse by fixing the three options.
3. **The pressure ahead of the shock is the stored constant $10^{-6}$** (agent, following
   Sutherland's Table 10). The exact solution has zero pressure there, and the detector never
   flags a cell beside a non-positive pressure. An isentropic $p_0 (\rho/\rho_0)^\gamma$ was
   rejected: it would be pressure computed from density by an equation of state, which the
   repository's rule forbids in a reader, and it is not the closed form either.
4. **The domain is the full square around the axis** (agent), not Sutherland's quarter with
   reflecting walls, so the ring is closed and no boundary type the vocabulary lacks is needed.
5. **The candidate is a time offset** (agent), the same option as on `sod_shock_tube` and
   `sedov_taylor`: the front moves out by $D\,\delta t$ at every time and nothing else changes.

## Log entries

**2026-11-27, agent (build-order step 7).**

- Code: the reader `Noh` and the function `polar` in `fmeval/data/analytic.py`; the
  configuration `configs/dataset/noh.yaml`; the page `docs/datasets/noh.md` and its row in
  `docs/datasets/README.md`; the dynamics figures, drawn by `python -m fmeval.cards dynamics
  noh`, in `docs/datasets/_generated/`.
- Tests in `tests/test_analytic_datasets.py`: Sutherland's values exactly; the jump balance at
  $\gamma = 5/3$ and $1.4$ (measured 1.4e-9, tolerance 1e-7); continuity ahead of the shock
  (3e-11 of its terms); no shock flagged at $t = 0$; a candidate at $\delta t = 0.3$ through the
  pipeline on $128 \times 96$ and $96 \times 160$: `shock_set_distance` and
  `shock_set_hausdorff` within one cell of $0.1$ at four times, every flagged cell within one
  cell of its circle, every point of either ring between $\Delta r - 2\Delta x$ and
  $\Delta r + \Delta x$ from the other; four refusals.
- Not verified: Noh's own paper.

### 2026-11-27: registered as evidence (registration agent)

- **Registered:** `noh` (`{periodic: false, ensemble: false}`, Neumann on both axes) in
  `evidence_datasets` and `evidence_dataset_properties` of `configs/cards/default.yaml`. Kareem
  decided the rule on 2026-11-26 (`dataset_specs/BUILD_ORDER.md`, "The task" and decision 9:
  every dataset built in that plan is an evaluation dataset, admitted to `evidence_datasets`
  with a label naming the kind of claim it supports); the agent chose the label.
- **Label** (completes "n frames of ..." in a card's run summary): "an analytic check: the exact
  cylindrical Noh implosion, a circular shock of constant strength, and nothing about
  turbulence".
- **Window:** the reader's defaults, kept whole: four frames from t = 0.5 to 2 on 128^2; nothing
  needs a command-line setting.
- **Not done:** no metric was run on it for a card; every metric card's *Across the experiments*
  table shows it as *not yet run* or *not applicable* with the reason (`python -m fmeval.cards
  catalog`). Producing that evidence is its own step in `BUILD_ORDER.md` and needs compute.

## Open points

- Spec 03, Sect. 3.8's displaced (not enlarged) circle, ASSD near $(2/\pi)s$, is not pinned;
  the candidate here enlarges the circle.

### 2026-11-30: the page brought to the dataset-page standard, with a video (page agent)

- **Reorganised** `docs/datasets/noh.md` into the five standard sections of step 6 of
  `docs/recipes/add-a-dataset.md`, followed by the existing "Equations", "How it is sampled",
  "Boundaries", "What the evaluation sees" and "References". "Variations of this problem in the
  repository" and the reader overrides moved under "How it was generated", the configuration
  linked on GitHub; the pressure figure moved under "The dynamics". A script compared the old and
  new text: no number, backticked name or link was lost, and every old line survives verbatim
  except the variations row (a configuration link appended) and two reference lines (their
  reading status updated). The link to `sod_shock_tube.md#boundaries` is kept.
- **Written new:** "What it tests" (from this log's "What the dataset is for" and "What part is
  evaluated", spec 03, Sects. 1, 2, 3.4 and 3.8, and build-order step 7), with a paragraph on how
  it differs from `sedov_taylor` as a test (constant speed and strength, a uniform state behind
  the front and a converging, non-uniform inflow ahead, against Sedov–Taylor's decaying shock;
  the Sedov–Taylor facts from its page); "Why this is the right test" with its limits (the same,
  `CLAUDE.md` "Core problem framing", and the sources below); the key-variables table of "How it
  was generated", each row checked against `Noh` in `fmeval/data/analytic.py` and
  `configs/dataset/noh.yaml`; a paragraph under "The problem"; the video and its description; a
  sentence under "Equations" that Liska and Wendroff print the same values.
- **Gaps filled, with sources opened this session:**
  - Sutherland (2010), arXiv:1003.0724, downloaded from arxiv.org to scratch and its text
    extracted with Ghostscript. Read: Sect. 6.1.6 (the problem; pressure $10^{-6}$ "as an
    approximation to zero pressure"; "the extreme tendency for the Odd-Even or striping
    instability to set in in regions where the curved shock becomes aligned with the grid",
    which "can extend up to 30 degrees from each axis"), Table 9 (the solution, as Equation (1)),
    Table 10 (400² cells on $(0,1)^2$, left and bottom reflecting, right and top "special",
    $P = 10^{-6}$, end time 2), Sect. 7.3 and Table 19 (spherical $\rho_2 = 64$; not cited on the
    page). DOI 10.1007/s10509-010-0336-8 and issue 2 from the arXiv record and Crossref.
  - Liska and Wendroff (2003), SIAM J. Sci. Comput. 25(3), 995–1017, the copy at
    math.umd.edu/~tadmor/centpack, text extracted with Ghostscript. Read: the abstract (eight
    schemes) and Sect. 4.5 (the same solution and values; initial pressure $10^{-6}$ in the
    numerics, the minus sign lost in the text extraction and confirmed by spec 03's reading;
    "an infinite strength circularly symmetric shock reflecting from the origin"; "This is a
    difficult problem. The Lagrangian codes dealing with this problem suffer from a very large
    error in the density at the center. For an analysis of this problem see [40]", their [40]
    being Rider (2000), Revisiting wall heating; JT, CLAW, WAFT and WENO "failed to run" on
    400 × 400).
  - Timmes, Noh verification page, <https://cococubed.com/research_pages/noh.shtml>, read raw
    (HTML): "Most hydrocode implementations produce anomalous "wall-heating" near the origin";
    numerical dissipation generates entropy; "The density near the origin drops below the correct
    value to compensate for the excess internal energy"; "the pressure profile remains at the
    correct constant level in the post-shock region". The page names Timmes as the site's contact
    and no other author; it is undated.
  - Our arithmetic, marked on the page: the density just ahead of the front,
    $\rho_0(1 + u_0/D) = \rho_0(\gamma + 1)/(\gamma - 1) = 4$; the edge reached at $t = 3$; the
    front's 0.01 (0.64 cell) advance per video frame; $t = 0.033$, when the front reaches the
    centres of the four cells beside the axis; $p_0/p_2 \approx 2 \times 10^{-7}$; the solution's
    dependence on $r/t$ only.
- **Not opened:** Noh (1987): `doi.org` resolves to ScienceDirect, which returned HTTP 403, and
  no free copy was found; its volume, issue and pages were checked against Crossref. The page's
  sentence that Noh "posed it to expose the errors that artificial viscosity makes at strong
  shocks" rests on the title only. Rider (2000), J. Comput. Phys. 162(2), 395–410 (Crossref), is
  not cited on the page because it was not opened; the wall-heating description rests on Timmes's
  page and Liska and Wendroff.
- **Existing citations.** Verified this session: Sutherland's Sect. 6.1.6, Table 9 (Equation (1)
  exactly) and Table 10 (the quarter domain $(0,1)^2$ with reflecting walls on the axes, the
  "special" boundaries, $10^{-6}$, end time 2), and Liska and Wendroff's Sect. 4.5 as the page
  and spec 03 cite it. The page's "Sutherland's Table 10 sets $10^{-6}$ 'as an approximation to
  zero pressure'" is close but not exact: the value is in Table 10, the quoted phrase in the text
  of Sect. 6.1.6 above it. Left as it was (the evidence is outside the repository), reported to
  the coordinator. Section and table numbers were checked in the arXiv version only, not in the
  journal's typeset version. The reader's docstring cites the same Sect. 6.1.6 and Tables 9 and
  10, which match; no equation number in it follows a code's numbering. Spec 03, Sect. 3.4, cites
  "wall heating" to Liska and Wendroff, Sect. 4.5; that section does not use the phrase but
  describes the density error at the centre and refers to Rider (2000), "Revisiting wall
  heating". Not edited.
- **The video.**
  `python -m fmeval.cards dynamics noh --video density --override +dataset.reader.t_start=0 --override +dataset.reader.t_end=2.97 --override +dataset.reader.n_frames=100`
  wrote `docs/datasets/_generated/noh_dynamics.webm` (56 614 bytes) and its JSON: the exact
  solution (a computed configuration), density, 100 frames from $t = 0$ to 2.97, 0.03 apart, a
  stride of 1, 10 per second, 10.0 s, VP9, yuv420p, 600 by 500, colour range $[1, 16]$. The
  reader accepts `t_start = 0` and any window whose shock stays inside the domain (to $t = 3$), so
  the window runs from before the shock forms to a front 63 cells in radius. Density was chosen
  over pressure and the velocity components because it shows both the front and the converging,
  non-uniform inflow ahead of it; the pressure takes only two values, and each velocity component
  changes sign across the centre. Nothing evaluated changed, nothing was written to scratch or
  CFS for the video, and it can be redrawn at any time. Three frames ($t = 0.03$, 1.5 and 2.97)
  were extracted and looked at.

### 2026-11-30: two attributions corrected (fix agent)

- **Corrected on the page:** "Sutherland's Table 10 sets $10^{-6}$ 'as an approximation to zero
  pressure'" now gives the quoted phrase to the text of his Sect. 6.1.6 and the value to Table 10
  as well, as the previous entry found. Checked against the page agent's text of the paper
  (`/pscratch/sd/k/khegazy/tmp_dataset_pages/noh_work/src/sutherland.txt`). The reader's docstring
  (`Noh` in `fmeval/data/analytic.py`) carried the same attribution and is corrected the same way.
- **Corrected in the specification:** `dataset_specs/03_two_dimensional_shocks.md`, Sect. 3.4,
  attributed "wall heating" to Liska and Wendroff (2003), Sect. 4.5. It now quotes what that
  section says, that Lagrangian codes "suffer from a very large error in the density at the
  center", and that they refer to Rider (2000), "Revisiting wall heating", for an analysis
  (checked in `/pscratch/sd/k/khegazy/tmp_dataset_pages/noh_work/src/lw03.txt`). Rider (2000) is
  added to the specification's references as not opened.

### 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The four stills and the video redrawn with the page's commands; the stored $128^2$ cells are the tested grid, so the numbers are unchanged. Captions now say so.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).
