# Log: doubly periodic weakly compressible flow

This log records why the configurations on [`reynolds_ladder_2d.md`](../reynolds_ladder_2d.md)
are in their current form. It follows step 7 of `docs/recipes/add-a-dataset.md`. Append new
entries at the end, and never rewrite an old one; supersede it with a new entry instead.

## Configurations that existed before this log

`kinet_re5e4`, `kinet_re5e4_dev`, `well_re5e4`, `kinet_re1e6` and `forecast_re5e4` predate this
log, and their history is not repeated here. `kinet_re1e6` was withdrawn on 2026-11-28
("The reference rebuilt on a fine grid", section 7). The history is recorded in these places:

- the dataset page, `docs/datasets/reynolds_ladder_2d.md`;
- `issues/011-cross-dataset-comparison.md`, on the ladder members that cannot be read;
- the git log of `configs/dataset/` and of the page.

## `kinet_re5e4_512`

### 1. What it is for

It is the reference shear layer of `kinet_re5e4` at twice the resolution, the second level of a
solver refinement comparison of the reference (`dataset_specs/BUILD_ORDER.md`, step 3;
`dataset_specs/02_grid_refinement_known_solution.md`, Sect. 5.1). It lets a metric be read
against grid refinement of the same flow. No test or card uses it yet.

### 2. How it is treated

- **Source.** The file is
  `${paths.data}/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1/D2Q9_shape-512-512_T-20000_H-56d32e.h5`.
  It is already in the flat layout, so no conversion was needed. It holds 20 000 steps of D2Q9
  entropic BGK at Re $5 \times 10^4$ and Ma 0.1, from the same double shear layer, as 20 001
  frames. It is 1.43 TB and stores the populations as well.
- **Configuration.** `configs/dataset/kinet_re5e4_512.yaml` inherits `_re5e4_simulation`. It
  takes from that fragment the path pattern, the fields (`density`, `velocity`, `vorticity`), the
  time selection (start 1, reduction 50), the family `reynolds_ladder_2d`, rank 0 and the label.
  It states only its name, format and trajectory, `reader.frame_stride: 2`,
  `complexity.params.resolution: 512`, and its notes.
- **Clock.** At a fixed Mach number the solver step halves with the cell size, and the run ends
  at the same time as the 256² run (2.2552744890219754, as read). `frame_stride: 2` therefore
  puts frame $i$ at the time of frame $i$ of `kinet_re5e4`, so one `dataset.time` selection
  serves both. This is the pattern `kinet_re1e6` used with stride 4 until it was withdrawn.
- **Grid and boundaries.** The grid is 512 × 512 with spacing 1, periodic on both axes, which is
  the reader's default.

### 3. Decisions and why

- **Inherit the 256² fragment instead of writing a new one.** An agent (step 3) made this
  choice. The run is the same simulation as `kinet_re5e4` at another resolution, so the
  fragment's path, fields, time selection and family all apply unchanged. Kareem's instruction
  to write the least new code favoured it.
- **Rank 0, the same as `kinet_re5e4`.** An agent left the inherited rank in place. Rank orders
  the members of a family sweep, and the configuration is not in the sweep of
  `configs/dataset_family/reynolds_ladder_2d.yaml`. If it is ever added, it needs a distinct
  rank, because `tests/test_configs.py` refuses two members that share one.
- **Not registered as evidence.** This follows the coordinator's brief: neither
  `configs/cards/default.yaml` nor `docs/decisions.md` was touched. Kareem's rule that every
  dataset built here becomes evidence (`BUILD_ORDER.md`, Decisions, item 9) still applies once
  its window is chosen.

### 4. Log entries

#### 2026-11-26: the configuration added (step-1 agent, as step 3)

- **Added:** `configs/dataset/kinet_re5e4_512.yaml`, a row on `docs/datasets/reynolds_ladder_2d.md`,
  and the configuration's name in the row of `docs/datasets/README.md`.
- **Checked with the existing reader:** `KinetRawTrajectory` opened the file in 7 s and gave a
  512 × 512 grid with spacing 1, periodic on both axes, 20 001 frames with a clock from 0 to
  2.2552744890219754, and the fields `density`, `velocity`, `vorticity` and `distribution`.
- **Smoke run:** `python evaluate.py 'metrics=[mse]' dataset=kinet_re5e4_512
  dataset.time.reduction=1000 analysis_grid.resolution=64` ran 10 of 10 001 frames and exited 0
  in 9 s. Its output is in `results/mse_1795748287`.
- **Tests:** the full default `pytest` gave 2701 passed, 397 skipped, 4 xfailed and 0 failed.
- **Not verified:**
  - that frame $i$ with stride 2 equals the clock of frame $i$ of `kinet_re5e4` at every $i$
    (only the end times were compared);
  - any physical comparison with the 256² run.

### 5. Open points

- **Node placement (spec 02, Sect. 5.1), unchecked.** kinet's current shear-layer initialiser
  places its nodes at $x_i = i/(N-1)$. If these runs were initialised that way, the 256² and 512²
  initial fields are not samples of one continuous field on nested grids. They would differ by a
  stretch of 256/255 against 512/511, which would cap any observed order of convergence at 1.
  Spec 02 says the runs may predate that code. Until this is checked, `kinet_re5e4_512` must not
  be read as a nested refinement of `kinet_re5e4`. Spec 02 proposes rerunning 128², 256² and 512²
  with nodes at $i L/N$ (`BUILD_ORDER.md`, step 19).
- No dynamics figures are drawn on the page.
- The rank collision described in section 3 must be resolved before the configuration joins the
  family sweep.

### What part is evaluated (added 2026-11-26)

This section was added after the sections above, when step 3 of `docs/recipes/add-a-dataset.md`
became "Decide what part of the dataset is evaluated". The step-1 agent made the choice, and a
person may override it.

- **Window and stride.** Frames 2000 to 10000 on the 256² clock, every 50th, give 161 frames.
  `time.start: 2000` is set in the configuration, and the reduction of 50 is inherited from
  `_re5e4_simulation`. With `frame_stride: 2`, these are the same physical times as the frames
  of `kinet_re5e4`'s developed-flow window (`evidence_window` in `configs/cards/default.yaml`),
  so the two runs can be compared frame for frame.
- **Independent samples.** On `kinet_re5e4` the same 161 frames hold 7 to 12 independent
  samples, at an integrated autocorrelation time of 13 to 23 frames
  (`METRIC_EVALUATION_CRITIQUE.md`, finding 2). The agent's conjecture is that the 512² run is
  similar, because it is the same flow at the same times. This was not measured.
- **Analysis grid.** For the metric ladder, runs pass `analysis_grid.resolution=256`, the grid
  shared with `kinet_re5e4`. A dataset configuration cannot set it, because `analysis_grid` is a
  top-level key. The native 512² grid is only for the refinement comparison of spec 02,
  Sect. 5.1, which needs each grid's own cells.
- **Measured cost.** All runs were on a shared login node on 2026-11-26, with other agents' runs
  active, so the times are approximate. Costs are per frame at 256², with every severity level
  of the default ladder (91 levels across density, velocity and vorticity):

  | Part | Seconds per frame | Run |
  |---|---|---|
  | degrading the fields (shared by every metric in a run) | 5.5 to 5.9 | `mse_1795754894`, `comparison_1795755697` |
  | `mse` | 0.04 | `mse_1795754894` (9 frames) |
  | `wasserstein` (density) | 5.6 | `comparison_1795755697` (3 frames) |
  | `increment_w1_by_separation` | 16.4 | one frame, run alone |
  | `energy_distance` | 27.4 | one frame, run alone |
  | `spectral_energy_flux` (velocity) | 32.1 | one frame, run alone |
  | `persistence_distance` (density, vorticity) | 34.0 | `comparison_1795755697` (3 frames) |
  | `persistence_wasserstein` | more than 880; it did not finish one frame in 900 s | stopped |

  The four one-frame runs ran at the same time as each other. All results are under
  `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets`, which scratch purges.
- **Projected full panel.**
  - The panel is the 25 deterministic metrics that apply to a dataset without ensembles or
    pressure. `persistence_wasserstein` is left out, as it is on `kinet_re5e4`: its card records
    that its degradation ladders on the turbulence datasets did not finish in about ten hours.
  - The roughly 19 cheap metrics are assumed to cost about what `mse` costs, about 1 s per
    frame together. This is a conjecture.
  - The sum is about 122 s per frame, or 5.5 h for the 161 frames in one process.
    `dataset.time.shards` splits that across processes.
  - With `persistence_wasserstein` included, the cost would be more than 44 h.
  - At the native 512² grid, degrading the fields alone took 76.5 s per frame (`mse_1795754969`,
    9 frames, 763 s), which is 3.4 h for the window before any metric runs.
- **Disk.** The file stays where it is (1.43 TB, not copied). A run reads one chunk per field per
  frame: 4 channels × 512² × 8 bytes = 8.4 MB per frame, so 1.35 GB for the window. The
  calibration rereads a few of those frames.
- **Why this balance.** Keeping `kinet_re5e4`'s frames exactly makes every per-frame statistic
  of the two runs come from the same physical times, and that comparison is what this
  configuration exists for. `dataset.time.reduction=200` would keep 41 of those frames, at about
  1.4 h. Since its spacing is still shorter than the autocorrelation time, it would probably keep
  most of the independent samples (conjecture). It was not taken because 5.5 h is affordable when
  sharded. Taking it later is a one-line change that keeps the frames a subset of
  `kinet_re5e4`'s.

#### 2026-11-26: the evaluated part decided and measured (step-1 agent)

- **Changed:** `configs/dataset/kinet_re5e4_512.yaml` gained `time.start: 2000` and a comment
  recording the choice and the costs.
- **Commands:** `python evaluate.py` with `dataset=kinet_re5e4_512 dataset.time.start=2000` and
  `paths.results=/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets`:
  - `mse` at reduction 1000 (9 frames), on grids 256 and 512;
  - `mse,wasserstein,persistence_distance` at reduction 4000 (3 frames), on grid 256;
  - each of `persistence_wasserstein`, `energy_distance`, `increment_w1_by_separation` and
    `spectral_energy_flux` alone, on frame 6000 at grid 256, with a 900 s limit.

  Every run exited 0 except `persistence_wasserstein`, which hit the limit. A first attempt
  running those four metrics together on 3 frames was stopped after about 44 minutes.
- **Not verified:** the autocorrelation time on this run, the cost of the cheap metrics other
  than `mse`, and the times on an idle node.

#### 2026-11-27: registered as evidence (registration agent)

- **Registered:** `kinet_re5e4_512` (`{periodic: true, ensemble: false}`) in
  `evidence_datasets` and `evidence_dataset_properties` of `configs/cards/default.yaml`. Kareem
  decided the rule on 2026-11-26 (`dataset_specs/BUILD_ORDER.md`, "The task" and decision 9:
  every dataset built in that plan is an evaluation dataset, admitted to `evidence_datasets`
  with a label naming the kind of claim it supports); the agent chose the label.
- **Label** (completes "n frames of ..." in a card's run summary): "the developed flow of
  kinet_re5e4 simulated on 512^2 cells, at the same times; not yet shown to be a nested
  refinement of it". It says the nested refinement is unchecked, because the node-placement
  point of section 5 is open.
- **Window:** kinet_re5e4's developed-flow window, frames 2000 to 10000 every 50th, which
  `evidence_window` already states and `frame_stride: 2` maps onto the same times;
  `analysis_grid.resolution=256` stays a command-line setting, listed beside `evidence_window`.
- **Supersedes** the line "Not registered as evidence" of section 3 and the open point that no
  window was chosen and the configuration is not evidence.
- **Not done:** no metric was run on it for a card; every metric card's *Across the experiments*
  table shows it as *not yet run* or *not applicable* with the reason (`python -m fmeval.cards
  catalog`). Producing that evidence is its own step in `BUILD_ORDER.md` and needs compute.

#### 2026-11-27: the evaluated part cut to 21 frames, its grid stated in the config (step-32 agent)

- **What changed.** `time.reduction` went from the inherited 50 to 400 in
  `configs/dataset/kinet_re5e4_512.yaml`: frames 2000 to 10000 every 400th, 21 frames instead
  of 161, still at times of kinet_re5e4's frames. The 256 analysis grid is now the config's own
  `analysis_resolution: 256`, a dataset key added by step 32; it is no longer a command-line
  setting, and `analysis_grid.resolution=null` reads the native 512 for the refinement
  comparison.
- **Why.** Kareem asked why the evidence needs so long. The 161 frames held only 7 to 12
  independent samples (METRIC_EVALUATION_CRITIQUE.md, finding 2), and matching kinet_re5e4 frame
  for frame had no statistical reason. 21 frames keep one or two frames per independent sample.
- **Who decided.** The coordinating session made the cut, recorded as decision 17 of
  `dataset_specs/BUILD_ORDER.md`; this agent applied it.
- **Cost.** About 122 s per frame at 256 for the panel without `persistence_wasserstein`
  (measured 2026-11-26, above), so about 43 minutes for the 21 frames in one process (my
  arithmetic).
- **Verified.** The configuration builds into the schema with 21 selected frames (2000, 2400,
  ..., 10000) of the reader's 10001 and an analysis grid of 256. No metric was run.
- **Supersedes** the 161-frame window and the command-line grid of "What part is evaluated" and
  of the registration entry above.

#### 2026-11-27: where the runs' configurations are kept (dataset agent)

- The solver configuration of every shear-layer run these configurations read, with the command
  that rebuilds each on the current kinet and what stands in the way of an exact reproduction,
  is in `docs/datasets/logs/kinet_runs/` (`kinet_re5e4/`, `kinet_re5e4_dev/`,
  `kinet_re5e4_512/`, `kinet_re1e6/`, `shear_layer_prev_256/`, and the README section "The
  shear layer"), step 31 of `dataset_specs/BUILD_ORDER.md`. The refinement reruns of step 19
  are archived in `shear_layer_refinement/` there and the timing run of step 15 in
  `kinet_re5e4_timing/`; neither is read by a configuration yet.

#### 2026-11-27: the node placement checked, the pair is not nested (dataset agent, batch 2)

- **Supersedes** the open point "Node placement (spec 02, Sect. 5.1), unchecked" of section 5
  and the label's "not yet shown to be a nested refinement".
- **Measured.** Frame 0 velocity of `D2Q9_shape-256-256_T-10000_H-dc804f.h5` (`kinet_re5e4`) and
  `D2Q9_shape-512-512_T-20000_H-56d32e.h5` (`kinet_re5e4_512`), against kinet's shear-layer
  profile (`kinet/initialization/shear_layer.py`, $\lambda = 80$, $\epsilon = 0.05$, $U$ the
  file's largest $|u_x|$) at two placements: nodes at $i/(N-1)$ match to $4.6 \times 10^{-15}$
  (256) and $1.1 \times 10^{-14}$ (512) of $U$; cell centres $(i + \tfrac12)/N$ miss by 0.077
  and 0.039 of $U$. The new refinement runs are the reverse (centres to $3.8 \times 10^{-15}$).
  Block-averaged, the old $512^2$ initial velocity differs from the old $256^2$ by
  $2.93 \times 10^{-4}$ rms, $7.3 \times 10^{-3}$ of the rms velocity (0.0398); the new pair by
  $2.03 \times 10^{-5}$. Density is uniform to round-off in all four. So the job agent's
  suspicion holds: the 7e-3 starting gap is the old placement.
- **Consequence.** `kinet_re5e4_512` stays what its configuration says, the same flow on a finer
  grid at the same times, but it is not a nested refinement of `kinet_re5e4`. Its label in
  `configs/cards/default.yaml` now says so ("not a nested refinement of it, since both runs place
  their nodes at i / (N - 1)"), and the page says so. The nested sequence is
  `kinet_shear_layer_refinement` (next section).

## `kinet_shear_layer_refinement` (three nested grids, the finest as reference, 2026-11-27)

### What it is for

The shear layer's discretisation error, measured as a coarser run's departure from a finer run of
itself on nested cells (`dataset_specs/02_grid_refinement_known_solution.md`, Sect. 5.1;
build-order step 19). At $256^2$ it is the error of the grid `kinet_re5e4` runs on; at $128^2$ a
coarse solver as a candidate, a solver-made degradation beside the ladder's operators.

### How it is treated

- **Source.** Three kinet runs made on 2026-11-27 by the job agent (case
  `doubly_periodic/shear_layer`, Re 5e4, on $N^2$, $N$ = 128, 256, 512; 1000, 2000, 4000 steps,
  saved every 10, 20, 40 steps; kinet `perf/cleanup` at `d1cd353b8`, one A100). Records in
  `docs/datasets/logs/kinet_runs/shear_layer_refinement/` and that README's section "Runs of the
  second batch".
- **Conversion.** `python -m fmeval.data.convert_kinet` from
  `/pscratch/sd/k/khegazy/kinet_datasets/shear_layer_refinement/doubly_periodic/shear_layer/{046744f0,2686f5c9,2b86fad7}/tiers/full/rollout.h5`
  to `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1_refinement/N128.h5`,
  `N256.h5`, `N512.h5` (53.0, 211.9 and 847.3 MB, 0.6 to 1.5 s each). Step 1 dropped by the
  converter; 101 frames each; density, velocity, vorticity (the gauge pressure is not carried,
  issue 101). Every frame and the clock read back equal to the source; the three clocks are
  bitwise equal.
- **Reader.** `kinet_raw` on the $512^2$ run with two options: `box: 1.0` (the Taylor–Green
  option: cell $1/N$, velocity over $u_l$, clock `time_convection`) and `candidate: N<n>.h5`, a
  new option (about 20 lines with `predictions()` and `frame_columns()`) that opens the coarser
  run in the same folder with the same options as the prediction and labels the rows with its
  resolution, as a forecast's. The pipeline remaps the reference by block averages onto the
  analysis grid, which the configuration sets to the candidate's ($128$ or $256$, from
  `dataset.trajectory`). With `box` the two sides share their `GridSpec` exactly (spacing
  $4/512 = 1/128$), which the pairing requires.
- **Fields.** Density, velocity, vorticity; vorticity is recomputed from the remapped velocity
  on the analysis grid (`recompute_derived`), on both sides.

### What part is evaluated

- **Kept:** frames 10 to 100, every 10th: $t = 0.045$ to $0.451$, 10 times, each candidate on its
  own grid. Both candidates are run (`-m dataset.trajectory=256,128`).
- **Why.** The frames are one deterministic error history, not samples; ten of them show the error
  growing from the start of the roll-up, where the three-grid order is 2.3 to 2.5 (frame 10), to
  the end, where it is 3.6 to 3.8 (the job's table). Frame 0 (the initial condition) is left out: its departure is a point value
  against a cell average.
- **Not set:** an exclusion (the ladder is replaced by the candidate, keeping the clean entry and
  `mean_field`) or a slow metric (the persistence metrics take seconds here).
- **Measured cost** (login node, 2026-11-27, `evaluate.py`, the 10 kept frames): the 29
  deterministic metrics other than the two persistence ones, 12.3 s wall at 128 (4.0 s of metric
  time) and 31.0 s at 256 (18.3 s); `persistence_distance` and `persistence_wasserstein`
  together 6.9 s and 14.5 s wall. The whole panel on both candidates is about a minute. Disk
  1.1 GB, all read (the $512^2$ reference 847 MB).

### Decisions and why

1. **A `candidate` option on `kinet_raw`, not forecast files and not a new reader** (agent).
   `BUILD_ORDER.md` planned the converter's unbuilt `forecast` half for candidates, writing the
   block-averaged reference beside each coarse run. The pipeline's conservative remap already
   computes that block average on the analysis grid, so a pairing of two existing files does it
   with no second copy of the data and no new conversion: `predictions()` was already the route
   (`evaluate.py`, `ForecastPairs`, `ClosedFormTrajectory`). `ForecastPairs` itself needs both
   sides in one file. To reverse: delete the option and the configuration.
2. **The candidate is named by its cell count, `trajectory: "256"`**, so that one value sets both
   the file name (`N` followed by the trajectory) and the analysis grid (an interpolation of the
   trajectory); a name like `N256` would have needed the grid stated twice. A pair on the
   wrong grid is refused by the pipeline ("a pair must share its grid").
3. **The candidate file is resolved beside the reference**, so the published copy at
   `paths.data_url` reads the same pair. To reverse: take a full path.
4. **Registered as evidence** with a label that says the reference is the finest grid and the
   grids are not in the asymptotic range (`configs/cards/default.yaml`).

### Log entries

**2026-11-27, dataset agent (batch 2, build-order step 19).**

- Converted the three runs (above); checked every frame and the clocks.
- Code: `candidate` on `KinetRawTrajectory`, `Trajectory._candidate_columns`; config
  `kinet_shear_layer_refinement`; page section "The shear layer on three nested grids".
- Verified: through the pipeline with derived fields recomputed, `rmse` equals the job's
  $E_{128}$ and $E_{256}$ (`_scripts_batch2/shear_layer_refinement_differences.json`) at all 101
  frames to $2 \times 10^{-14}$ relative (density as is, velocity times $\sqrt2\,u_l$, vorticity
  times $u_l$), and at the kept frames in a `data` test; a synthetic test checks the pairing
  against a block average computed in the test.
- Smoke runs under `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/batch2_smoke`.

### Open points

- No dynamics figure.
- The sequence is not an observed order; a three-grid order would need a reading of the
  $128^2$ run against the $256^2$ one, which `observed_order` does not take.

## `kinet_shear_layer_ensemble` (a physical ensemble, one fixed truth per start, 2026-11-27)

### What it is for

The first ensemble of real flow (`dataset_specs/01_physical_ensemble.md`, Option B;
`FUTURE_EXPERIMENTS_CATALOG.md`, D1 and B1; build-order step 21): evidence for the eight
ensemble metrics on physical members, along lead time, which is the axis their field reports
along (spread and error against lead time; the `spread_skill`, `crps` and `rank_histogram`
cards, "How its field reports it"), and the ensemble ladder (`spread_inflate`, `spread_deflate`,
`bias`, `flow_dependence`, `member_shape`) applied to physical members. The deterministic
metrics score the member mean.

### How it is treated

- **Source.** 51 kinet runs made on 2026-11-27 by the job agent: 17 from each of the stored
  states of `kinet_re5e4` at solver steps 2000, 5000 and 8000, 5000 steps each, every run from
  its own solenoidal velocity perturbation of rms $10^{-3} u_\mathrm{rms}$ on $1 \le |k| \le 16$,
  none unperturbed; saved every 10th step. Records, driver, checks and findings in
  `docs/datasets/logs/kinet_runs/shear_layer_ensemble/` and that README's section "The
  shear-layer ensemble".
- **Conversion.** `convert_kinet_grouped` on each rollout to
  `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1_ensemble/start_<step>/member_<i>_amp1e-03.h5`
  (51 files of 1.051 GB, 53.6 GB, 113 s on a login node): 501 frames, frame $k$ at lead $10k$
  steps, the clock (`time_convection`) zero at the start; density, velocity, vorticity. Checked
  equal to the rollout at frames 0, 1, 250, 500 in every field, on the step index and at both ends
  of the clock (decision 1 for why every frame is kept).
- **Reader.** `kinet_raw` on `member_00_amp1e-03.h5` of the start `dataset.trajectory` names,
  with a new option `members: member_*_amp1e-03.h5` (decision 2): the other 16 files of the folder
  are opened with the same options, checked to share the grid, clock and fields, and returned as
  `Frame.members`; the reader is then an ensemble (`is_ensemble`). Every row carries `lead_time`,
  the time since frame 0 (decision 4).
- **Fields.** Density, velocity, vorticity; vorticity recomputed from velocity on the analysis
  grid, for the truth and for each member (decision 5).

### What part is evaluated

- **Kept:** leads 500 to 5000 steps, every 500th (frames 50 to 500 by the fragment's reduction 50),
  10 leads per start, the three starts swept as trajectories and pooled with
  `combine_runs(..., across="trajectory")`: 30 frames, on the native $256^2$ grid.
  `variogram_score` on $64^2$ at the first and sixth lead (500 and 3000 steps) only
  (`slow_metrics: {variogram_score: {analysis_resolution: 64, every: 5}}`).
- **Why these leads.** The ensemble metrics' field draws them against lead time. From start 2000
  the velocity spread doubles every 455 steps and grows 16-fold by lead 4000, from 5000 and 8000
  it grows 3.0 and 2.0 times by lead 5000; one lead per 500 steps is one per doubling at the
  fastest start. Lead 0 is left out: the perturbation leaves the density untouched, so the density
  members are identical there and every ensemble score is degenerate. The frames of one start are
  one forecast, not independent samples; the three starts are the independent cases.
- **Why $256^2$.** The spread lives at small scales: at start 2000 and lead 5000 the member
  variance over the mean energy is 0.37 at $64 < |k| \le 182$ and $5.7 \times 10^{-5}$ at
  $|k| \le 4$. A coarser grid would average away most of what the ensemble metrics measure.
  `variogram_score` alone goes to $64^2$, because its cost grows with the square of the cell count.
- **Measured cost** (login node, 2026-11-27, `evaluate.py`, one frame, start 2000, lead 500):
  the seven ensemble metrics other than `variogram_score` on `ensemble_miscalibration` (30
  levels), 8.3 s of metrics and 10.8 s of degradation a frame at $256^2$; `variogram_score` on the
  same ladder at $64^2$, 164 s a frame; the 23 deterministic metrics other than the two
  persistence ones on the default ladder (91 levels), 64 s of metrics and 69 s of degradation a
  frame (every one of 16 members is degraded), 226 s wall with the calibration;
  `persistence_distance` 28.5 s of metrics a frame on the same ladder (about 14 minutes more over
  the 30 frames; `persistence_wasserstein` not measured, framework limit 1). Projected for the 30 frames: about 10 minutes for the ensemble metrics, 16
  minutes for `variogram_score` (6 frames), and about 70 minutes for the deterministic metrics,
  which dominate. Reading a frame (17 files) takes 0.1 to 1.4 s.
- **Disk.** 53.6 GB on CFS, of which the evaluated part reads 30 frames of 17 files.

### Decisions and why

1. **Every saved step kept on CFS, not a thinned copy** (agent). The alternatives were every
   50th step (101 frames a run, 10.8 GB) or only the evaluated leads (11 frames, 1.2 GB), each
   needing a stride option in the converter. Kept whole because scratch is purged and these files
   are the only copy of 51 GPU runs, the converter needs no change, the 10-step cadence resolves
   the linear phase (leads 0 to 500, where the amplitude check is exact) that a later spread-growth
   measurement needs, and 53.6 GB is 0.6% of the project's free space (about 9 TB). To reverse:
   delete the files and convert a thinned copy.
2. **A `members` option on `kinet_raw`, not a new reader** (agent; the plan's "options on existing
   readers first"). About 25 lines: a glob in the truth's folder, each match opened as a
   `KinetRawTrajectory` with the same options, a check that it shares the grid, clock and fields,
   the members stacked in `read_frame`, closed in `close`. The ensemble flag is set on the
   instance, which is what `Trajectory.frame` reads. Local files only (a glob cannot list a URL).
   To reverse: delete the option and the configuration.
3. **One fixed truth, `member_00`** (agent, as the coordinator's brief required). The members are
   exchangeable, so any choice is equivalent in distribution; the lowest seed index is a rule
   fixed before any score was computed, and is not to be changed after reading one. Every run as
   the truth in turn was the specification's plan and is wrong: pooled, the error-to-variance
   ratio is $(N + 1)/N$ identically and the pooled rank histogram exactly flat, for any data
   (spec 01, Section 3, correction). The fixed truth's velocity ratio (its squared error from the
   other 16's mean over their mean variance) at leads 500, 1000, 2000, 3000, 4000, 5000: 1.115,
   0.982, 0.686, 0.583, 0.648, 0.581 (start 2000), 1.035, 1.059, 1.332, 1.214, 1.203, 1.084
   (start 5000), 1.040, 0.987, 0.881, 0.851, 1.223, 0.815 (start 8000), against a range over the
   51 single truths of 0.455 to 1.930 at lead 5000. Recorded, not tuned.
4. **`lead_time` on the rows, `lead_step` left null** (agent). `fmeval.analysis` reads a row with
   a `lead_step` as a candidate forecast's row (its damage normalised by the anchor in its own
   frame, left out of the probe summary, drawn as a forecast); an ensemble's ladder rows are not
   that, and its undamaged forecast is the clean level itself. The solver step of a frame is ten
   times its index. To reverse: return `lead_step` from `frame_columns`, after the analysis learns
   to tell an ensemble's rows from a candidate's.
5. **`RecomputingTrajectory` now keeps the members** (agent; a bug fix). `recompute_frame`
   rebuilt a frame with a derived field without its members, so any ensemble with vorticity and
   `recompute_derived` (the default) lost them before the pipeline saw them; the first smoke run
   produced no ensemble row. It now recomputes each member's derived fields from that member's own
   primitives, as `remap_frame` already did. No existing dataset was affected: `synthetic_ensemble`
   sets `recompute_derived: false` and has no velocity.
6. **Registered as evidence** with the label "a physical ensemble of three cases", which says
   that one truth's calibration scatters and gives the range (`configs/cards/default.yaml`).

### Log entries

**2026-11-27, dataset agent (build-order step 21 integrated).**

- Converted the 51 runs (above). The amplitude-check run and the validation runs are not
  converted and stay on scratch.
- Code: `members` (and `window`, for the cylinder) on `KinetRawTrajectory`
  (`fmeval/data/kinet_raw.py`); members kept by `recompute_frame` (`fmeval/derived.py`); the
  `lead_time` comment in `fmeval/pipeline.py`. Configuration
  `configs/dataset/kinet_shear_layer_ensemble.yaml`; page section "A physical ensemble from three
  start states"; registration; `python -m fmeval.cards catalog`.
- Documents corrected for the vacuous check (appended, dated, nothing deleted): spec 01,
  Section 3, Option B and Section 7; `FUTURE_EXPERIMENTS_CATALOG.md`, D1, B1 and their table rows;
  `BUILD_ORDER.md` step 21; `proposals/EXP-spread_skill-perturbed-initial-condition-ensemble.md`.
- Verified through the reader: the velocity spread from start 2000 relative to lead 0 is 1.112,
  1.922, 7.602, 13.95, 16.02, 16.19 at leads 500 to 5000 (the job's table: 1.11, 1.92, 7.6, 13.9,
  16, 16.2); over the 51 single truths at lead 5000 the velocity ratio spans 0.455 to 1.930, as
  the job's; pooled over a start's 17 truths it is 1.0625 to 1e-11 at every lead read. A `data`
  test pins these (`test_the_shear_layer_ensemble_reproduces_the_jobs_spread_and_single_truth_ratios`);
  a synthetic test pins the assembly (`test_members_assemble_an_ensemble_around_a_truth_from_one_folder`),
  both in `tests/test_loader_contract.py`.
- Smoke runs under `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/ensemble_smoke`:
  the eight ensemble metrics on `ensemble_miscalibration` (one frame; `variogram_score` written to
  its own folder at $64^2$), the deterministic panel on the default ladder (one frame).
- Not run: the evidence, and a run of the three starts pooled.

### Open points

- The cards' lead-time figure and binned spread-error diagram are not built; with three cases
  the binned diagram cannot be drawn honestly (spec 01, Section 3, correction).
- The deterministic panel on the member mean costs about 70 minutes on the evaluated part; if
  that is too much, those metrics could run on fewer leads (`dataset.time.reduction=100`).
- No dynamics figure.

## The reference rebuilt on a fine grid (2026-11-27 to 28)

Kareem's rules of 2026-11-27 for every simulation: run it fine enough that it is stable and its
artifacts are small to negligible, rerun on a finer grid unless the current run is shown to be
free of artifacts, simulate the Re 5e4 shear layer on at least 512^2, use the full entropic
solver (`entropic_BGK` with the `entropic` stabiliser), and downsample a fine kinet run with
kinet's coarse graining, deleting the fine run afterwards. This section records how the grid was
chosen and what was rebuilt. Every script, configuration, run record and check output is in
`docs/datasets/logs/kinet_runs/shear_layer_fine/`.

### 1. The measurement

- **Runs.** One initial condition, the shipped case `doubly_periodic/shear_layer` of kinet
  `origin/main` (`e67a1136e`; Re 5e4, Ma 0.1, lambda 80, epsilon 0.05, `use_static_weights=false`
  as the archived run had, cell centres at (i + 1/2)/N), on 256^2, 512^2, 1024^2 and 2048^2 for
  10000, 20000, 40000 and 80000 steps, so all four end at t = 2.2553 as `kinet_re5e4` does, each
  saved every 50 steps of the 256^2 clock (201 frames). Jobs 62135914 (256, 512, 1024) and
  62136446 (2048), one A100 each.
- **The solver is the consistent entropic one.** Every run's resolved configuration has
  `collision.type: entropic_BGK`, `collision.stabilizer.type: entropic` (`max_iterations: 50`)
  and `simulate_equilibrium_closure.F.type: entropic`, kinet's entropic equilibrium (the
  `collision` and `simulate_equilibrium_closure` blocks of each `runs/<run>/resolved_config_*.yaml`). The stabiliser is consistent only
  with that equilibrium; paired with the polynomial one it lets the relaxation factor alpha
  wander and fills the grid scale with energy (another agent's measurement of 2026-11-28, relayed
  by the coordinator). The recorded alpha (`mesoscopic/stability_scale`, 2 being plain BGK) over
  every saved frame stays in [1.99777, 2.00141] on 256^2, [1.99956, 2.00018] on 512^2,
  [1.99997, 2.00003] on 1024^2 and [1.99999, 2.00001] on 2048^2, and in [1.99925, 2.00063] and
  [1.99985, 2.00012] for the Re 1e6 runs on 1024^2 and 2048^2 (`stability_range.py`,
  `checks/stability_range_conv.txt`).
- **Comparison** (`compare_shear_grids.py`). Every run block-averaged onto the stored grids 256^2
  and 512^2, vorticity recomputed spectrally from that velocity as the pipeline does; relative L2
  difference rms(a - b) / rms(b - <b>) frame by frame, as `fmeval.context` measures a
  fluctuation; energy, enstrophy, the velocity energy in the octave shells `spectrum_l2` reads,
  and the position and circulation of the two vortex cores. Output `checks/conv_re5e4.txt` and
  `.json`.
- **The error is a grid error at every time.** The ratio of successive differences
  d(N/2, N) / d(N, 2N), which is 4 for a second-order error, is 4.0 to 4.3 for d(512,1024) /
  d(1024,2048) on every field at every time from step 1000 to 10000, and 3.9 to 6.1 one level
  coarser (`checks/criterion_re5e4.txt`). The differences grow about fiftyfold from the start to
  step 6000 (velocity d(1024,2048): 3.2e-5 at step 50, 1.8e-3 at step 6000) while the ratio stays
  at 4.2. So the flow amplifies the grid error through the roll-up, but linearly: the late-time
  difference between two grids is the early grid error amplified, still falling fourfold per
  halving of the cell, and no part of it is the saturated, grid-independent difference that
  sensitive dependence would leave (my reading of the ratios). This holds over the whole stored
  trajectory; nothing was measured beyond t = 2.2553.
- **Measured differences on 256^2** (relative L2, density / velocity / vorticity):

  | step (t) | 256 vs 512 | 512 vs 1024 | 1024 vs 2048 |
  |---|---|---|---|
  | 50 (0.011) | 6.8e-4 / 8.9e-4 / 8.5e-3 | 1.7e-4 / 1.7e-4 / 1.6e-3 | 4.2e-5 / 3.2e-5 / 2.9e-4 |
  | 2000 (0.451) | 6.8e-3 / 2.1e-3 / 1.2e-2 | 1.5e-3 / 4.4e-4 / 2.0e-3 | 3.7e-4 / 1.1e-4 / 4.7e-4 |
  | 4000 (0.902) | 4.6e-3 / 7.5e-3 / 0.14 | 8.9e-4 / 1.4e-3 / 3.2e-2 | 2.1e-4 / 3.4e-4 / 7.3e-3 |
  | 6000 (1.353) | 2.2e-2 / 3.4e-2 / 0.30 | 4.5e-3 / 7.4e-3 / 7.4e-2 | 1.1e-3 / 1.8e-3 / 1.8e-2 |
  | 7000 (1.579) | 1.6e-2 / 3.2e-2 / 0.37 | 3.3e-3 / 6.6e-3 / 9.6e-2 | 7.7e-4 / 1.6e-3 / 2.3e-2 |
  | 10000 (2.255) | 1.6e-2 / 3.0e-2 / 0.25 | 3.5e-3 / 6.2e-3 / 6.0e-2 | 8.3e-4 / 1.5e-3 / 1.4e-2 |

  The 256 vs 512 row at step 2000 reproduces the earlier batch-2 comparison (0.21% and 1.2%).
  Density at step 0 is uniform, so its relative difference there is not defined.
- **Estimated error of each grid** (Richardson, second order: e_2048 = d(1024,2048) / 3, and
  e_N = d(N, 2048) + e_2048), on 256^2 over the evaluated window, frames 2000 to 10000 every 50th,
  median / largest:

  | grid | density | velocity | vorticity |
  |---|---|---|---|
  | 256^2 (what `kinet_re5e4` was) | 1.5e-2 / 3.0e-2 | 2.8e-2 / 4.7e-2 | 0.28 / 0.42 |
  | 512^2 | 3.4e-3 / 6.7e-3 | 6.4e-3 / 1.1e-2 | 7.2e-2 / 0.13 |
  | 1024^2 | 8.1e-4 / 1.6e-3 | 1.6e-3 / 2.6e-3 | 1.8e-2 / 3.1e-2 |
  | 2048^2 | 2.0e-4 / 4.1e-4 | 3.9e-4 / 6.5e-4 | 4.4e-3 / 7.8e-3 |

  On 512^2 the numbers are the same to two figures.
- **Statistics** against 2048^2 on 256^2 over the window, median / largest: energy 3.7e-4 /
  4.3e-4 (256), 8.2e-5 / 9.4e-5 (512), 1.6e-5 / 1.9e-5 (1024); enstrophy 1.7e-3 / 5.8e-3,
  5.8e-4 / 1.4e-3, 1.2e-4 / 2.9e-4; vortex cores within 0.07 / 1.7, 0.02 / 1.7 and 0.00 / 0.5
  cells of the 256 grid (the largest at step 2000, before the cores are compact), circulation
  5.4e-3 / 2.3e-2, 6.4e-4 / 3.1e-3, 1.3e-4 / 1.1e-3. The velocity energy per octave shell agrees
  to 1e-3 or better at |k| <= 4 on every grid, but at |k| = 64 and 128 the 256^2 run is off by
  0.19 and 0.88 (median; up to 1.3 and 22), 512^2 by 0.04 and 0.15, 1024^2 by 0.007 and 0.03.
  The 256^2 run's spectral tail is clean but wrong: its grid-scale shells hold far less energy
  than the converged flow's.
- **The archived reference against the new runs** (`dc804f`, an older kinet with nodes at
  i/(N - 1)). At step 0 it differs from the new 256^2 run by 1.5e-2 in velocity and 7.0e-2 in
  vorticity, the node placement alone; over the window by up to 5.5e-2 and 0.47. Against the
  new 1024^2 run it is no closer (up to 6.4e-2 and 0.48). Its vortex cores sit within 0.3 to
  2.7 cells of the new 256^2 run's, with circulation 0.2% to 6% higher; the new runs keep both
  cores at the symmetric points (63.5, 63.5) and (191.5, 191.5) to 0.2 cells, the old run
  does not. Seen side by side at steps 2000, 5000, 8000 and 10000 it is the same vortex pair with
  the same filament topology, its filaments differing in detail by as much as two grids of the
  new solver differ. The agent judged this the same flow, not a visibly different one, and went
  on; the old file stays on CFS.

### 2. The criterion and the grid chosen

- **Criterion.** The estimated solver error of every stored field, at every evaluated frame, must
  be below the change that the mildest level of each degradation axis makes to that field at
  that frame, for every axis except the two noise axes. A metric must respond to the
  degradation and not to the solver, so the solver's own departure from the converged flow must
  be smaller than the smallest change the ladder asks a metric to see. The changes are read from
  the recorded evidence run on `kinet_re5e4` (`results/comparison_1793302178`, frames 2000 to
  10000 every 50th, `energy_changed`, whose square root is the same relative L2 change); gain
  and bias change every field by exactly 0.01 of its fluctuation rms at their mildest strength,
  by construction. The two noise axes are excluded: their mildest levels (additive 1e-3,
  multiplicative 1e-4 of the fluctuation rms on velocity and vorticity) are set below anything a
  solver grid reaches on vorticity (2048^2 is at 4.4e-3, and 1e-3 would need about 4096^2 and
  1e-4 about 16384^2), and their change is white noise at the grid scale, a different kind of
  change from a smooth solver error. `checks/criterion_re5e4.txt` has every axis.
- **The mildest levels** (median change over the window): density, `coarsen_bandlimited` 2 at
  1.7e-3, `highpass_ideal` 0.45 at 4.4e-3, `translate_subpixel` 0.125 at 4.6e-3, gain and bias
  1e-2, the blurs 1.6e-2 to 1.9e-2; velocity, `coarsen_bandlimited` 1.5e-3, `translate_subpixel`
  3.8e-3, gain and bias 1e-2, the rest above 2e-2; vorticity, gain and bias 1e-2,
  `translate_subpixel` 3.3e-2, `coarsen_bandlimited` 6.7e-2, the blurs 6.8e-2 to 0.12.
- **Result.** 512^2 fails on all three fields (vorticity error above gain at 94% of the frames
  and above the sub-cell shift at 91%; velocity above `coarsen_bandlimited` at 81%). 1024^2
  fails on vorticity against gain and bias (error above 1e-2 at 73% of the frames, up to 3.1
  times it) and on velocity against `coarsen_bandlimited` (54% of the frames, up to 3.1 times).
  2048^2 passes on velocity and vorticity at every frame and on density at 94% of them.
- **Where it is marginal.** (1) Vorticity on 2048^2 against gain and bias: the error is 0.44 of
  the 1% change at the median frame and 0.78 at the worst, so below it but within a factor of
  two. (2) Density on 2048^2 against `coarsen_bandlimited` 2: below it at 94% of the frames; at
  the other 6% that level changes density by less than 1e-4, because density keeps almost no
  energy at the scales a factor-two coarsening removes, and the ratio reaches 3.4. (3) The noise
  axes are excluded, as said. (4) The estimate assumes the finest run's error is a third of its
  difference from 1024^2, which the measured ratios of 4.0 to 4.3 support but do not prove for
  the finest grid itself.
- **Chosen: 2048^2**, coarse-grained to the stored grids. Cost: 15 ms a step on one A100 (1.2e9
  cell-steps a second with the entropic solver), 20 minutes for the 80000 steps of the trajectory
  without the saving of every step.

### 3. The Re = 1e6 run measured, not rerun (2026-11-28)

- **Runs.** The same case at Re 1e6 on 1024^2 (the grid `kinet_re1e6` was simulated on) and on
  2048^2, 40000 and 80000 steps, saved every 50 steps of the 256^2 clock; jobs 62136447 (both)
  and 62137318 (the 2048^2 run resumed at step 71214 after kinet's walltime guard stopped it).
  A resumed run restarts its save cadence at the resume, so the 2048^2 run's frames after step
  71214 of its clock fall 14 steps off the common clock until its last; the comparison uses the
  140 of the window's 161 frames that both runs hold (frames 2000 to 8900 and 10000).
- **Measured** (relative L2, median / largest over those frames; `checks/conv_re1e6.txt`,
  `checks/re1e6_summary.txt`): 1024^2 against 2048^2 differs on the 128^2 analysis grid of the
  Reynolds-ladder sweep by 8.9e-4 / 6.8e-3 in density, 2.3e-3 / 1.2e-2 in velocity and 3.3e-2 /
  0.16 in vorticity; on 256^2 by 9.3e-4 / 6.9e-3, 2.8e-3 / 1.2e-2 and 7.7e-2 / 0.26; on the stored
  1024^2 by 1.1e-3 / 6.9e-3, 3.4e-3 / 1.3e-2 and 0.18 / 0.39. The difference grows with time, to
  1.2e-2 in velocity and 0.16 to 0.39 in vorticity at the end. On 256^2 it is 2.3 times the
  Re 5e4 difference between the same two grids in velocity and 5.7 times in vorticity at the
  median frame, and 8 and 18 times at the last. The archived `kinet_re1e6` file (`85db0e`, the older kinet, nodes at
  i/(N - 1)) differs from the new 1024^2 run on 256^2 by 3.6e-3 in velocity at step 0 and up to
  3.1e-2 in velocity and 0.50 in vorticity late.
- **What it means (inference).** With two grids only, the order is not measured; if the error is
  second order as at Re 5e4, the 2048^2 run's own vorticity error is about a third of its
  difference from 1024^2, that is up to 5e-2 on 128^2, 9e-2 on 256^2 and 0.13 on 1024^2, which
  fails the criterion above on every grid it is read on. Meeting it on vorticity against gain
  and bias (1e-2) would need about 4096^2 on the 128^2 analysis grid and about 8192^2 on the
  stored 1024^2 grid (each halving of the cell dividing the error by four; my arithmetic).
- **Cost of a compliant rerun** (my arithmetic from the measured 15 ms a step on 2048^2 and the
  cell count): 4096^2 is about 60 ms a step, 160000 steps, 2.7 GPU-hours of stepping, plus the
  saving of every 16th step for a 1024^2 file on the 256 clock, 8 TB of fine output that kinet's
  coarse graining reads at about 0.1 s per saved frame and field (another 2 to 3 GPU-hours);
  8192^2 is about 0.24 s a step, 320000 steps, 21 GPU-hours of stepping alone. The 4096^2 run
  measured against the 2048^2 one would settle the order first, about 3 GPU-hours with sparse
  saving. None of this fitted the twenty GPU-hours of this work after the Re 5e4 reference and
  its ensemble, so `kinet_re1e6` was left unchanged with its grid error an open point, until it was
  withdrawn the same day (section 7).

### 4. The new reference and the files it replaces (2026-11-28)

- **The run.** `ref_N2048`: the convergence configuration on 2048^2 for 80000 steps, saving
  every 8th step (every step of the 256^2 clock), with `case.physics.output_variables=[]` (kinet's
  coarse graining recomputes vorticity anyway) and no VTKHDF copy; job 62138338 (regular queue,
  1 h 47 min of job time: 64 min of stepping and writing, 23 min of it stepping, then 36 min
  coarse-graining to 512^2 and 5 min from 512^2 to 256^2). Identity key `3534c871`. It is the same
  simulation as the 2048^2 convergence run: its 256^2 tier equals that run block-averaged to
  5e-16 at all 201 shared frames (`checks/check_reference.txt`), so every number of sections 1
  and 2 describes this file. Its relaxation factor stayed in [1.999991, 2.000011].
- **Coarse graining** (`kinet.apps.coarse_grain`, block mean, `time_method=last`): the fine
  rollout to 512^2 with `task.temporal_factor=8` (the save cadence, so each coarse frame is one
  saved step) and `task.chunks={T:8}`, then the 512^2 tier to 256^2 with `temporal_factor=1` and
  `source_tier=512`. Reading one window per chunk matters: with kinet's automatic chunks the
  coarse graining of a thinned rollout reads the unsaved slots through strided selections and
  did not finish one field of a one-tenth test in 18 minutes (job 62137233). Both tiers were
  checked against the fine rollout before it was deleted (`check_coarse.py`: every saved step
  present, the clock's last entry equal, the block mean at the initial state and three frames
  to 4e-16), and against each other (equal at every 500th frame).
- **The dev run.** `dev_N2048`, the same configuration for 800 steps, coarse-grained the same way
  (job 62137233); its 101 frames equal the reference's first 101 to 5e-16 in density and
  velocity and 7e-15 in vorticity, on the same clock.
- **Converted** (`python -m fmeval.data.convert_kinet`, login node, about a minute each) into
  `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1/`:
  `D2Q9_shape-256-256_T-10000_H-3534c871_cg-2048.h5` (20 976 046 824 bytes, 10001 frames),
  `D2Q9_shape-512-512_T-10000_H-3534c871_cg-2048.h5` (83 896 898 280 bytes, 10001 frames), and `D2Q9_shape-256-256_T-100_H-7e761ca2_cg-2048.h5`
  (211 866 600 bytes, 101 frames). `write_well_copy.py` wrote
  `D2Q9_shape-256-256_T-10000_H-3534c871_cg-2048_well-format.h5` (10 486 912 744 bytes) from the
  256^2 file. Each flat file reads back equal to its tier at every 100th frame and on the whole
  clock (`checks/check_converted.txt`); the 256^2 clock equals the archived file's to 4.4e-16 at
  all 10001 frames, so the stored clock and frames are unchanged. The Well copy reads equal to the
  raw file to float32 rounding (`test_raw_and_well_readers_agree_on_the_same_simulation`).
- **Configurations.** `kinet_re5e4`, `kinet_re5e4_dev`, `kinet_re5e4_512` and `well_re5e4` now
  name these files. `kinet_re5e4_512` loses `reader.frame_stride: 2`: the new file stores
  kinet_re5e4's clock, every second 512^2 step, because saving every fourth 2048^2 step to keep
  every 512^2 step would have doubled the 2 TB of fine output; its evaluated frames, every 400th
  of 2000 to 10000, are the same physical times as before. The stored frames of the other three
  are unchanged. This supersedes, for `kinet_re5e4_512`, the source, `frame_stride` and clock of
  its section above and the consequence drawn in the node-placement entry: the configuration now
  reads the same simulation as `kinet_re5e4`, so the two are nested exactly, and its evidence label
  in `configs/cards/default.yaml` says so.
- **What a consumer reads, and why every step of the 256^2 clock is still stored.** The default
  selection reads frames 1, 51, 101, ... (start 1, reduction 50), the evidence window frames
  2000, 2050, ..., the web test frames 5000 and 5001, the documented `dataset.time.reduction=1`
  every frame, and `kinet_re5e4_dev` frames 0 to 100. Storing every 50th step would have broken
  the first and the last two; storing every step costs 21 GB on CFS and 2 TB of fine output on
  scratch for an hour, which was affordable. The ensemble no longer reads populations from this
  file (section 5).
- **Smoke runs** (`python evaluate.py 'metrics=[mse]' degradation=quick` on a login node, each a
  few frames, under `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/shear_fine_smoke`):
  `kinet_re5e4` (frames 5000, 7500, 10000), `kinet_re5e4_dev`, `kinet_re5e4_512` and `well_re5e4`
  each ran and exited 0. The calibration resolved real scales: 132, 197 and 34 cells for density,
  velocity and vorticity.
- **What each old file now is.** Nothing on CFS was deleted or overwritten.
  `D2Q9_shape-256-256_T-10000_H-dc804f.h5` (167 GiB) is the archived 256^2 run: still the target
  file of `forecast_re5e4`, whose predictions were made against it, and the file
  `tests/test_forecast.py` and `tests/test_capabilities.py` read by path; no configuration names
  it now. `..._dc804f_well-format.h5` and its `_first_half`, `_testing` and `data/` siblings are
  its Well copies, read by nothing. `D2Q9_shape-256-256_T-100_H-04a8a1.h5` (the old dev file) and
  `D2Q9_shape-512-512_T-20000_H-56d32e.h5` (1.43 TB, the old 512^2 run) are read by nothing; the
  shear-layer ensemble of step 21 under `sys_Re-5e4_Ma-1en1_ensemble/` started from `dc804f`'s
  populations and is superseded by section 5. `latest.h5` still points at the old dev file.
- **Deleted** (each listed first, by explicit path, all written by this work on scratch):
  the reference's fine rollout (2 013 641 873 699 bytes), the dev run's (20 501 873 543), the
  one-tenth test's (201 696 418 673, with its unfinished 256^2 tier of 428 104 193), and the six
  convergence rollouts (741 915 145; 2 965 254 974; 11 856 853 550; 47 419 515 991; and at
  Re 1e6 11 856 668 206 and 47 889 282 215), each after its comparisons were saved as text.
- **Not published.** The published copy under `/global/cfs/cdirs/m4790/www/Data/` (served at
  `paths.data_url`) still holds only `dc804f` and `04a8a1`. Copying the new 256^2 file and the new
  dev file there was refused by the agent's permission check, so a machine without CFS cannot read
  `kinet_re5e4` or `kinet_re5e4_dev` until a person copies
  `D2Q9_shape-256-256_T-10000_H-3534c871_cg-2048.h5` and `D2Q9_shape-256-256_T-100_H-7e761ca2_cg-2048.h5`
  into that folder. `tests/test_web_data.py` (marked `web`, skipped by default) names the new
  files and fails until then.

### 5. The ensemble rerun on 2048^2 (2026-11-28)

- **Runs.** The step-21 recipe on the new reference: from each of its states at steps 2000, 5000
  and 8000 of the 256^2 clock, 17 runs of 5000 steps (40000 steps on 2048^2), each from its own
  solenoidal velocity perturbation of rms 1e-3 u_rms on 1 <= |k| <= 16, entered as
  F + Feq(rho, u + du) - Feq(rho, u), seeds `SeedSequence([20261127, start, member])` as before,
  saved every 10 steps of the 256^2 clock; plus, from step 2000, member 0's seed at amplitude 1e-2
  (the amplitude check) and a 100-step continuation with du = 0 saved every step (the control).
  Jobs 62140509, 62140510 and 62140511 (regular queue, 3 h 53 min, 3 h 47 min and 3 h 36 min),
  driver `shear_layer_fine/ensemble_driver.py`, the step-21 driver changed in four ways: the grid
  and the clock are arguments; the start state is the case's initial condition stepped f * S
  steps in the same process (the archived 256^2 file held populations, the new reference stores
  none), kept as one state file per start until the ensemble was done; each member's fine rollout
  is coarse-grained to 256^2 by kinet's block mean in a worker process while the next member
  runs, checked, and deleted; and the reference check is made afterwards by
  `ensemble_checks.py validate` when the reference file does not yet exist. Each member took
  12 to 13 minutes of stepping (18 to 20 ms a step, writing 118 GB) and 1 to 4 minutes of
  coarse graining.
- **Checks** (`checks/validation.txt`, `checks/ensemble_results.txt`, the archived checks script
  adapted to read the coarse files and lead in steps of the 256^2 clock):
  - every start state, block-averaged, equals the reference file's frame to 4.6e-16 of the
    largest velocity and 4.4e-16 in density, so the ensemble continues the reference itself;
  - the du = 0 control reproduces the reference's next 100 frames to 7.2e-13 in density and
    7.0e-13 in velocity (the step-21 control reached 2e-10);
  - every perturbation, block-averaged to 256^2: rms 0.9967 to 0.9970 of its target (the block
    mean damps |k| = 16 by 0.3%), spectral divergence over vorticity below 2.3e-12, energy
    outside the band below 5.5e-26, density untouched to 6.7e-16;
  - two members of different seeds differ by 0.983 of sqrt(2) times the amplitude at lead 0;
  - the 1e-2 run departs from the reference ten times as far as the 1e-3 run of the same seed to
    lead 1000 (ratio 1.000 to 1.001) and less beyond, as nonlinearity sets in (0.67 to 0.89);
  - every member reached its last step, its coarse file holds all 500 saved steps and the fine
    run's last time, its last frame is the block mean of the fine one exactly, and its relaxation
    factor stayed within [1.999990, 2.000011].
- **What changed against the 256^2 ensemble.** From start 2000 the velocity spread grows 1.12,
  1.89, 7.98, 14.7, 16.1 and 15.1 times its lead-0 value at leads 500, 1000, 2000, 3000, 4000
  and 5000 (step 21: 1.11, 1.92, 7.6, 13.9, 16, 16.2), doubling about every 480 steps between
  leads 1000 and 2000; from 5000 and 8000 it grows 3.09 and 2.10 times by lead 5000 (3.0 and 2.0).
  The member variance over the mean velocity energy at start 2000 and lead 5000 is 0.34 at
  64 < |k| <= 182 and 4.5e-5 at |k| <= 4 (0.37 and 5.7e-5). Over the 51 single truths the
  velocity error-to-variance ratio spans 1.03 to 1.11 at leads 0 and 10 and 0.64 to 2.00 at lead
  5000 (step 21: 1.02 to 1.12 and 0.46 to 1.93). The fixed truth, member 0, has at leads 500, 1000,
  2000, 3000, 4000 and 5000 the velocity ratio 0.995, 0.845, 0.691, 0.660, 0.681, 0.648 (start
  2000), 1.066, 0.977, 0.845, 1.156, 0.990, 1.017 (start 5000) and 1.055, 1.047, 0.983, 0.838,
  0.909, 0.835 (start 8000). Recorded, not tuned.
- **Converted** (`convert_kinet_grouped`, login node, about a minute a start) into
  `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1_ensemble_cg-2048/start_<step>/member_<i>_amp1e-03.h5`:
  51 files of 1 050 820 784 bytes, 53.6 GB, 501 frames each, frame k at lead 10 k on the clock
  zeroed at the start. Every file reads back equal to its coarse file at frames 0, 250 and 500 and
  on its whole clock (`checks/check_converted_ensemble.txt`). One difference from the step-21
  files: `time_index` counts frames (0 to 500), not solver steps, because a coarse-grained file
  numbers its frames; nothing reads it for this dataset (only the `cell` reader option does).
  The amplitude-check run and the control are not converted and stay on scratch.
- **Configuration.** `kinet_shear_layer_ensemble` now reads `sys_Re-5e4_Ma-1en1_ensemble_cg-2048`;
  its frames, leads, reader options and evaluated part are unchanged, and its comments and the
  page carry the new numbers. The data test
  `test_the_shear_layer_ensemble_reproduces_the_jobs_spread_and_single_truth_ratios` reads the new
  checks file and pins the fixed truth's 0.6482.
- **Superseded files.** `sys_Re-5e4_Ma-1en1_ensemble/` (the 51 step-21 runs from the archived
  256^2 run's populations, 53.6 GB) was read by nothing and was deleted from CFS on 2026-11-28 by
  the orchestrator, on Kareem's instruction of 2026-11-28 for files nothing reads any more ("only delete them if you made them"). It was
  made by this project on 2026-11-27; `kinet_runs/shear_layer_ensemble/` regenerates it.
- **Deleted.** The 53 fine member rollouts (6 151 922 434 293 bytes in all), each by the driver
  after its coarse file passed the checks; the 51 converted coarse files on scratch (53 605 931 190
  bytes); and the three start states (402 653 934 bytes each).

### 6. GPU time, and what stays open (2026-11-28)

- **GPU time** (Slurm elapsed, one A100 a job): 14.7 GPU-hours. The convergence set 1.6
  (jobs 62135914, 62136446, 62136447, 62137318 and the dev and timing test 62137233), the
  reference 1.8 (62138338), the ensemble 11.3 (62140509 to 62140511) and two failed driver tests
  0.1 (62138849, 62139313: a scrambled velocity layout and a renamed kinet method, both fixed
  before the regular jobs). Job 62136564 was cancelled before it started.
- **Open.**
  - `kinet_re1e6` carried a solver error of the order of a tenth of its vorticity on the grids it
    was read on (section 3). Closed on 2026-11-28 by withdrawing it (section 7).
  - The new files are not published under `paths.data_url` (section 4).
  - The recorded evidence on every metric card, and the degradation exemplars drawn from frame
    5000 of `kinet_re5e4`, still describe the archived 256^2 run until the evidence step is run
    again (`docs/recipes/add-a-dataset.md`, step 5; reserved for the owner).
  - `kinet_shear_layer_refinement` was left as it is. Its finest member is a 512^2 run of the
    older `perf/cleanup` kinet; a 2048^2 run to t = 0.451 with its cadence (16000 steps saved every
    160) would cost about five GPU-minutes and make the sequence 128, 256, 512, 1024 against
    2048, if the refinement dataset is to measure the solver's error against a converged run
    rather than against a grid only four times finer than its coarsest candidate.

### 7. `kinet_re1e6` withdrawn, `forecast_re5e4` kept under a label (2026-11-28)

Kareem, on the two points section 6 and section 4 left open: "withdraw kinet_re1e6 and keep the
forecast dataset with a label". Earlier the same day, on the cost of a compliant Re 1e6 run:
"why do you need to get to Re=1e6? That is very high".

- **`kinet_re1e6` withdrawn.** Removed: `configs/dataset/kinet_re1e6.yaml`; the sweep option
  `configs/dataset_family/reynolds_ladder_2d.yaml` (below); its entries in `evidence_datasets`
  and `evidence_dataset_properties`; its four dynamics figures under `docs/datasets/_generated/`;
  its row, figure and comparison on the dataset page; `judgements/009`, whose choice (run the
  ladder on Re 5e4 and Re 1e6) this reverses; and its `not_run` entry on
  `persistence_wasserstein`. Kept: the file on CFS (`sys_Re-1e6_Ma-1en1/`, 11.4 TB, made before
  this project), its solver configuration under `docs/datasets/logs/kinet_runs/kinet_re1e6/`,
  and the convergence measurement of section 3 with its records in
  `kinet_runs/shear_layer_fine/`, which is the reason for the withdrawal.
- **What the metric cards lose.** 24 cards cited run `comparison_1793846600` on it (161 frames
  on the 128^2 analysis grid, code at `adbdc88`). Each card's subsection "On `kinet_re1e6`",
  the reading under it, the sentences elsewhere that quoted its numbers, and its record in the
  card's fingerprint were removed; the run folder stays in the results archive on scratch.
  Nothing else on a card came from that run. The removal was done by deleting the subsection
  and the run from each card's regeneration command, not by regenerating the cards, so every
  other recorded number is unchanged.
- **The family's sweep option went with it** (agent's choice). `reynolds_ladder_2d` is left
  with one member, `kinet_re5e4`, and `tests/test_configs.py` requires two of a sweep, since
  one member compares nothing. The option was deleted and the test kept, not loosened. The
  family tag on the shear-layer configurations (`_reynolds_ladder_2d.yaml`), the sweep's code
  (`fmeval.io.FamilyComparison`) and report section 12 stay for the next member; `issues/011`
  says what one needs: a run simulated fine enough for its Reynolds number, a lower one being
  the cheaper choice, and the option restored from the git history. Since 2026-11-29 a lower one
  is the only choice: Kareem ruled out any simulation above Re 5e4 (`BUILD_ORDER.md`, decision 20).
- **`forecast_re5e4` kept as it is.** Its targets are the archived 256^2 run (`dc804f`, section
  4), which differs from the 2048^2 run `kinet_re5e4` now reads by up to 6% of the rms velocity
  and half the rms vorticity over frames 2000 to 10000. Its label in `evidence_datasets` now
  says so, and that a score on it says how well a prediction reproduces that run. No file,
  reader option or recorded number changed; the label appears in every card's
  "Across the experiments" table through `python -m fmeval.cards catalog`. The alternatives
  not taken were withdrawing it and replacing its predictions, which needs whoever made them.

## 2026-11-30: the page brought to the dataset-page standard, with a video (page agent)

- **The page** (`docs/datasets/reynolds_ladder_2d.md`) now opens with the five sections of
  `docs/recipes/add-a-dataset.md`, step 6, in order. Existing text was moved, not rewritten, and
  no measured number, configuration name or link was removed (checked by script against the
  previous version): the solver sentence of "The problem" went to "How it was generated"; the
  table "Variations of this problem in the repository" became a subsection of "How it was
  generated", each configuration's first cell gaining a GitHub link to its configuration and to
  its solver configuration (for `forecast_re5e4`, to the README section that says none is
  recorded and to the targets' archived `dc804f.yaml`; for the ensemble, to its driver and its
  arguments); the five still figures and the development dataset's caption went to "The
  dynamics". "The Reynolds ladder", "What the evaluation sees", "The grid", "The shear layer on
  three nested grids", "A physical ensemble from three start states" and "Forecast pairs" follow
  unchanged, so every anchor still resolves. The Roy (2005) equation of "Forecast pairs" is now
  Eq. (2), and the two sentences citing it say "Equation (2)", because the new initial-condition
  equation comes first as Eq. (1).
- **New:** the initial condition as Eq. (1); a per-configuration "What it tests" table, taken
  from section 1 of each configuration in this log, from the labels and comments in
  `configs/cards/default.yaml`, from `CLAUDE.md` ("Evaluation protocol") and from build-order
  steps 3, 19 and 21; "Why this is the right test" with its limits; a table of the key
  variables of the $2048^2$ run with where each is set, read from
  `kinet_runs/shear_layer_fine/runs/ref_N2048/config.yaml`, its `RUN.txt` and `runs_ref.txt`, the
  time unit from spec 02, Sect. 5.1; a References section; and the video.
- **Gaps filled, each from a source opened on 2026-11-30.** (1) Where the initial condition comes
  from and that it is a standard hard case for under-resolved solvers: Dellar (2001, *Phys. Rev.
  E* 64, 031203), the author's copy at people.maths.ox.ac.uk/dellar, decoded by a small stream
  decoder because no PDF tool is installed (Sect. VII.B, Eq. 49, the same profile with $k = 80$,
  $\delta = 0.05$; Fig. 2, two spurious vortices from the D2Q9 lattice-Boltzmann equation on
  $128^2$ at Re $10^4$; the sentence on the well-resolved $256^2$ runs); Asinari et al. (2012,
  *J. Comput. Phys.* 231(15), 5109–5143, volume and pages from Crossref), read via ar5iv
  (Sect. 2.5.3, Eqs. 12–13, the same profile and parameters); the abstracts of Brown and Minion
  (1995, *J. Comput. Phys.* 122(1), 165–183) and Minion and Brown (1997, 138(2), 734–765) through
  their OSTI records, pages from Crossref. kinet's `kinet/initialization/shear_layer.py`
  (worktree `shear_fine`, at the reference's commit) gives Eq. (1) and attributes it to Brown and
  Minion 1995. (2) What "weakly compressible" means for a lattice-Boltzmann solver: Dellar
  (2001), abstract. (3) What the Well format is: Ohana et al. (2024, arXiv:2412.00568), abstract
  only. That the filaments make the flow a test of the double penalty, and that a known
  under-resolution failure makes it a sound test of solver-quality metrics, are marked on the
  page as our reasoning.
- **Not filled.** The full texts of Brown and Minion (1995) and Minion and Brown (1997) are behind
  the publisher and were not opened: the page cites their abstracts only, and the claim that
  kinet's profile is Brown and Minion's rests on kinet's docstring and on Dellar's and Asinari's
  statements that it is Minion and Brown's. The definition of the Reynolds number in kinet (which
  length and speed) was not checked, so the page gives no viscosity. Crossref lists only Brown as
  author of the 1995 paper, OSTI lists Brown and Minion; the page follows OSTI.
- **The video.** `python -m fmeval.cards dynamics kinet_re5e4 --video vorticity` wrote
  `docs/datasets/_generated/kinet_re5e4_dynamics.webm` (115 075 bytes) and its JSON: every 83rd
  stored frame from frame 1 to frame 9878 of the default time selection, 120 frames at 12 frames
  per second, 10.0 s, VP9, yuv420p, 600 by 500 pixels (`ffprobe`), on the colour range
  $[-0.0177, 0.0177]$. Two frames were extracted and looked at: the layers rolling up at
  $t = 0.56$ and the vortex pair with its filaments at $t = 1.87$. **No second or third video:**
  the command draws a configuration's own fields only, so a video of the ensemble would show its
  truth without the members, of `forecast_re5e4` its targets without the predictions, and of the
  refinement its $512^2$ reference without the candidate; each would look like the
  `kinet_re5e4` video. Showing members diverging or a prediction beside its target would need a
  change to `fmeval/cards/dataset_figures.py`, which was not made.
- **Found out of date and corrected in the same change.** "The shear layer on three nested
  grids" said the $256^2$ run's departure from the $512^2$ run is "the discretisation error of
  the grid `kinet_re5e4` itself runs on". Since 2026-11-28 `kinet_re5e4` is simulated on
  $2048^2$ and only stored on $256^2$, so the sentence now says the departure is the error of
  a run on the grid `kinet_re5e4` is stored on. No number changed; section 6 of the previous
  entry already records that the refinement itself was left as it is.
- **Verified:** the default test suite, `python -m fmeval.cards check --all`, and
  `mkdocs build --strict`, with the video's `src` resolving in the built page and the generated
  "Metrics tested on it" section present. **Not verified:** playback in a browser.

## 2026-11-30: the video's record regenerated (fix agent)

- `python -m fmeval.cards dynamics kinet_re5e4 --video vorticity`, the caption's command, was run
  again so the video's JSON records its (empty) `overrides`, which the video command did not
  record when it was first drawn. The new video is byte-identical to the old (115 075 bytes), and
  the JSON differs only by `"overrides": []`.

## 2026-11-30: the solver named NeurDE, with its commit per configuration (rename agent)

- **Why.** Kareem, 2026-11-30: "Make sure the simulated datasets say with what code they were generated from. For kinet, use NeurDE, I will be changing the repo name from kinet to NeurDE." The page's prose now calls the solver NeurDE. Identifiers keep `kinet`,
  because renaming them would break configurations, commands, data paths and links: configuration
  names, the readers, the converter, data paths, `kinet_runs/`, module paths such as
  `kinet/reference/...`, and anything in backticks. The repository is linked as `khegazy/kinet`,
  which GitHub redirects after a rename. `## How it was generated` says once, in the same sentence
  as every other page, that NeurDE was previously named kinet and which names keep the old one.
- **Code now stated** in `## How it was generated`, with a new `Code` row in the key-variables
  table: NeurDE `origin/main` at `e67a1136e` (full hash in the row, no uncommitted changes) for
  `kinet_re5e4`, `kinet_re5e4_512`, `well_re5e4` (the same data, written in The Well's format by
  this repository's `write_well_copy.py`), `kinet_re5e4_dev` (its own 800-step run, same commit) and
  `kinet_shear_layer_ensemble`; `perf/cleanup` at `d1cd353b8` for `kinet_shear_layer_refinement`;
  the archived run whose frames are `forecast_re5e4`'s targets (`dc804f`) by an earlier NeurDE whose
  commit is not recorded. Who produced the forecasts stays "not recorded". Sources:
  `kinet_runs/shear_layer_fine/runs/ref_N2048/RUN.txt` and `dev_N2048/RUN.txt`,
  `shear_layer_fine/ensemble/job_*/header.txt`, `shear_layer_refinement/*/RUN.txt`, and the run
  archive README, sections "`kinet_re5e4`: `dc804f`" and "`forecast_re5e4`".
- **Verified:** a script compared the page before and after: every number, link and backticked
  token survives; the default test suite, `python -m fmeval.cards check --all` and
  `mkdocs build --strict` pass. No number changed.

## 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The `kinet_re5e4` stills and video and the `kinet_re5e4_dev` stills redrawn; both are tested on the stored $256^2$ grid, so the numbers are unchanged. Three new stills of what is scored against a reference, each drawn by `python -m fmeval.cards dynamics <name> --scored vorticity` at the configuration's last tested frame on its tested grid, the fields on one colour range and each one's difference from the reference below it: `kinet_shear_layer_ensemble` (start 2000, frame 500, lead 5000 steps; the truth `member_00` beside members 1 to 4 of 16; differences up to $6.9 \times 10^{-3}$ on a field of $\pm 0.016$), `forecast_re5e4` (with `--override analysis_grid.resolution=64`, the grid the pooled runs are tested on; frame 59, the tenth prediction step of the $64^2$ run's forecast from step 1250), and `kinet_shear_layer_refinement` (frame 100, $t = 0.451$; the $512^2$ run block-averaged by 2 beside the $256^2$ run). Embedded in "The dynamics"; the sentence in "Forecast pairs" that no figure is drawn for `forecast_re5e4` now points to its still.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).

### 2026-11-30: the side-by-side stills call the scored field the "candidate"

- **What changed.** `fmeval/cards/dataset_figures.py` titled the second panel of each `--scored` still "prediction", although on this page what is scored is a solver run, a degraded rerun or a computed field, not the output of a model; it now says "candidate". This page's side-by-side stills were redrawn with the commands and overrides their JSON records, and any caption that quoted the old title now quotes the new one.
- **Verified.** The redrawn JSON differs from the committed one only in the panel title; every number is unchanged.

### 2026-12-01: the rebuilt files published

- **What.** Kareem, 2026-11-30: "When everything is done, you can copy the data to the public
  folder". `D2Q9_shape-256-256_T-10000_H-3534c871_cg-2048.h5` (20 976 046 824 bytes, read by
  `kinet_re5e4`) and `D2Q9_shape-256-256_T-100_H-7e761ca2_cg-2048.h5` (211 866 600 bytes, read
  by `kinet_re5e4_dev`) were copied from
  `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1/`
  to the same path under `/global/cfs/cdirs/m4790/www/Data/`, served at `paths.data_url`, each
  written under a temporary name and renamed when complete. This supersedes the "Not published"
  point of the 2026-11-28 entry.
- **Kept there.** `D2Q9_shape-256-256_T-10000_H-dc804f.h5`, the archived run whose frames are
  `forecast_re5e4`'s targets, and `D2Q9_shape-256-256_T-100_H-04a8a1.h5`, the old development
  file, which no configuration reads now; nothing in the public folder was deleted.
- **Verified.** Each copy is byte-identical to its original (`cmp`), and
  `pytest -m web tests/test_web_data.py`, which reads the published files over HTTP, passed
  (5 passed).

### 2026-12-01: unused files deleted (cleanup agent)

- **Why.** Kareem, 2026-12-01: "removed old stuff if it is not being used and if it will not be
  used in the future". An audit listed the project's own files that nothing reads and nothing
  will, and the coordinating session deleted them on 2026-12-01. The audit's table is not
  committed, so this entry is the deletion record for this page: every path below with its size
  in bytes.
- **Deleted from the public folder:**
  `/global/cfs/cdirs/m4790/www/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1/D2Q9_shape-256-256_T-100_H-04a8a1.h5`
  (1 794 662 470 bytes), the public copy of the old development file. This supersedes the "Kept
  there" point of the previous entry: the public folder now holds `3534c871_cg-2048`,
  `7e761ca2_cg-2048` and `dc804f`. The CFS original of `04a8a1`, made before this project, stays,
  and `latest.h5` still points at it.
- **Deleted from scratch** (a folder's size counts a hard-linked `rollout.h5` and
  `rollout.vtkhdf` pair twice):
  - `/pscratch/sd/k/khegazy/kinet_datasets/shear_layer_ensemble` (199 700 487 143 bytes): the
    rollouts of the first ensemble (build-order step 21), with its amplitude-check run and its
    `_validation/` runs. Its converted files were deleted from CFS on 2026-11-28 (section 5);
    `kinet_runs/shear_layer_ensemble/` holds the record that regenerates it.
  - `/pscratch/sd/k/khegazy/kinet_datasets/shear_layer_re5e4` (3 685 505 641 bytes): the timing
    run of build-order step 15, not a dataset; its record is `kinet_runs/kinet_re5e4_timing/`.
  - `/pscratch/sd/k/khegazy/kinet_worktrees/shear_fine` (28 001 234 bytes): the NeurDE worktree
    that ran the fine reference, the dev run and the ensemble rerun. Its commit `e67a1136e` is on
    NeurDE's `main`, so `git worktree add <path> e67a1136e` in a NeurDE checkout recreates it;
    `kinet_runs/shear_layer_fine/env.sh` and the runs' `RUN.txt` still name the old path, as the
    record of where the runs were made.
- **Text changed with it:** issue 034 (it named the old Well copy `dc804f_well-format` as the
  unpublished file; `well_re5e4` reads `D2Q9_shape-256-256_T-10000_H-3534c871_cg-2048_well-format.h5`,
  still unpublished), the sentence on what is published in `README.md` ("No CFS mount?"), and the
  run archive README. No configuration read any deleted file, and no number of any measurement
  changed.
