# Log: isentropic vortex

The page is `docs/datasets/isentropic_vortex.md`. Two configurations share the fragment
`configs/dataset/_kinet_isentropic_vortex.yaml`.

## `kinet_isentropic_vortex_mu1em5` and `kinet_isentropic_vortex_mu1em7` (2026-11-27)

### What they are for

A smooth compressible solution with an exact answer at every time, run by a solver on a grid
sequence, so that its observed order of accuracy can be read and every metric's response to a
discretisation error that falls as the square of the cell measured
(`dataset_specs/02_grid_refinement_known_solution.md`, Sect. 4.2, ideal (ii); build-order step 18).
It is the compressible companion of the Taylor–Green sequences: density and pressure vary, and the
error is carried by a moving vortex rather than a decaying standing pattern.

### How they are treated

- **Source.** kinet's case `isentropic_vortex/default`, run on 2026-11-27 by the job agent on the
  GPU debug queue (kinet `perf/cleanup` at `d1cd353b83e9`, no uncommitted changes, one A100, torch
  2.15.0): $64^2$, $128^2$, $256^2$ to $t = 10$ at the case's dynamic viscosity $10^{-5}$ (job
  62108080), $512^2$ to $t = 2.5$ at $10^{-5}$ (job 62114361), and $256^2$ and $512^2$ to $t = 2.5$
  at $10^{-7}$ (job 62115657). Records, configurations, commands and the job's checks:
  `docs/datasets/logs/kinet_runs/shocks_2d/` and that README's section on it.
- **Conversion.** `fmeval.data.convert_kinet.convert_kinet_grouped(<rollout>, <dest>, every)` from
  `/pscratch/sd/k/khegazy/kinet_datasets/shocks_2d/isentropic_vortex/isentropic_vortex/default/<key>/tiers/full/rollout.h5`
  to `/global/cfs/cdirs/m4790/Data/kinet/isentropic_vortex/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en5/N64.h5`
  (`b88b17ce`, 0.3 MB), `N128.h5` (`beb1465e`, 1.1 MB), `N256.h5` (`3ef597e9`, 4.2 MB), with
  `every=41`, and `.../Pr-71en2_vuy-1.4_visc-1en7/N256.h5` (`cdbfed4c`, 4.2 MB) and `N512.h5`
  (`67d186ad`, 16.8 MB) with `every=11`: the initial condition and the last frame, nothing else
  (26.6 MB). Fields density, velocity and the absolute pressure (`pressure_convention:
  absolute`); the `mesoscopic/` relaxation-time fields, the temperature and the specific energy are
  not carried. Each file was checked equal to its rollout's slot, field by field, and on the clock.
- **The converter's change.** The PonD solver's step is adaptive, so the saved steps are 1, every
  Nth, and the last step, which lands on the end time and is off the cadence; the converter refused
  such a run ("not evenly spaced"), crashed on the missing `discretization.temporal.resolution`,
  and would have carried `time_convection` ($\sqrt\gamma/10$ times the physical time here) as the
  clock. Now a run with `temporal.type == "adaptive"` keeps its physical `time/time`, skips the
  evenness requirement and the resolution, and `every` keeps the last saved frame and every Nth
  before it (on a fixed-step run, where `every` must divide the count, the same frames as before).
  About eight changed lines, tested on an adaptive fixture.
- **Reader.** A registered format `isentropic_vortex_kinet` (`IsentropicVortexKinet` in
  `fmeval/data/analytic.py`, about 45 lines of code beside its docstring), a `ClosedFormTrajectory`
  in the Taylor–Green pattern: the exact vortex on the run's cells and clock with the run's
  $\gamma$, the run from `predictions()`. No existing reader computes this solution (the
  `advecting_blobs` vortices are incompressible and carry no thermodynamics), so the formula is new.
  The vortex's parameters are a class constant, kinet's default case, checked against the run's
  stored initial condition.
- **Grid and boundaries.** Native $N^2$ on $[0, 10]^2$, cell $i$ at $(i + \tfrac12)\,10/N$, both axes
  `periodic`, as the run's `boundary_conditions` attribute states.

### What part is evaluated

- **Kept:** the last frame of every run, at its native resolution: $t = 10$ on $64^2$ to $256^2$ at
  $\mu = 10^{-5}$, $t = 2.5$ on $256^2$ and $512^2$ at $\mu = 10^{-7}$ (`time: {start: 1}` over the
  two stored frames).
- **Why only the end time.** The solver's adaptive step saves the grids' frames at nearby but
  different times (2.47998 on $64^2$ against 2.47833 on $128^2$), and `observed_order` pairs grids
  at equal times only, so the end time, which every grid lands on, is the one time an order can be
  read (issue 149 holds the alternatives). It is also the time the field reports: the error after
  one period (Spiegel et al. 2015, Fig. 2). Frame 0 is the exact initial condition to
  $4.4 \times 10^{-16}$, an error of round-off with no order to read.
- **Enough for the measurement.** The rows are a deterministic error, not samples; one time gives
  each metric and field one order per pair of grids (two pairs at $\mu = 10^{-5}$, one at
  $10^{-7}$). In the job's check at $\mu = 10^{-5}$ the rms orders lie between 1.84 and 2.12 at
  $t \approx 2.5$ and 5 and between 1.77 and 2.13 at 10 (`checks/check_vortex.txt`), so the end
  time is not an outlier.
- **No analysis grid, exclusion or slow metric.** A remap would add an error of its own; with a
  candidate the ladder is replaced by the clean entry and `mean_field`.
- **Measured cost** (login node, 2026-11-27, one `evaluate.py` per run): `rmse` and `max_error`
  2.7 to 2.9 s wall on every grid; every deterministic metric but `persistence_wasserstein` (30
  requested, 28 of which run; `enstrophy` and `palinstrophy` need the vorticity these
  configurations do not list), 7.8 s wall on $64^2$ and 25.2 s on $512^2$, of which 13.9 s is metric
  time (`spectral_energy_flux` 5.6 s, `energy_distance` 2.8 s, `wasserstein` 1.6 s,
  `persistence_distance` 1.4 s); `persistence_wasserstein` 1.4 s of metric time on $512^2$ (3.8 s
  wall). The whole panel on both sequences is about two minutes (my arithmetic). Disk 26.6 MB,
  all read.

### Decisions and why

1. **Which runs** (agent). In: $64^2$, $128^2$, $256^2$ at $\mu = 10^{-5}$ (orders 1.7 to 2.4 at
   $t = 10$), and $256^2$, $512^2$ at $\mu = 10^{-7}$ (1.94 to 2.00 at $t = 2.5$). Out: $512^2$ at
   $\mu = 10^{-5}$. Its end time, 2.5, is no saved time of the $256^2$ run at that viscosity, so no
   order can be read with it here; and against that run's frame at 2.47789 its order is 0.9 to 1.6
   (the job's check), the viscous decay of the run against an inviscid exact solution, which the
   $\mu = 10^{-7}$ rerun of the same pair removes. Alternative: keep it as a third configuration of
   one run showing the floor, as the fixed-Mach Taylor–Green sequence shows one; rejected because it
   pairs with nothing. To reverse: convert `51b8cbdc` with `every=11` and pair it by hand.
2. **Two configurations, not one** (agent). The two viscosities have different end times and
   share no time, so they are two sequences, each read by `observed_order` alone.
3. **The exact solution is inviscid** (agent). The literature's exact solution is the translated
   initial field (Spiegel et al. 2015, Sect. IV.B.1); a viscous vortex has no closed form with these
   thermodynamics. The run's viscosity is not read; the $\mu = 10^{-7}$ sequence shows the scheme's
   order where the mismatch is negligible.
4. **The strength convention** (agent). kinet's $\beta$ is in units of the isothermal sound speed
   $\sqrt{p_\infty/\rho_\infty}$, Spiegel et al.'s $\beta_S$ in units of $a_\infty =
   \sqrt{\gamma p_\infty/\rho_\infty}$ multiplying $e^{-r^2/2}$; $\beta_S = \beta e^{1/2}/(2\pi\sqrt\gamma)$
   (my conversion), and their Table 1's Shu row is $\beta = 5$. The reader uses kinet's form, so its
   check against the stored initial condition is direct; the synthetic test writes the run in
   Spiegel's form, so the conversion is tested, not assumed.
5. **Parameters as a class constant, refused if the run differs** (agent). Reader options for the
   strength, radius, centre and flow would add plumbing no run needs; the initial-condition check
   (1e-12) refuses a run of other parameters rather than scoring it against the wrong vortex. To
   reverse: make `VORTEX`'s entries constructor keywords.
6. **Registered as grid sequences** (agent), as the Taylor–Green and Sod sequences are; labels in
   `configs/cards/default.yaml` say one time per run.

### Log entries

**2026-11-27, dataset agent (build-order step 18).**

- Converted the five runs (above), checked each against its source.
- Code: `convert_kinet` (adaptive runs), `IsentropicVortexKinet`; tests
  `test_a_kinet_isentropic_vortex_run_is_read_on_its_cells_and_clock_in_the_case_units`,
  `test_the_isentropic_vortex_solves_the_euler_equations`,
  `test_a_kinet_isentropic_vortex_pairing_refuses_another_run`, the `data` test
  `test_the_kinet_isentropic_vortex_reproduces_the_jobs_errors_and_orders` in
  `tests/test_analytic_datasets.py`, and
  `test_an_adaptive_rollout_keeps_its_physical_clock_and_its_last_step` in
  `tests/test_loader_contract.py`.
- Verified: the reader's exact solution against the run at $t = 10$ on $64^2$ gives the job's rms
  errors (density $7.6375 \times 10^{-4}$, pressure $9.6106 \times 10^{-4}$) and maxima to their
  printed digits; through `evaluate.py` and `observed_order` (runs under
  `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/shocks2d_vortex_*`), `rmse` orders
  at $t = 10$: density 2.000 and 1.900, pressure 1.964 and 1.774, velocity 2.039 and 1.906; at
  $\mu = 10^{-7}$, $t = 2.5$: 1.958, 1.937, 1.992; `max_error` 1.699 to 2.364 and 1.988 to 1.998. The
  density and pressure orders equal the job's (`check_vortex.txt`, `check_vortex_mu1em7.txt`) to
  three decimals. The Euler residual of the closed form falls by 3.96 to 3.97 when the cells halve.
- Not verified: Shu's report, which kinet cites for its formula, was not opened; the formula is
  checked against Spiegel et al.'s Eqs. 20 to 23 and Table 1 (read 2026-11-27 from the NASA
  technical report server copy) and against the runs' initial conditions.

### Open points

- Only the end time is evaluated (issue 149). The raw runs, with every saved frame, are on scratch
  until it is purged, about eight weeks after 2026-11-27; every run is reproducible from the
  archived configuration and command.
- No dynamics figure: each configuration evaluates one frame per run.
- The drop of the $\mu = 10^{-5}$ order from 2.00 to 1.90 between the two coarser pairs is read as the
  viscous error appearing on $256^2$; not tested by a run at $\mu = 10^{-7}$ on $64^2$ and $128^2$.

### 2026-11-30, page agent (the page brought to the dataset-page standard; no video)

- **What changed on the page.** `docs/datasets/isentropic_vortex.md` now opens with the five
  standard sections (`docs/recipes/add-a-dataset.md`, step 6). Existing text was moved, not
  rewritten: "The runs" became the start of "How it was generated"; "Variations of this problem in
  the repository" became its subsection "Configurations", with links to the two configurations,
  the shared fragment and each run's solver configuration on GitHub; the paragraph on the files
  became its subsection "What is on disk"; the sentence "No dynamics figure is drawn" moved to
  "The dynamics". "Equations", "How a run is compared", "What the evaluation sees" and
  "References" follow the five. A script
  (`/pscratch/sd/k/khegazy/tmp_dataset_pages/vortex_work/compare.py`) compared the old and new
  text: every number, every backticked name and every link of the old page is still there. New:
  a definition of the order of accuracy and the observed order, the vortex's size in numbers,
  "What it tests" with a configuration table, "Why this is the right test" with its limits, the
  table of key variables with where each is set, and two references.
- **One wording correction, no number changed.** "The exact solution" said that at the box's edge
  "the swirl is $e^{-12}$ of its peak and $\theta - 1$ is $e^{-24}$ of its own". By Eq. (3) the
  swirl at five core radii is $5 e^{-12} \approx 3.1 \times 10^{-5}$ of its peak (at one core
  radius); $e^{-12}$ is the value of its Gaussian factor $e^{(1-r^2)/2}$, and $e^{-24}$ that of
  $\theta - 1$'s factor $e^{1-r^2}$, each against its value at one core radius. The sentence now
  says so.
- **No video and no still figure.** Both configurations evaluate one frame per run (`time:
  {start: 1}` over two stored frames), and `python -m fmeval.cards dynamics <name> --video
  density` refuses both: "its time selection holds 1 frame(s); a video of the dynamics needs at
  least two" (run 2026-11-30; nothing written). Even the two stored frames would show no motion
  at $\mu = 10^{-5}$ (the vortex is back at its start at $t = 10$) and one jump at $\mu = 10^{-7}$.
  A video would need the runs' saved frames (42 and 12) converted again from scratch before it is
  purged, the reversal of judgement 019, which also changes what is evaluated; not done, left to
  the owner. Density is the channel named for it on the page (one dip on a uniform background;
  each velocity component also carries the uniform flow). The open point "No dynamics figure"
  stands.
- **Gaps filled, and their sources** (each opened on 2026-11-30):
  - Why the problem is the field's order-of-accuracy test, the exact solution, the warnings on
    resolution, on reading the order at several times and on the periodic seam: Spiegel, Huynh &
    DeBonis 2015, AIAA 2015-2444, the NTRS PDF read as text (Ghostscript) at
    `/pscratch/sd/k/khegazy/tmp_dataset_pages/src_vortex/`: Sect. IV.A, Sect. IV.B.1 with Eq. 26
    and Fig. 2, Sect. IV.D, recommendations 1 to 3.
  - What spoils an observed order, the asymptotic range, Eqs. 5 to 8: Roy 2005, *J. Comput. Phys.*
    205, 131–156, read from a copy of the journal version (Sect. 2.3.2, p. 135; Eq. 8, p. 140).
  - The DUGKS scheme's design order, second in space and time in smooth regions: Guo, Wang & Xu
    2015, *Phys. Rev. E* 91, 033313, arXiv:1406.5668, read via ar5iv (abstract, Sect. IV), the
    quoted phrase checked on the arXiv abstract page. That
    kinet's version with MP5 reconstruction keeps that order is not established beyond the
    measured orders; the page says so.
- **Existing citations checked.** Against the Spiegel et al. PDF: Eqs. 20 to 24, Table 1's Shu row
  ($\alpha = 45°$, $M_\infty = \sqrt{2/\gamma}$, $\rho_\infty = p_\infty = T_\infty = 1$,
  $R = \sigma = 1$, $\beta_S = M_\infty 5\sqrt2 e^{1/2}/(4\pi)$, $L = 5$), Sect. IV.A on Shu's
  first use, the quotation of Sect. IV.B.1, Fig. 2 "after one period", and their reference 20 (Shu
  1998, LNM 1697, 325–432), all as the page states. Against Roy's journal copy: the volume, pages
  and Eq. 8. Not checked: Shu's chapter and ICASE Report 98-32 (not opened, as before), and
  `kinet/reference/vortex.py` (not read in this session).
- **Measured for the page** (`/pscratch/sd/k/khegazy/tmp_dataset_pages/vortex_work/seam.py`, the
  converted files through `IsentropicVortexKinet`, last frame, no evaluation pipeline): the
  largest velocity error, over both components, within three cells of the seam where the
  nearest-image exact solution jumps, against the largest anywhere (always within three core
  radii of the centre): $64^2$, $128^2$, $256^2$ at $\mu = 10^{-5}$: $6.5 \times 10^{-4}$ against
  $1.8 \times 10^{-2}$, $1.6 \times 10^{-4}$ against $3.6 \times 10^{-3}$, $5.0 \times 10^{-5}$
  against $9.3 \times 10^{-4}$; $256^2$, $512^2$ at $\mu = 10^{-7}$: $2.0 \times 10^{-5}$ against
  $3.3 \times 10^{-4}$, $1.9 \times 10^{-5}$ against $8.2 \times 10^{-5}$ (the last equals the job's
  `max_velocity_x`, 8.2240e-05). The tangential jump at the middle of an edge is
  $4.9 \times 10^{-5}$ by Eq. (3). *Inference:* the seam's error has stopped falling on the
  $\mu = 10^{-7}$ pair, as Spiegel et al.'s Fig. 2 shows for their high-order runs on the same box;
  it does not set the orders read here, but one grid finer than $512^2$ would bring the vortex's
  largest error down to it. The page states this as a limit.
- **Found doubtful, not changed.** "The exact solution" ends "so the images' overlap is far below
  the errors measured here". In `rmse` it is; in `max_error` on the $512^2$ run at $\mu = 10^{-7}$
  the seam's error is a quarter of the largest velocity error, not far below it. The sentence is
  kept and now points to the limit on the seam.

### 2026-11-30, page agent, follow-up (the video, drawn from a run's saved frames)

- **What supersedes the entry above.** The video command gained `--override KEY=VALUE`
  (commit `7dd4b8a`, the coordinator's), so the statement above that no video can be drawn no
  longer holds. "The dynamics" now carries a video; nothing evaluated changed, no configuration
  changed, nothing was written to CFS, and judgement 019 is not reversed. The open point "No
  dynamics figure" is closed for the video; no still figures are drawn (they take no override and
  the evaluated selection is one frame).
- **Source run.** `vortex_N256_t10`: $256^2$ at $\mu = 10^{-5}$ to $t = 10$, identity key
  `3ef597e9`, 42 saved frames (every 128th step; the last, step 5166, lands on $t = 10$). Chosen
  over $64^2$ and $128^2$ (also 42 frames over the full period) as the best resolved, 25.6 cells per
  core radius, and over the $\mu = 10^{-7}$ runs, which saved 12 frames over a quarter period.
- **Converted, to scratch only.**

  ```bash
  python -m fmeval.data.convert_kinet \
      /pscratch/sd/k/khegazy/kinet_datasets/shocks_2d/isentropic_vortex/isentropic_vortex/default/3ef597e9/tiers/full/rollout.h5 \
      /pscratch/sd/k/khegazy/tmp_dataset_pages/vortex_work/N256_mu1em5_every1.h5 --every 1
  ```

  42 frames, $t = 0$ to 10, density, velocity and absolute pressure, 88 105 480 bytes.
- **Drawn.** The configuration's reader, `isentropic_vortex_kinet`, returns the exact solution
  at the run's times, not the run (checked: under the first two overrides alone, frame 20 equals
  the exact solution to 0.0 and differs from the run by $2.29 \times 10^{-4}$; with the format
  overridden to `kinet_raw` the reverse). So the video reads the file as `kinet_raw`, with
  `include_redundant` for the pressure the configuration lists
  (`/pscratch/sd/k/khegazy/tmp_dataset_pages/vortex_work/which_reader.py`):

  ```bash
  python -m fmeval.cards dynamics kinet_isentropic_vortex_mu1em5 --video density \
      --override dataset.path=/pscratch/sd/k/khegazy/tmp_dataset_pages/vortex_work/N256_mu1em5_every1.h5 \
      --override dataset.time.start=0 --override dataset.format=kinet_raw \
      --override +dataset.reader.include_redundant=true
  ```

  `docs/datasets/_generated/kinet_isentropic_vortex_mu1em5_dynamics.webm` and its JSON: frames 0
  to 41 at a stride of 1, 42 frames at 4 per second, 10.5 s, 24 192 bytes, VP9 yuv420p,
  600 × 500, colour range 0.49385 to 1.0000346 (the run overshoots 1 by $3.5 \times 10^{-5}$).
  ffprobe read 42 frames; frames 10 ($t = 2.478$, the vortex at (7.5, 7.5)) and 20 ($t = 4.956$,
  split across the four corners) were extracted and looked at. The frame titles name the
  configuration; the caption says the field is the run's.
- **Cannot be regenerated after the purge.** The source rollout is on scratch, which is purged
  about eight weeks after 2026-11-27, and so is the converted file. After that the committed video
  cannot be redrawn without rerunning the run from
  `docs/datasets/logs/kinet_runs/shocks_2d/vortex_N256_t10/RUN.txt` (same kinet commit, one A100,
  598 s wall) and converting it again with the command above.

### 2026-11-30, rename agent (the solver named NeurDE, with its commit)

- **Why.** Kareem, 2026-11-30: "Make sure the simulated datasets say with what code they were generated from. For kinet, use NeurDE, I will be changing the repo name from kinet to NeurDE." The page's prose now calls the solver NeurDE. Identifiers keep `kinet`,
  because renaming them would break configurations, commands, data paths and links: configuration
  names, the readers, the converter, data paths, `kinet_runs/`, module paths such as
  `kinet/reference/...`, and anything in backticks. The repository is linked as `khegazy/kinet`,
  which GitHub redirects after a rename. `## How it was generated` says once, in the same sentence
  as every other page, that NeurDE was previously named kinet and which names keep the old one.
- **Code now stated** in `## How it was generated`: NeurDE `perf/cleanup` at `d1cd353b8`, with no
  uncommitted changes (`kinet_runs/shocks_2d/vortex_*/RUN.txt`), added to the existing
  "Software and jobs" row; and which part is which: the runs are NeurDE's, the exact solution is
  computed in this repository by the reader `isentropic_vortex_kinet` (`fmeval/data/analytic.py`).
- **Verified:** a script compared the page before and after: every number, link and backticked
  token survives; the default test suite, `python -m fmeval.cards check --all` and
  `mkdocs build --strict` pass. No number changed.

### 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The video redrawn from the same scratch file and overrides (`/pscratch/sd/k/khegazy/tmp_dataset_pages/vortex_work/N256_mu1em5_every1.h5`, still present); the configuration scores each run on its own cells, so the picture is unchanged. The caption now says so.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).

### 2026-11-30: side-by-side stills of what the runs score (scored-stills agent)

- **Why.** Kareem, 2026-11-30: the pictures on a dataset page should reflect how the dataset is used, at the resolution the metrics are tested on, with a side-by-side picture wherever a metric scores a second field against the reference. Drawn with `python -m fmeval.cards dynamics <name> --scored <channel>` (`fmeval/cards/dataset_figures.py`, `scored`), which draws, at the last tested frame and on the tested grid, the reference beside what is scored against it on one colour range, with the difference from the reference below on one signed range, and writes the numbers to a JSON beside the figure. No code changed.
- **What changed.** Two stills, density, each configuration's default run beside the exact solution on its cells at its one tested frame: `kinet_isentropic_vortex_mu1em5_scored.png` (`N64`, $t = 10$, difference up to $6.1 \times 10^{-3}$) and `kinet_isentropic_vortex_mu1em7_scored.png` (`N256`, $t = 2.5$, up to $1.3 \times 10^{-4}$). Embedded after the video's text in "The dynamics" with an introduction and captions. The introduction quotes the finest runs' largest differences, $4.1 \times 10^{-4}$ ($256^2$, $\mu = 10^{-5}$) and $3.4 \times 10^{-5}$ ($512^2$, $\mu = 10^{-7}$), measured with the same function under `dataset.trajectory` into a scratch folder (`/pscratch/sd/k/khegazy/tmp_dataset_pages/scored_finer/`), not committed. **Decision (agent):** one still per configuration on its default (coarsest) grid, since the tool writes one file per configuration.
- **Verified.** Every new still looked at; the numbers quoted in the captions read from the JSON beside each; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit message).

### 2026-11-30: the side-by-side stills call the scored field the "candidate"

- **What changed.** `fmeval/cards/dataset_figures.py` titled the second panel of each `--scored` still "prediction", although on this page what is scored is a solver run, a degraded rerun or a computed field, not the output of a model; it now says "candidate". This page's side-by-side stills were redrawn with the commands and overrides their JSON records, and any caption that quoted the old title now quotes the new one.
- **Verified.** The redrawn JSON differs from the committed one only in the panel title; every number is unchanged.
