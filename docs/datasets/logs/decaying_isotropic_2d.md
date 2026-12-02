# Log: decaying two-dimensional isotropic turbulence

This log records why the dataset on [`decaying_isotropic_2d.md`](../decaying_isotropic_2d.md)
is in its current form. It follows step 7 of `docs/recipes/add-a-dataset.md`. Append new
entries at the end, and never rewrite an old one; supersede it with a new entry instead.

Where a decision is attributed to Kareem, the source is a dated decision in
`dataset_specs/BUILD_ORDER.md`. Where it is attributed to an agent, no person reviewed it
before it was carried out.

## 1. What the dataset is for

- **Unrelated realisations.** Every metric's damage anchor needs fields from the same physics
  that share no initial condition with the reference. These runs each start from their own
  seed, so any two of them are such a pair (`dataset_specs/01_physical_ensemble.md`, Option C).
- **A reference set of many initial conditions.** Specification 05 uses these runs as the
  references against which degraded solver runs are scored
  (`dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, Sect. 4.1, Option B).
- **The starting fields for later steps.** Step 20 of `BUILD_ORDER.md` (the coarse-grid,
  wrong-viscosity and plain-BGK candidates), step 22 (forced turbulence) and step 25 (the
  OpenFOAM candidate) start from the step-0 fields of these runs.
- The work is step 2 of `dataset_specs/BUILD_ORDER.md`, which depends on the converter built in
  step 1.

## 2. How it is treated

- **Source.** The archive is `/global/cfs/cdirs/m4790/Data/neurde/hit_scaling/Re-{12p5k,25k,50k}_Ma-1en1_2d/<key>/`.
  It holds decaying 2D isotropic turbulence from kinet: D2Q9 lattice, entropic BGK collision,
  Mach 0.1, the random-mode initial condition with `k0: 4`, doubly periodic, and one seed per
  run (recorded in each run's `config.yaml`). It was produced on 2026-11-06 to 11-08 from the
  kinet branch `changes_while_running_hit` (`dataset_specs/00_how_to_use_kinet.md`, Section 6c).
  - At Re 12.5k and 25k, a run is 10 000 steps on $256^2$ cells, saved every tenth step, in
    `tiers/full/rollout.h5`.
  - At Re 50k, a run is 20 000 steps on $512^2$ cells. It is archived coarse-grained by two in
    space and in time, in `tiers/256/rollout.h5`, with the root attribute `time_stride: 2`. Its
    step counter counts the coarse-grained steps, so it reads 1, 10, ..., 10000, and its clock
    `time_convection` equals the clock of the other two Reynolds numbers frame for frame.
- **Conversion.** `python -m fmeval.data.convert_kinet SRC DST` (`fmeval/data/convert_kinet.py`,
  step 1) rewrites kinet's grouped layout into the flat layout that the existing `kinet_raw`
  reader opens.
  - The initial condition, stored apart under `initial_conditions/`, becomes frame 0.
  - Only the time slots that were saved (the finite slots) are kept.
  - kinet always saves step 1, so the saved steps are 1, 10, 20, ..., 10000. Step 1 is dropped,
    so that the frames are evenly spaced at steps 0, 10, ..., 10000. The frame stride and
    `dataset.time.reduction` both assume even spacing. Any other uneven spacing is refused.
  - The clock is taken from `time/time_convection`, in units of domain crossings, which is the
    unit of the flat files' `time` dataset.
  - `discretization.temporal` is rewritten to count the frames written. Every root attribute is
    copied, including the identity key and `time_stride`. The step of each frame is written as
    `time_index`, and the source path as `converted_from`.
  - The output is written as `<file>.partial` and renamed only after `KinetRawTrajectory` has
    opened it. An existing file is never overwritten.
- **Reader and fields.** The reader is `kinet_raw` with no options. The fields kept are
  `density`, `velocity` and `vorticity`. Each file holds 1001 frames on $256^2$ cells, periodic
  on both axes, and is 2,099,513,720 bytes (2.10 GB). The part evaluated is set in section 3.
- **Location.** `/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-{12p5k,25k,50k}_Ma-1en1/<key>.h5`,
  reached as `${paths.data}/kinet/...`.
- **Configuration.**
  - The fragment `configs/dataset/_decaying_isotropic_2d.yaml` holds what every realisation
    shares: format, fields, family, Mach number, dimension, resolution and notes.
  - There is one option per Reynolds number: `kinet_hit_re12p5k`, `kinet_hit_re25k` and
    `kinet_hit_re50k`. Each states its name, its folder, its rank, its Reynolds number and its
    label. Its default trajectory is the first key drawn at that Reynolds number.
  - Any other realisation is chosen with `dataset.trajectory=<key>`.

## 3. What part is evaluated

This section follows step 3 of `docs/recipes/add-a-dataset.md`.

- **Who decided:** an agent, on 2026-11-26. Kareem's rule of the same day is that the agent
  adding a dataset makes this decision and records it, and that a person may override it.
- **Where it is set:** the `time` block of `configs/dataset/_decaying_isotropic_2d.yaml` and
  the comments in the three options.
- **Section numbers:** sections 4 to 6 of this log were numbered 3 to 5 before this section was
  added. A reference to "section 3" in an entry written before this one means section 4,
  "Decisions and why".

### What is kept

| Selector | Value | Effect |
|---|---|---|
| `dataset.time.start`, `stop` | 150, 600 | Frames 150 to 599, $t = 0.34$ to $1.35$ convective units, the same window at every Reynolds number |
| `dataset.time.reduction` | 25 | 18 frames per trajectory, 250 solver steps apart |
| Trajectories | The first five drawn at each Reynolds number | Swept with `-m dataset.trajectory=<k1>,...,<k5>`; the keys are listed in each option |
| `analysis_grid.resolution` | 128 | Passed on the command line, because it is a top-level key that a dataset config cannot set |

That is 270 evaluated frames over the three Reynolds numbers.

### Why this window

The flow passes through three stages. They were measured on the default trajectory of each
Reynolds number every 50 frames. The integral length is $\ell = L \langle k^{-1} \rangle_E$,
and the turnover time is $\ell / u_{\mathrm{rms}}$, as in spec 05, Sect. 4.1.

1. **Frames 0 to 149: the initial transient. Dropped.**
   - Frame 0 is kinet's random-phase field. It holds no enstrophy above $|k| = 32$ (a fraction
     of $10^{-28}$).
   - The small scales form within about one initial turnover time, which is 115, 127 and
     123 frames at Re 1.25e4, 2.5e4 and 5e4. By frame 150 the enstrophy fraction above
     $|k| = 32$ has reached 0.03 to 0.05. kinet's start-up transient also falls in these
     frames.
   - A random-phase field is close to what the Gaussian impostor imitates, so the canary is
     degenerate there (agent's reasoning, not measured).
2. **Frames 150 to 599: developed decaying turbulence. Kept.**
   - The energy peak moves from $|k| = 4$ towards the box scale.
   - The enstrophy fraction above $|k| = 32$ is at its largest: 0.02 to 0.04 at Re 1.25e4,
     0.05 to 0.07 at Re 2.5e4, and 0.05 to 0.09 at Re 5e4.
   - The turnover time is 170 to 300 frames.
3. **Frames 600 to 1000: a box-scale condensate. Dropped.**
   - The energy peak sits at $|k| = 1$. It stays there from frame 350 at Re 1.25e4 and from
     frame 650 at the other two.
   - The integral length approaches its limit: $\ell / L$ is 0.79 to 0.85 at Re 1.25e4 between
     frames 600 and 1000.
   - The turnover time grows to 270 to 400 frames. The state evolves slowly, so the stretch adds
     few independent states.
   - It also probes a condensate rather than turbulence (spec 05, Sect. 4.1). It remains
     readable with `dataset.time.start=600 dataset.time.stop=null`.

The window is the same at all three Reynolds numbers, so frame $i$ is the same physical time
on every option. This holds although the condensate forms earlier at Re 1.25e4.

### Why this stride

**Method.** I ran `mse` on every frame (reduction 1) of the default trajectory of each Reynolds
number at the 128 grid (the "pilot runs"). From those results I computed the integrated
autocorrelation time of mse's paired step between adjacent severity levels.

- The step is computed on the frame-scaled trace, exactly as M3 of
  `METRIC_EVALUATION_CRITIQUE.md` (finding 2) did, with a Bartlett lag window.
- I also computed the harness's Politis–White block length
  (`fmeval.stats.politis_white_block_length`).
- Each value below is the median over field and axis.

| Window | $\tau$, Bartlett window of 30 frames | $\tau$, Bartlett window of 100 frames | Politis–White block |
|---|---|---|---|
| 0 to 149 | 23.5 to 24.3 | 34.2 to 36.4 | 21 |
| 150 to 599 | 25.9 to 27.7 | 57.0 to 70.2 | 41 |
| 600 to 1000 | 24.2 to 26.8 | 57.1 to 67.6 | 38 to 39 |

**Reading.**

- $\tau$ grows with the lag window, from 30 to 100 frames. So the dependence is longer than
  30 frames, as M3 also found on `kinet_re5e4`.
- Inside the kept window I take $\tau \approx 41$ to $70$ frames. So one trajectory's
  450 frames hold about 450/70 to 450/41, that is 6 to 11, independent samples.

**Choice.** A stride of 25 frames is about half of $\tau$. It keeps those samples at 18 frames
per run.

- A stride of 50 would keep nearly as many independent samples, at half the cost.
- But it would leave 9 frames per run. Each run is analysed alone, and its block bootstrap and
  per-frame medians need more frames than that.

### Why five trajectories

Independent realisations are independent samples outright.

- **Five per Reynolds number** give about 32 to 55 independent samples per Reynolds number, and
  96 to 165 over the three. For comparison, the 161 frames of `kinet_re5e4`'s default window
  hold 7 to 12.
- **Ten per Reynolds number** would double the cost and shrink the standard error of a median
  only by about $\sqrt{2}$.
- The other five converted realisations per Reynolds number stay on disk. Later steps use them
  (step 20 starts its degraded runs from their step-0 fields), and they are spares.
- The harness has no pooling across trajectories (`fmeval.io.combine_runs` combines datasets or
  frame shards, not trajectories). So each trajectory is its own run folder, and pooling them is
  an open point.

### Why the 128 grid

**Fractions lost.** Measured at frames 150, 300, 450 and 600:

| Re | Enstrophy lost at 128 ($\lvert k \rvert > 64$) | Palinstrophy lost at 128 | Palinstrophy lost at 64 ($\lvert k \rvert > 32$) |
|---|---|---|---|
| 1.25e4 | at most 0.3% | 1 to 4% | 24 to 34% |
| 2.5e4 | at most 0.8% | 6 to 8% | 43 to 48% |
| 5e4 | at most 2% | 29 to 34% | 64 to 74% |

**Reasons.**

- The native grid costs three times as much (below).
- The 64 grid loses most of the gradient content.
- 128 is also the grid of the Reynolds-ladder family.

**Cost of the choice.** At Re 5e4, metrics built on gradients (`palinstrophy`, `h1_seminorm`,
`h1_relative`) see a field that is missing about a third of its palinstrophy. A run that
targets small scales at Re 5e4 should use the native grid. Note that the Re 5e4 tier is itself
a 2x coarse-graining of a $512^2$ run.

**Degenerate levels.** In the pilot runs at 128, these strengths changed nothing and the
pipeline excluded them:

- level 1 of `coarsen_bandlimited` on every field;
- level 1 of `box_blur` and `median_blur` on vorticity;
- level 1 of `lowpass_ideal` on vorticity at Re 2.5e4 and 5e4.

### Measured cost

Everything was measured on the login node, in one process per run, on Re 5e4 frames 150, 300
and 450. The per-metric times are the sum of the `wall_time_s` column of `results.csv` divided
by the number of frames.

| What | At 128 | At 256 (native) |
|---|---|---|
| `mse` alone, whole run per frame (mostly the degradations) | 0.62 s | 2.1 s |
| Panel of the 24 metrics that run here, without `persistence_wasserstein`: metric time per frame | 34.1 s | 105 s |
| The same panel, whole run of 3 frames, including about 28 s of calibration and writing | 132 s | 392 s |
| `persistence_distance` (density and vorticity) per frame, in the panel run | 11.4 s | — |
| `energy_distance` per frame | 9.4 s | — |
| `spectral_energy_flux` per frame | 5.1 s | — |
| `wasserstein` (density) per frame, in the panel run | 2.1 s | — |
| `wasserstein` alone, per frame (another run was competing for the CPU) | 1.7 s | 6.3 s |
| `persistence_distance` alone, per frame (same competing run) | 9.0 s | 37 s |
| `persistence_wasserstein` per frame, from issue 144's per-comparison times × 182 comparisons per frame (not run here) | 33 to 530 s | 1000 to 4350 s |

The panel's 24 metrics are every registered metric except the ensemble metrics, the
shock-set metrics that need an absolute pressure, and `persistence_wasserstein`. At the 64 grid,
`persistence_wasserstein` would cost 2.7 to 14 s per frame.

### Projected panel time and disk

**Time, in one process:**

- **The kept part at 128:** 270 frames × 34 s, plus 15 runs × about 30 s of overhead, is about
  2.7 h.
- **Adding `persistence_wasserstein`:** 2.5 to 40 h at 128, or 0.2 to 1.1 h at 64, which is
  issue 144's first option.
- **Comparisons:**
  - the same frames on the native grid: about 8 h;
  - all 1001 frames of all 30 converted trajectories at 128: about 280 h.
- **Spreading the load:** `dataset.time.shards` and the trajectory sweep split the work over
  processes. The login node allows 32 cores per user.

**Disk:**

- The kept part reads 270 frames of about 2.1 MB each, about 0.6 GB, from 15 files of 2.10 GB
  (31.5 GB).
- All 31 converted files, 65.1 GB, stay. Nothing was deleted.
- Converting more than the 30 is not worthwhile for evaluation, since only 5 of the 10 per
  Reynolds number are evaluated. It becomes worthwhile only if a later step needs more starting
  fields, or if pooled statistics across many trajectories are built.

### Why this balance

- The kept part costs about as much as the existing evidence run on `kinet_re5e4`, which is
  161 frames per run.
- It gives about ten times as many independent samples per Reynolds number.
- Doubling the trajectories, halving the stride, or using the native grid would each double or
  triple the time for little gain in precision.
- Halving the stride the other way, to 50, would save half the time but leave too few frames
  per run.

## 4. Decisions and why

### Use the existing reader and convert the data to fit it

- **Who:** Kareem, 2026-11-26 (`BUILD_ORDER.md`, Decisions, item 1, and "How data reaches the
  metrics").
- **Why:** no new reader is written for kinet output. The grouped files are rewritten into the
  flat layout that `kinet_raw` already reads for the shear-layer data.
- **Alternatives:** a new reader for the grouped layout, or the virtual-dataset route in the
  last decision of this section.
- **Reversal:** add a grouped-layout reader in `fmeval/data/` and point the configs at the
  archive. The converted files would then be redundant.

### Drop step 1 when it breaks even spacing

- **Who:** the step-1 agent, while building the converter.
- **Why:** frame selection by stride or reduction assumes evenly spaced frames. Step 1 is the
  only saved step off the ten-step cadence.
- **Alternative:** keep step 1 and refuse strides. That would break `dataset.time.reduction` on
  every file.
- **Reversal:** remove the `np.delete(frame_step, 1)` branch in `convert_kinet.py` and
  reconvert.

### Do not convert the gauge pressure

- **Who:** the converter's rule comes from the plan (`BUILD_ORDER.md`, step 1: "The weakly
  compressible gauge pressure is not carried over (it is not absolute, issue 101)") and from the
  project's rule that pressure is never computed or faked. The step-1 agent implemented it.
- **Why:** this solver stores $(\rho - 1) c_s^2$ (`00_how_to_use_kinet.md`, "Verified by
  running"). That carries no information beyond the density, and it is not an absolute
  pressure, so a pressure metric would read a wrong quantity from it.
- **How it is enforced:** the converter carries `pressure` only when the root attribute
  `pressure_convention` is `"absolute"`.
- **Alternative:** convert it and leave it out of `fields`. That would store about 0.5 GB per
  file for nothing.
- **Reversal:** reconvert with that condition removed and add `pressure` to `fields`. This is
  not advisable.

### Convert 10 runs per Reynolds number first

- **Who:** proposed by the agent that wrote specification 05, which calls it "my choice"
  (Sect. 4.1). It was carried into `BUILD_ORDER.md` step 2 as "30 trajectories first (about
  63 GB)", and the coordinator assigned that step.
- **Why:** it keeps the first pass cheap. All 100 runs can be scored, because no candidate is
  fitted to data, so nothing is held out.
- **Alternative:** convert all 300 runs, about 630 GB.
- **Reversal:** convert more runs with the same command. The draw rule below extends naturally:
  take further entries of the same permutation.

### The draw and its seed

- **Who:** an agent (this step). The coordinator said to use seed 0 unless the repository had a
  convention. No convention exists for drawing subsets: the repository's `seed: 20260807` in
  `configs/config.yaml` seeds evaluation runs, not data selection.
- **Rule:** for each Reynolds number, sort the complete keys alphabetically and take the first
  ten entries of `numpy.random.default_rng(0).permutation(100)` (NumPy 2.5.1).
  - The same ten positions are therefore drawn at each Reynolds number. The runs at different
    Reynolds numbers are unrelated, so this correlates nothing.
  - The drawn keys, in order, are listed on the dataset page.
- **Alternative:** a different seed for each Reynolds number. It was not needed, for the reason
  above.
- **Reversal:** draw again and convert the new keys. The existing files do no harm where they
  are.

### Leave out the long runs and the non-run folders

- **Who:** the plan and specification 05 (Sect. 4.1) keep the long runs aside, for the
  invariant measure (issue 080). The agent applied the rule.
- **How the runs were identified:** a run counted as complete when `kinet_rollout_status ==
  "complete"`, `discretization.temporal.grid == 10000` and 1001 steps were saved. Exactly 100
  runs at each Reynolds number qualified.
- **What was left out:**
  - the long 100 000-step runs, `6f5a2b` (Re 12.5k), `bd2304` (Re 25k) and `bea170` (Re 50k),
    each with 10 001 saved steps;
  - the folders `visualization` (every Reynolds number) and `256_simulation` (Re 50k). Neither
    is a run folder: `256_simulation` holds its own run folders, 377 GB, which were not
    examined.
- **Reversal:** a long run converts with the same command into the same folder. Its 10 001
  frames span ten times the time, so it needs its own config, or a documented trajectory
  override, before frame indices mean the same as in the short runs.

### Folder names

- **Who:** an agent. The step-1 agent named `sys_Re-25k_Ma-1en1`, after the example in
  `BUILD_ORDER.md`. This step followed it with `sys_Re-12p5k_Ma-1en1` and
  `sys_Re-50k_Ma-1en1`, which use the archive's spelling.
- **Alternative:** the shear-layer spelling `sys_Re-5e4_Ma-1en1`. It was not chosen because the
  converted 25k folder and the data test already used `25k`.
- **Reversal:** move the folders and edit the three `path` lines and `HIT_RAW` in
  `tests/test_loader_contract.py`.

### Configuration pattern: one fragment and one option per Reynolds number

- **Who:** an agent. The coordinator asked for the least configuration that the existing code
  supports with no code change.
- **Why it is the least configuration:**
  - The path already ends in `${.trajectory}`, so any realisation is one command-line override.
    Thirty near-identical files are not needed.
  - The family mechanism (`configs/dataset_family/`) sweeps over whole dataset configs, not
    over trajectories. Using it would need one file per realisation.
  - Each Reynolds number needs its own option, because its folder name, rank and label differ.
    The folder name cannot be derived from `complexity.params.reynolds` without a new resolver.
- **Detail:** the default trajectory of each option is the first key drawn at that Reynolds
  number. A key made only of digits, such as `137164`, reads correctly from the command line,
  because the schema types `trajectory` as a string. A key that the override parser would read
  as a float in exponent form, such as `12e345`, would need quoting. None of the drawn keys
  has that form.
- **Alternatives:** one file per realisation, or one family file sweeping them.
- **Reversal:** add per-realisation files that inherit the fragment.

### Delete the step-1 config `kinet_hit_re25k_004ae2`

- **Who:** an agent, as the coordinator directed ("keep or fold ... so there is one source of
  truth").
- **Why:** `kinet_hit_re25k` with `dataset.trajectory=004ae2` reads the same file. Keeping both
  would define the 25k path twice. No test named the config; the data test names the file
  path.
- **Reversal:** restore the file from the step-1 working tree. It was never committed.

### Keep `004ae2` although it was not drawn

- **Who:** the coordinator's instruction, carried out by an agent.
- **Why:** it is the converter's verified test file. The data-marked test
  `test_a_converted_isotropic_rollout_matches_its_grouped_source` compares every one of its
  frames with the source. It is not part of the subset of ten.

### Write smoke-run results to scratch

- **Who:** the coordinator, because the home quota was at 92.5%.
- **What:** the smoke runs wrote to `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets`
  through `paths.results=...`, and Hydra's bookkeeping went to `results/.hydra` under that
  directory. Nothing was written into the repository's `results/`.
- **Caveat:** scratch is purged, so those folders are not durable records.

### Leave 270 runs unconverted, and the virtual-dataset alternative

- **Who:** the plan, through "30 trajectories first".
- **What remains:** 90 complete runs per Reynolds number, about 567 GB if converted the same
  way.
- **Alternative, not tried (agent's reasoning):** an HDF5 virtual dataset (h5py's
  `VirtualLayout`) could present each grouped file in the flat layout without copying it.
  - It would need one small flat file per run, holding `time`, `time_index`, the copied
    attributes, and virtual `density`, `velocity` and `vorticity` datasets.
  - Each of those datasets would map frame 0 to `initial_conditions/observables/<field>` and
    frames 1 to 1000 to every tenth slot of `observables/<field>`, a strided hyperslab, which
    virtual datasets support.
- **What it would save:** the 2.1 GB copy per run.
- **What it would cost:**
  - New code: a second writer in `convert_kinet.py`.
  - A dependency on the archive staying where it is, unchanged.
  - Uncertain reading through `paths.data_url` over HTTP, where the remote reader may not
    resolve the virtual sources.
  - Per-frame reads that cross two groups. Their read speed on CFS was not measured.
- **Reversal:** none needed. Either route produces files that the same reader opens.

## 5. Log entries

### 2026-11-26: step 1, the converter and `004ae2` (step-1 agent)

This entry is reconstructed from step 1's files and its line in `BUILD_ORDER.md`; that agent's
own report was not available to this log's author.

- **Built:** `fmeval/data/convert_kinet.py`, with contract and refusal tests in
  `tests/test_loader_contract.py` and a fixture in `tests/fixtures_h5.py`.
- **Converted:** Re 25k `004ae2` from `tiers/full/rollout.h5` into `sys_Re-25k_Ma-1en1/004ae2.h5`
  (2.10 GB).
- **Verified:** a data-marked test requires every frame and the clock to equal the grouped
  source exactly. The config `kinet_hit_re25k_004ae2` passed a smoke run.
- **Documented:** wrote the dataset page and its row in `docs/datasets/README.md`.
- **Not done:** the `forecast` half of the converter, for candidate pairs, was not built.

### 2026-11-26: step 2, the first 30 realisations (agent)

- **Scan:** read the archive's 307 folders and identified 100 complete 10 000-step runs per
  Reynolds number (section 3).
- **Draw:** drew 10 per Reynolds number with seed 0. `004ae2` was not drawn.
- **Conversion:** converted the 30 drawn runs one at a time on the login node with
  `python -m fmeval.data.convert_kinet`. That wrote 30 files of 2,099,513,720 bytes (63.0 GB) in
  156 s of conversion. Nothing was skipped, refused or overwritten, and no `.partial` file
  remains. CFS had about 9.3 TB free beforehand.
- **Verification:**
  - Every output was opened by `KinetRawTrajectory` before it was renamed (the converter's own
    check).
  - Separately, all 31 files were compared with their sources at frames 0, 1, 500 and 1000 and
    on the whole clock: there were 0 mismatches.
  - Every Re 50k file ends at time 2.2553 and carries `time_stride: 2`.
  - The data test for `004ae2` passes.
- **Configs:** added `_decaying_isotropic_2d.yaml`, `kinet_hit_re12p5k.yaml`,
  `kinet_hit_re25k.yaml` and `kinet_hit_re50k.yaml`, and deleted
  `kinet_hit_re25k_004ae2.yaml`.
- **Smoke runs:** `metrics=[mse]`, `dataset.time.reduction=100`,
  `analysis_grid.resolution=64`, on `3c2c65` (Re 12.5k), `49a8ad` (Re 25k) and `137164`
  (Re 50k). All three exited 0 with 11 of 1001 frames, and each run's recorded data source names
  the requested file. On vorticity, the mildest median-blur strength collapses to no change at
  Re 12.5k and 25k, and the two mildest do at Re 50k. The pipeline excludes those strengths and
  logs a warning.
- **Tests:** the default `pytest` gave 2725 passed, 397 skipped, 4 xfailed and 0 failed. Other
  agents' uncommitted edits were in the tree during that run.
- **Documentation:** updated the dataset page, the index row and the step 2 status.
- **Not verified:** every frame of the 30 new files (only four frames per file and the clock
  were compared), and whether the calibration table is sensible on these fields.

### 2026-11-26: step 1, its own account (step-1 agent)

The step-1 agent wrote this entry after the entries above. It supersedes the reconstructed step-1
entry and corrects section 3 where they differ. Nothing above was rewritten.

**Corrections.**

- **Folder name.** The destination `sys_Re-25k_Ma-1en1/004ae2.h5` was given to the step-1 agent
  in its brief by the coordinator, who took it from the example in `BUILD_ORDER.md`. The agent
  did not choose it. `004ae2` was converted because the brief named the first identity key in
  alphabetical order.
- **Step 1 is dropped only when that makes the spacing even.** The rule was not the step-1
  agent's own idea: `00_how_to_use_kinet.md`, Section 5, item 2, already prescribed it. The
  agent added the condition. A run saved at every step keeps step 1, because its spacing is
  already even.
- **The gauge pressure is dropped, not refused.** A file whose `pressure_convention` is
  `"fluctuation_referenced"` converts without `pressure`. What the converter refuses is a
  `pressure` whose convention is neither `"absolute"` nor `"fluctuation_referenced"`.
- **Where step 1's smoke runs went.** They were written to the repository's `results/` on home,
  as `results/mse_1795748272` (this dataset) and `results/mse_1795748287` (`kinet_re5e4_512`),
  about 2 MB each. The move to scratch described in section 3 came later.
- **How the code was shaped.** Mid-task, Kareem told the agent, through the coordinator, to use
  existing code wherever possible, to write as little new code as it could, to keep the
  converter to one function, and to extend the existing fixtures and contract tests rather than
  add parallel ones. The following choices follow from that:
  - The fixture `write_kinet_grouped` builds the grouped file from the frames of
    `write_kinet_raw`, so a correct conversion must give back the flat fixture exactly.
  - The converted file is one more entry, `kinet_grouped`, in the contract's `LAYOUTS`, so the
    whole reader contract runs on it.
  - Two contract tests now take the format name from `cls.FORMAT` instead of the layout key.

**Reasons that only step 1 knew.**

- **Why a tool and not a reader option.** Kareem ruled out a new reader (section 3, first
  decision). His mid-task instruction also asked whether a small configuration change could make
  `kinet_raw` read the grouped file, and the agent checked that it cannot:
  - `kinet_raw` reads a root dataset named `time`, but a grouped file has a group `time/`.
  - It reads fields at the root (`density`), but a grouped file keeps them under
    `observables/`.
  - It requires `temporal.grid + 1` frames, but a grouped file has `temporal.grid` slots, NaN in
    the unsaved ones, and the initial condition stored apart.

  None of the reader's constructor options changes any of this, so the agent decided on a
  standalone tool.
- **Why kinet's own grouped reader was not imported.** kinet is not installed in this
  repository's `.venv` (`import kinet` raises `ModuleNotFoundError`), and installing anything was
  forbidden. Its reader, `kinet/io/rollout/read/grouped.py`, also imports kinet's config,
  geometry and BP backend modules, so reaching it with a path hack would pull in much of kinet.
  `AGENTS.md` §9 also records that `import kinet` can pull in `mpi4py`, which fails on a login
  node. The agent did not test that for this submodule.
- **Why step 1 is dropped.** kinet always saves step 1 (`00_how_to_use_kinet.md`, "Verified by
  running", check 4). Kept, it gives frames at steps 0, 1, 10, 20, ..., which are unevenly
  spaced. `frame_stride` and `dataset.time.reduction` select every Nth frame, so with that frame
  included "every Nth frame" would not be every 10N steps, and the step-1 frame belongs to no
  cadence. Any other uneven spacing, such as a resume that changed the cadence, is refused,
  because no frame selection would then be uniform.
- **Why the file is validated through `KinetRawTrajectory` before the rename.** Opening the file
  with the reader reuses that reader's own checks: `temporal.grid + 1` equals the length of
  `time`, every field's frame count matches, and the channel counts are right. The converter
  therefore does not re-implement them. The rename is a separate safeguard. Every field dataset
  is allocated at full size before it is filled, and HDF5 returns zeros for chunks never
  written, so an interrupted write would otherwise leave a file that opens normally with
  zero-filled frames. Until the rename, the file is named `<name>.partial`, which no config
  points to, and a rerun refuses to overwrite it.
- **Why the gauge pressure is not converted.** kinet's
  `kinet/io/rollout/attrs.py` (`PRESSURE_CONVENTION_ATTR`) defines `"fluctuation_referenced"` as
  pressure with the lattice background $c_s^2 \rho_0$ subtracted. It notes that this background
  moves with grid resolution and is not archived. On this solver the stored field equals
  $(\rho - 1) c_s^2$, so it carries nothing that the density does not. The project's rule is that a
  dataset that does not store a quantity does not provide it, and pressure is never derived
  from density (`docs/recipes/add-a-dataset.md`, step 1). The agent added the refusal
  of an unknown convention so that a future convention is never guessed.
- **The virtual-dataset alternative.** The step-1 agent raised it in its report to the
  coordinator. It was not built, because the brief asked for a rewritten file chunked one frame
  per chunk, and because a virtual dataset cannot be read over HTTP from `paths.data_url`. That
  last point is the agent's reasoning and was not tested. No decision on it is recorded; it is
  for Kareem.

**What was done and measured.**

- **Conversion:** `004ae2` was converted on the login node in 3.7 s of wall-clock time, at a peak
  memory of 104 MB. The source had probably been cached by earlier reads. The output is
  2,099,513,720 bytes: 1001 frames, with `time` and `time_index` stored as contiguous 1-D
  datasets, `discretization.temporal` equal to `{grid: 1000, resolution: 10.0, length: 10000.0}`,
  and the clock running from 0 to 2.2552744890219754.
- **Verification:** the data-marked test compares every one of the 1001 frames of `density`,
  `velocity` and `vorticity`, and the clock, with the grouped source using `np.array_equal`. It
  passed, so the maximum difference is exactly 0.
- **Smoke run:** `kinet_hit_re25k_004ae2` at `dataset.time.reduction=100` and
  `analysis_grid.resolution=64` ran 11 frames in 9 s.
- **Tests:**
  - `pytest tests/test_loader_contract.py`: 72 passed.
  - Full default `pytest`: 2701 passed, 397 skipped, 4 xfailed, 0 failed.
  - `ruff check .`: clean.
- **Not verified:**
  - Reading a blosc2-compressed source. That needs `hdf5plugin`, which is not installed, and h5py
    would raise when reading such a file.
  - A source with more than one simulation on its leading axis. The converter copies the whole
    axis, but no test covers it.

### 2026-11-26: deciding what part is evaluated (agent)

This entry follows Kareem's new rule of 2026-11-26 that each dataset decides which part of it is
evaluated (recipe step 3). It supersedes the open point in section 6 that said no window had
been chosen.

**Measurements.** All ran on the login node, with results in
`/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets`.

- **Flow stages:** the energy spectrum, integral length, turnover time and the small-scale
  fractions of enstrophy and palinstrophy, measured every 50 frames on `c5ccb2`, `c95586` and
  `cf7333` with a scratch script (not in the repository).
- **Pilot runs:** `mse` on all 1001 frames of each of those trajectories at the 128 grid, run
  as three processes at once. The run folders are `mse_1795753771` (Re 2.5e4), `mse_1795753772`
  (Re 5e4) and `mse_1795753773` (Re 1.25e4). Each took 9.5 to 10.5 minutes, almost all of it
  in the degradations.
- **Autocorrelation:** computed from those results with a scratch script that follows M3 of
  `METRIC_EVALUATION_CRITIQUE.md`, together with `fmeval.stats.politis_white_block_length`.
- **Single-metric costs:** `wasserstein` and `persistence_distance` alone on Re 5e4, at 128 and
  at 256. These ran while the pilot runs were going, so they are slower than an idle node would
  give.
- **Panel costs:** the 24-metric panel on 3 frames of Re 5e4, at 128 (`comparison_1795754464`)
  and at 256 (`comparison_1795754603`), with nothing else running.

**Configuration changed.** The `time` block in `configs/dataset/_decaying_isotropic_2d.yaml`
is now `start: 150`, `stop: 600`, `reduction: 25`, with the reasoning in comments. Each of the
three options names its five evaluated keys and the sweep command. The resolved selection was
checked: the frames are 150, 175, ..., 575 on all three options.

**Log restructured.**

- Section 3 was inserted and the later sections renumbered (see section 3).
- The step-1 agent's own entry, which sat after the open points, was moved unchanged into
  section 5. Its text was checked to be byte-identical.
- In section 2, the sentence on the time selection now points to section 3.

**Not done.**

- No full panel was run on the kept part; the panel time is a projection.
- `persistence_wasserstein` was not run.
- The window was not checked on trajectories other than the three defaults. It assumes the
  stages fall at similar frames in every realisation, which the spec 05 table supports for the
  first run of each Reynolds number.

### 2026-11-27: registered as evidence (registration agent)

- **Registered:** `kinet_hit_re12p5k`, `kinet_hit_re25k` and `kinet_hit_re50k`, each `{periodic:
  true, ensemble: false}`, in `evidence_datasets` and `evidence_dataset_properties` of
  `configs/cards/default.yaml`. Kareem decided the rule on 2026-11-26
  (`dataset_specs/BUILD_ORDER.md`, "The task" and decision 9: every dataset built in that plan
  is an evaluation dataset, admitted to `evidence_datasets` with a label naming the kind of
  claim it supports); the agent chose the label.
- **Label** (completes "n frames of ..." in a card's run summary): `kinet_hit_re12p5k`:
  "decaying two-dimensional isotropic turbulence at Re = 1.25e4, one realisation per run";
  `kinet_hit_re25k`: "decaying two-dimensional isotropic turbulence at Re = 2.5e4, one
  realisation per run"; `kinet_hit_re50k`: "decaying two-dimensional isotropic turbulence at Re
  = 5e4, simulated on 512^2 cells and stored coarse-grained to 256^2, one realisation per run".
- **Window:** the configs' own `time:` selection, frames 150 to 599 every 25th (section 3).
  `evidence_window` is kinet_re5e4's single window and has no key per dataset, so the analysis
  grid of 128 and the five realisations per Reynolds number, which no config can state
  (`BUILD_ORDER.md`, framework limits 2 and 4), are listed in the comment beside
  `evidence_window` and stay command-line settings. The data-marked check that each reader is
  periodic and holds no members passed for all three.
- **Not done:** no metric was run on it for a card; every metric card's *Across the experiments*
  table shows it as *not yet run* or *not applicable* with the reason (`python -m fmeval.cards
  catalog`). Producing that evidence is its own step in `BUILD_ORDER.md` and needs compute.

### 2026-11-27: stride 50, the grid in the config, the trajectories pooled (step-32 agent)

- **What changed.** In `configs/dataset/_decaying_isotropic_2d.yaml`, `time.reduction` went from
  25 to 50: frames 150 to 550 every 50th, 9 frames per trajectory instead of 18. The 128
  analysis grid is now the fragment's own `analysis_resolution: 128`, a dataset key added by
  step 32, and no longer a command-line setting. The five trajectories per Reynolds number are
  still swept with `-m dataset.trajectory=...`, and their folders are now gathered by
  `fmeval.io.combine_runs(<folders>, stamp, across="trajectory")`, which the analysis reads as
  one sample of 45 frames per Reynolds number (`fmeval.analysis.pool_trajectories`): rank
  correlations within each frame, their median over all 45, and resampling blocks that never
  join two trajectories.
- **Why.** Kareem asked why the evidence needs so long. With pooling, the five independent
  realisations supply the samples, and a stride of 50 still keeps about one frame per
  autocorrelation time (57 to 70 frames, section 3), so halving the frames loses few
  independent samples. Nine frames alone would be too few for one trajectory's statistics,
  which is why section 3 kept 25 before pooling existed.
- **Who decided.** The coordinating session made the cut, recorded as decision 17 of
  `dataset_specs/BUILD_ORDER.md`; this agent applied it and built the pooling (step 32).
- **Cost.** About 34 s of metric time per frame at 128 without `persistence_wasserstein`
  (section 3), so the 135 frames of the three Reynolds numbers take about 1.3 h in one process
  (my arithmetic), against 2.7 h before.
- **Verified.** The configurations build with 9 selected frames (150, 200, ..., 550) and an
  analysis grid of 128 (`build_job`, reader opened on `kinet_hit_re25k`). The pooling is tested
  on synthetic rows and through `combine_runs` (`tests/test_analysis.py`,
  `tests/test_pipeline.py`). No metric was run on these data.
- **Supersedes** the stride of section 3, the command-line grid of the registration entry above,
  and the two open points on pooling and on the grid, rewritten below.

### 2026-11-27: where the runs' configurations are kept (dataset agent)

- The configuration and provenance of every converted realisation, the launch scripts and
  case files of the branch that made them, and the command that rebuilds each on the current
  kinet are in `docs/datasets/logs/kinet_runs/` (`kinet_hit_re12p5k/`, `kinet_hit_re25k/`,
  `kinet_hit_re50k/`, `kinet_hit_launch/`, and the README section "Decaying isotropic
  turbulence"), step 31 of `dataset_specs/BUILD_ORDER.md`. On the current kinet a rerun is a
  statistically equivalent realisation only, not a reproduction: the archived runs started from
  equilibrium populations, which the current case refuses (`dataset_specs/00_how_to_use_kinet.md`,
  Section 6c, corrected the same day).

### 2026-11-27: the degraded solver runs as candidates (step-20 dataset agent)

- **What was done.** The 105 kinet reruns of step 20 (`dataset_specs/BUILD_ORDER.md`) were made
  readable as predictions scored against the realisation each started from, through the
  existing `kinet_raw` option `candidate`. New: a converter option `every` (keep every Nth frame;
  `fmeval/data/convert_kinet.py`), a rule that scales a candidate's `cell` to its grid
  (`fmeval/data/kinet_raw.py`), the fragment `configs/dataset/_isotropic_candidates.yaml` and the
  options `kinet_hit_re12p5k_candidates`, `kinet_hit_re25k_candidates`,
  `kinet_hit_re50k_candidates`, registered as evidence. 90 reruns and 15 reference subsets were
  converted to CFS (3.51 GB), and the runs' provenance archived in
  `docs/datasets/logs/kinet_runs/isotropic_candidates/`. Section 7 holds the design, the evaluated
  part with its measured costs, the decisions and the open points.
- **Verified.** Every converted file equals its rollout at every kept frame and field, and every
  `reference.h5` equals the realisation's full file read with `frame_stride=50` (all 105 files).
  The candidates' clocks equal the realisations' bitwise on all three grids before conversion
  (checked on one realisation per Reynolds number). Through `evaluate.py` and in the data-marked
  test `test_the_isotropic_candidates_reproduce_the_jobs_distances`, the job's relative L2
  distances are reproduced: `nrmse` on vorticity and the velocity distance from `mse`, for
  `grid64`, `grid128`, `re0.5` and `bgk` at Re 2.5e4 and the 256^2 rerun at Re 5e4, on each
  candidate's own grid, agree with `candidates_checks.json` to 3.3e-5 relative at worst (the job
  printed five significant figures). The five realisations of one kind gather with
  `combine_runs(..., across="trajectory")`, and `make_report.py` renders the gathered folder.
- **Not verified.** Any metric beyond `mse`, `nrmse`, `rmse`, the 24-metric panel and
  `persistence_wasserstein`, which were run on one kind of one realisation for the cost; any
  kind at Re 1.25e4 through `evaluate.py` (the configuration composes and the files read; the
  job's checks cover the numbers).

## 6. Open points

- The other 270 complete runs are not converted. Section 4 gives the two routes for doing so.
- The evaluated part was chosen by an agent (section 3) and is open to a person's override.
  No metric has been run on it for a card yet.
- No `configs/dataset_family/decaying_isotropic_2d.yaml` exists. A sweep across the three
  Reynolds numbers would need one small file.
- No dynamics figures are drawn on the dataset page.
- The data-marked test covers only `004ae2`.
- The draw relies on NumPy's `default_rng` permutation staying the same across versions. The
  keys are written down, so the subset does not depend on this.
- The Re 50k folder `256_simulation` (377 GB) was not examined. It may be a native $256^2$ run
  set at Re 50k, which would be a resolution comparison for the coarse-grained tier. This is
  unverified.
- At Re 50k, the vorticity median blur has only one usable strength on a 64-cell grid. A run
  that needs a rank correlation on that axis should use a finer analysis grid.
- Five realisations per Reynolds number are each run on their own and pooled afterwards
  (`combine_runs(..., across="trajectory")`); no Hydra callback gathers them at the end of the
  sweep, as `FamilyComparison` does for a family, so the gathering is a one-line Python call.
- `persistence_wasserstein` is not affordable at 128 on the kept part (2.5 to 40 h at stride
  25); issue 144 applies here as on the shear layer. `dataset.slow_metrics` can now give it a
  coarser grid or fewer frames than the rest; no one has chosen them for this dataset.
- The window was chosen from the three default trajectories only.
- The degraded solver runs have open points of their own, in section 7.

## 7. The degraded solver runs (`kinet_hit_re12p5k_candidates`, `kinet_hit_re25k_candidates`, `kinet_hit_re50k_candidates`)

Added on 2026-11-27 by the step-20 dataset agent. Sections 1 to 6 concern the realisations
alone; this section concerns the kinet reruns scored against them, and follows the same
structure.

### What they are for

- **Candidates of known provenance from many initial conditions.** Specification 05
  (`dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, Options B and C) asks for
  reference trajectories from many starts and, for each, candidate trajectories made by a solver
  degraded in a controlled way, so that a metric's error can be read against the prediction step
  and over the starts. That is how the thirteen per-step metric cards say their fields report
  them (spec 05, Sect. 1). It is step 20 of `dataset_specs/BUILD_ORDER.md`, and the project's own
  protocol (`CLAUDE.md`, "Evaluation protocol", steps 1 and 2): a trusted solver degraded on
  purpose. Nothing here is a machine-learning model.
- **A known answer, which is an ordering.** No exact error curve exists. What is known in advance
  (spec 05, Sects. 4.1 and 4.2, reasoning there) and measured by the job is that the control
  reproduces the realisation, that 64^2 is further off than 128^2, and that the error grows with
  the viscosity error. No analysis in the repository reads that ordering across runs yet
  (issue 147).
- **Two orthogonal degradation axes**, as the protocol asks: the grid (128^2, 64^2) and a wrong
  viscosity (Re times 0.9, 0.75, 0.5), with a third kind, a different collision model (BGK).

### How they are treated

- **Runs.** 105 kinet runs on scratch, 5 realisations times 7 kinds times 3 Reynolds numbers,
  each started from its realisation's stored step-0 fields (block-averaged for a coarser grid)
  with kinet's `initial_state` route and equilibrium populations, as the realisations started.
  Commands, kinet commit, device, jobs, configurations and the job's checks are in
  `docs/datasets/logs/kinet_runs/isotropic_candidates/` (the README there, "Degraded reruns of
  the isotropic realisations").
- **Conversion.** `python -m fmeval.data.convert_kinet <rollout> <file> --every N`, with `N`
  50 for the 256^2 and 128^2 runs and 25 for the 64^2 runs, so every file holds the realisation's
  frames 0, 50, ..., 1000 (21 frames; the realisation's step 500 k at frame k). The realisation
  itself is converted the same way from its archived rollout into `reference.h5` beside its
  reruns, and checked equal to its full file at those frames.
- **Location.** `/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-<Re>_Ma-1en1_candidates/<key>/{reference,control,grid128,grid64,re0.9,re0.75,re0.5,bgk}.h5`,
  beside the realisations' folders and named like them; at Re 5e4 only `reference`, `control`,
  `grid128`, `grid64` and `bgk`.
- **Reader.** `kinet_raw` with `cell: 1` and `candidate: <kind>.h5`. With `cell`, the reader reads
  a run in cells and solver steps, and a candidate's cell is scaled by the ratio of the two runs'
  cells along x (4 for a 64^2 rerun), so both span one domain and share one clock: frame k is time
  500 k on every grid, bitwise. Velocity and density keep their lattice values, which kinet's
  acoustic scaling makes comparable across grids (the lattice velocity of a run is the same on
  every grid). Vorticity is recomputed from velocity on the analysis grid, as for the
  realisations. Periodic on both axes (the reader's default, true of the runs). Fields density,
  velocity and vorticity; no pressure (the gauge, not converted).
- **Configuration.** The fragment `_isotropic_candidates.yaml` inherits `_decaying_isotropic_2d`
  and sets the reader options, the frames and the notes; each option inherits its realisations'
  option (`kinet_hit_re<Re>`, for the default realisation, the Reynolds number and the rank) and
  the fragment, and states its name, path and label. The kind is chosen with
  `dataset.reader.candidate=<kind>.h5` (default `grid128.h5`) and the realisation with
  `dataset.trajectory=<key>`. With a candidate, `evaluate.py` replaces the ladder by three levels
  per frame: the clean reference, the anchor `mean_field` and the rerun.

### What part is evaluated

| Selector | Value | Effect |
|---|---|---|
| `dataset.time` | start 3, stop 12, reduction 1 | The realisation's frames 150 to 550 every 50th: 9 frames |
| Realisations | The five evaluated ones of `kinet_hit_re<Re>` | Swept with `-m dataset.trajectory=...` |
| Kinds | 7 at Re 1.25e4 and 2.5e4, 4 at Re 5e4 | Swept with `-m dataset.reader.candidate=...` |
| `analysis_resolution` | 128; 64 for `grid64` | `grid64` needs `dataset.analysis_resolution=64`; at 128 the run stops with "analysis grid 128 is finer than the data (64)" |

That is 90 runs of 9 frames, 810 frames, each scored on three levels.

- **Why this window and stride.** They are the realisations' own (section 3 and the step-32
  entry), so a rerun's frames are the frames the realisations' ladder runs score, and nothing in
  the reruns argued for others: inside the window no rerun has decorrelated from its
  realisation (distance over its decorrelated value, `d / d_sat` in `candidates_checks.txt`, at
  most 0.6 in velocity and 0.85 in vorticity, both `grid64` at frame 550), so every frame
  distinguishes the kinds, while at frame 800 `grid64` has decorrelated in vorticity (1.02 at
  Re 2.5e4, 0.99 at Re 5e4) and stays there. Before frame 150 the realisation is a random-phase field
  (section 3) and the reruns' distances are small: `re0.9` is 0.005 or less in velocity at every
  Reynolds number before frame 150, apart from the grid error at Re 5e4.
- **Why frames are cheap here, and the stride was still kept.** A candidate replaces the ladder,
  so a frame costs three evaluations per metric and field instead of one per level of the default
  ladder, 89 of which a candidate run drops (`evaluate.py`'s log). Measured
  (below), the 24-metric panel costs 0.68 s of metric time per frame here, against 34 s on the
  ladder (section 3), so a finer stride would be affordable in time. It was not taken: a rerun's
  error is one deterministic history per realisation, which grows smoothly between frames 150
  and 550 (the job's table), so finer frames add points on that curve, not independent samples,
  and they would double the disk (a finer `--every`).
- **Independent samples.** The five realisations are independent samples outright; the nine
  frames of one realisation are not.

**Measured cost** on a login node, realisation `c95586` of Re 2.5e4, 9 frames, 128 grid unless
stated (run folders under `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/step20_candidates/`):

| What | Measured |
|---|---|
| `mse` and `nrmse`, whole `evaluate.py` run of 9 frames (inside one multirun) | 0.4 to 1.3 s per run; io 0.1 to 0.2 s |
| `mse` metric time per frame (3 fields, 3 levels) | 0.0003 s |
| Panel of the 24 metrics that run here, without `persistence_wasserstein`, `grid128` | 6.2 s of metric time (0.68 s per frame), 9.0 s run, 15.2 s wall with Python start-up |
| The most expensive of them per frame | `persistence_distance` 0.22 s, `energy_distance` 0.15 s, `spectral_energy_flux` 0.11 s |
| `persistence_wasserstein` alone, `grid128` | 4.7 s of metric time (0.52 s per frame), 7.7 s wall; it did not stall |

The panel is every registered metric except the eight ensemble metrics, the six shock-set metrics
(no absolute pressure) and `persistence_wasserstein`, as in section 3. **Projected** (my
arithmetic): 90 runs of about 15 s each for the panel with `persistence_wasserstein`, about 25
minutes in one process.

**Disk.** 105 files, 3,512,431,320 bytes (3.51 GB): 90 reruns (2.85 GB; 44.07 MB per 256^2 file,
11.04 MB per 128^2, 2.78 MB per 64^2) and 15 reference subsets (0.66 GB). The evaluated 9 of the
21 frames are about 1.5 GB of it (my arithmetic). Converting the reruns whole would have taken
about 135 GB (my arithmetic: 60 files of 2.10 GB at 256^2, 15 of 0.53 GB at 128^2 and 15 of
0.066 GB at 64^2). The raw rollouts are 275.7 GB on scratch, which is purged after about eight
weeks; every rerun is reproducible from the archived driver and configuration.

**Why this balance.** The frames are the realisations' and cost little; the disk is 2.6% of whole
conversion; the stored frames outside the window (frame 0, the shared start, and 600 to 1000,
the condensate) cost about 2 GB and keep those stretches readable with `dataset.time.start` and
`stop` without a second conversion.

### Decisions and why

1. **One configuration per Reynolds number, the kind a reader option.** Who: this agent, under
   Kareem's rule to fit the plan to the code (`BUILD_ORDER.md`, "How code is written for this
   plan"). Alternatives: one configuration per kind and Reynolds number (21 files that differ in
   one line); one configuration for all three (the folder names `12p5k`, `25k`, `50k` cannot be
   derived from a value a configuration holds, so the path cannot follow a Reynolds number).
   Reverse: write per-kind options that inherit a per-Reynolds option and set `reader.candidate`.
2. **A copy of each realisation at the reruns' stride, beside them (0.66 GB).** Who: this agent.
   Why: `candidate` is a file name in the reference's folder. Beside the full realisation, the
   name would have to contain the realisation's key, so two realisations' runs would differ in
   `dataset.reader.candidate` and `combine_runs(..., across="trajectory")` would refuse them; and
   the realisation (1001 frames) would have to be read at a stride of 50 while each rerun is read
   at stride 1, which `kinet_raw` cannot do (every option is shared with the candidate). Either
   would have needed a code change; the copy needs none, and is checked equal to the realisation
   at every frame it holds. Alternative: extend `kinet_raw` to read the candidate at its own
   stride and `combine_runs` to ignore a candidate path that names the trajectory. Reverse: point
   `path` at `sys_Re-<Re>_Ma-1en1/<key>.h5` and make those two changes.
3. **Convert every 50th frame of the realisation's clock, not the whole run.** Who: this agent.
   Why: the evaluated frames are every 50th, and whole files would be about 135 GB instead of
   3.51 GB. The converter gained one option, `every` (6 lines of code, a docstring entry and a
   test). Alternative: convert
   only the nine evaluated frames, which needs a frame list rather than a stride and would drop
   frame 0 and the condensate. Reverse: reconvert with `--every 1`; a 64^2 rerun then holds 501
   frames against the realisation's 1001, so the realisation would have to be read at stride 2 and
   the rerun at stride 1, which needs the reader change of decision 2.
4. **`cell: 1`, with a candidate's cell scaled to its grid.** Who: this agent. Why: a coarse
   rerun must lie on the same domain as its realisation remapped, or the pair is refused ("a pair
   must share its grid"); `box` would do it but needs the lattice scales, and the realisations'
   `normalization_plan.lattice` is empty (they predate kinet recording it). The change is 4 lines
   in `KinetRawTrajectory.predictions` and `__init__`, tested on a 16 x 8 run with an 8 x 4
   candidate. Consequence: rows' `time` and `lead_time` are solver steps of the 256^2 run (0 to
   10 000), not the convective units of `kinet_hit_*`'s rows (0 to 2.2553). Alternative: rewrite
   the files' spatial length at conversion, which would put a value in the file that kinet did not
   write. Reverse: drop `cell` and give the realisations' converted files lattice scales.
5. **At Re 5e4, the three wrong-viscosity reruns are left out.** Who: this agent, asked by the
   coordinating session to decide. Evidence (`candidates_checks.txt` and `.json`): the realisation
   is a 512^2 run stored at 256^2, so the 256^2 "control" departs from it by a grid error (velocity
   distance 0.011 at frame 150, 0.155 at 550). The viscosity reruns' own error is smaller than that
   (`re0.9` 0.0115 at frame 150), so in vorticity `re0.9` and `re0.75` fall below the control at
   frame 150, the control lies below every other rerun for 0 to 2 of the five realisations at
   each evaluated frame, and the viscosity ordering holds for 0 to 5. Their known answer is lost,
   and the same axis is tested cleanly at the two lower Reynolds numbers. `bgk`, whose own error
   is about four times the grid error (0.047 against 0.011 at frame 150), and the grid reruns are
   kept: among those four, the 256^2 rerun lies below the other three and `grid64` above `grid128`
   for all five realisations at every evaluated frame in both fields. The `control` file keeps
   its name, and its configuration and label say plainly that it is a grid candidate. Reverse:
   convert `Re-50k/re0.*` from scratch before it is purged (the conversion loop of the kinet_runs
   README), or rerun them from the archived driver, and add them to the kinds.
6. **Analysis grid 128, and 64 for `grid64`.** Who: this agent. Why: 128 is the realisations'
   grid (section 3) and `grid128`'s own, so every kind but `grid64` is scored on one grid; a rerun
   can only be scored on its own grid or coarser. Consequence: the same-grid kinds are not scored
   on their 256^2 grid, so their values differ from the job's distances, which were taken there
   (`re0.5` vorticity `nrmse` 0.092 at 128 against the job's 0.108 at 256, frame 150 of
   `c95586`), and `grid64` is on a grid of its own. Alternatives: 256 for the same-grid kinds,
   affordable at this cost; 64 for every kind, one grid for all but losing most of the gradient
   content (section 3). Reverse: `dataset.analysis_resolution=256` or `64`.
7. **Kinds named as the driver named them** (`re0.9.h5`, not `re0p9.h5`), so one name runs from
   the driver through the scratch folders and the job's checks to the files and the
   configurations. Default kind `grid128.h5`, spec 05's first candidate (Option B).
8. **No ordering analysis built.** Nothing in `fmeval/analysis.py` reads whether a metric's scores
   follow the known order of several candidate runs, and it would be real new code. Written up as
   issue 147, not built.

### Open points

- The ordering across kinds is read by hand until issue 147 is built.
- A card cites one run per dataset, so which kind a card cites for these datasets is open
  (step 30 of `BUILD_ORDER.md`).
- `lead_step` on these rows is the frame index (3 to 11), as for `kinet_shear_layer_refinement`,
  and `lead_time` is in solver steps of the 256^2 grid (decision 4).
- The same-grid kinds are scored at 128, not on their own 256^2 grid (decision 6).
- At Re 5e4 there is no control (decision 5).
- The raw rollouts, the Re 5e4 viscosity reruns and every frame not kept exist only on scratch,
  which is purged after about eight weeks.
- No dynamics figures are drawn for the reruns.
- Not run: any metric on every kind, realisation and Reynolds number; only the cost runs and
  `mse`, `nrmse` and `rmse` on Re 2.5e4.

## 8. The simulation grid, measured, and the reruns on 512^2 (2026-11-28)

Added on 2026-11-28 by the agent that reran this family. It supersedes the statements in sections 2,
3 and 7 about how the realisations and the reruns were simulated, which describe the files of
2026-11-26 and 2026-11-27; those files stay on CFS, untouched, and are listed at the end of this
section.

### Why it was redone

- **Kareem's rule of 2026-11-27**, given to the agent through the coordinating session: "For all
  simulations, you should simulate them at fine enough resolution that the simulation is stable and
  so that the artifacts are quite small to negligable. For kinet, you can simulate at a fine
  resolution and then use the downsampling capability." And: "I want you to rerun simulations using
  a finer grid unless you are sure that the current simulation is sufficiently free from artifacts.
  If artifacts exist then a metric might pick up on that artifact rather than the physics and thus
  our measurement of the metric's response will be tainted." He also asked for the full entropic
  solver (`entropic_BGK` with the `entropic` stabiliser, the Newton solve) and allowed reruns that
  change numbers on a metric's card.
- **What was known before.** The realisations at Re 1.25e4 and 2.5e4 were simulated on $256^2$ and
  stored on $256^2$, with no finer run to compare with. The Re 5e4 realisations were simulated on
  $512^2$ and coarse-grained to $256^2$, the pattern the rule asks for, but $512^2$ had not been
  compared with a finer grid. The archived runs already used the full entropic solver: their
  `config.yaml` sets `simulate_stability: {type: entropic, max_iterations: 50}`, and the step-20
  reruns compose the same stabiliser.

### How fine is fine enough: the measurement

- **Design.** The same physical initial field, run on two grids and reduced to the stored grid, is
  the comparison that answers the question; a seed gives a different field on a different grid. So
  the initial field was carried across grids by the step-20 driver
  (`kinet_runs/isotropic_candidates/candidates_driver.py`), extended by one function,
  `fourier_interpolate`. It takes a realisation's stored step-0 density and velocity on $256^2$ and
  puts them on the finer grid by Fourier zero-padding: the fine field holds exactly the stored
  field's modes and nothing above $|k| = 128$. kinet stores cell-centre values, at $(i + 1/2)h$, so
  each mode is also shifted by the phase that places fine node $j$ at its own cell centre;
  without that shift the fine field sits a quarter of a coarse cell off the coarse one, which
  showed as a 2.7% relative difference in velocity at step 0 before it was corrected. A single
  Fourier mode on 16 cells is reproduced on 32 and 64 cells to 1e-14. The Nyquist row and column of
  the stored field are refused unless they hold less than 1e-20 of the fluctuation energy; the
  stored step-0 fields hold none above $|k| = 32$ (section 3). Populations start at equilibrium,
  $F = F^{eq}(\rho, u)$, as the archived runs did.
- **Runs.** kinet `origin/main` at `e67a1136e` (a detached worktree, no uncommitted changes), one
  A100, the full entropic solver, macroscopic observables only. Per Reynolds number two
  realisations (the first two of the five evaluated): $256^2$ (the driver's `control`), $512^2$ and,
  for one or both, $1024^2$, every 50 frames' worth of steps saved; 16 runs in 7 debug jobs
  (62134509, 62135807, 62135809, 62135810, 62136181, 62136182, 62136220). Lattice velocity is held
  fixed on every grid (acoustic scaling), so grid $N$ takes $10\,000 N / 256$ steps to the same
  dimensionless time 2.2553. Wall time per run: 56 to 83 s at $256^2$, 106 to 116 s at $512^2$, 368
  to 378 s at $1024^2$.
- **Comparison** (`kinet_runs/isotropic_candidates/convergence_checks.py`, output
  `kinet_runs/isotropic_fine/convergence_checks.txt`). Every run is
  reduced to $256^2$ by the block mean that kinet's coarse graining applies, vorticity is the
  spectral curl of that velocity, and at every 5th frame the relative $L^2$ difference of velocity
  and vorticity, energy, enstrophy, vorticity skewness and flatness and the shell spectrum are
  compared, on $256^2$ and again on the $128^2$ analysis grid.
- **The new kinet reproduces the archive.** The $256^2$ rerun on `e67a1136e` matches the archived
  realisation to round-off at Re 1.25e4 and 2.5e4 (velocity difference 2e-11 at frame 150, 1.2e-10
  at frame 550 for `c95586`). The full entropic solver therefore does not change the flow against
  the archived runs.

**Measured** (frames 150 and 550 are the first and last evaluated; $d_u$ and $d_w$ are the relative
$L^2$ differences of velocity and vorticity; "bands" is the largest relative difference of the energy
in the shell bands 1-8, 9-32, 33-64, 65-96, 97-128 over the evaluated frames, with the bands up to 64
in brackets; "native bands" is the same on each run's own grid, where no block mean filters the
shells; E, Z, F are the largest relative differences of energy, enstrophy and vorticity flatness,
and S the largest absolute difference of vorticity skewness, over the evaluated frames):

| Re | Realisation | Pair | $d_u$ / $d_w$ at 150, stored grid | at 550 | $d_u$ / $d_w$ at 150, $128^2$ | at 550 | Bands | Native bands | E / Z / F | S |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.25e4 | `c5ccb2` | 256 vs 512 | 0.0061 / 0.048 | 0.11 / 0.38 | 0.0058 / 0.032 | 0.11 / 0.37 | 0.816 (0.053) | 0.879 (0.054) | 0.0014 / 0.0026 / 0.0042 | 0.008 |
| 1.25e4 | `c5ccb2` | 512 vs 1024 | 0.0014 / 0.0096 | 0.018 / 0.078 | 0.0014 / 0.0073 | 0.017 / 0.072 | 0.083 (0.014) | 0.173 (0.012) | 0.0003 / 0.0005 / 0.0004 | 0.001 |
| 1.25e4 | `6f3450` | 256 vs 512 | 0.0058 / 0.043 | 0.044 / 0.16 | 0.0054 / 0.030 | 0.044 / 0.15 | 0.823 (0.056) | 0.885 (0.061) | 0.0014 / 0.0014 / 0.0055 | 0.008 |
| 2.5e4 | `c95586` | 256 vs 512 | 0.011 / 0.10 | 0.15 / 0.55 | 0.0097 / 0.064 | 0.15 / 0.52 | 0.749 (0.048) | 0.838 (0.051) | 0.0014 / 0.0036 / 0.0157 | 0.041 |
| 2.5e4 | `c95586` | 512 vs 1024 | 0.0023 / 0.024 | 0.038 / 0.20 | 0.0021 / 0.014 | 0.037 / 0.18 | 0.034 (0.018) | 0.119 (0.019) | 0.0003 / 0.0008 / 0.0008 | 0.012 |
| 2.5e4 | `49a8ad` | 256 vs 512 | 0.0068 / 0.067 | 0.081 / 0.34 | 0.0061 / 0.042 | 0.080 / 0.31 | 0.727 (0.047) | 0.824 (0.046) | 0.0014 / 0.0034 / 0.0124 | 0.002 |
| 5e4 | `cf7333` | 256 vs 512 | 0.0098 / 0.11 | 0.18 / 0.56 | 0.0086 / 0.064 | 0.18 / 0.52 | 0.604 (0.079) | 0.745 (0.043) | 0.0015 / 0.0041 / 0.0198 | 0.011 |
| 5e4 | `cf7333` | 512 vs 1024 | 0.0024 / 0.029 | 0.069 / 0.26 | 0.0020 / 0.015 | 0.068 / 0.22 | 0.032 (0.020) | 0.088 (0.011) | 0.0003 / 0.0016 / 0.0031 | 0.004 |
| 5e4 | `6729a8` | 256 vs 512 | 0.010 / 0.12 | 0.16 / 0.61 | 0.0087 / 0.068 | 0.16 / 0.56 | 0.617 (0.121) | 0.752 (0.178) | 0.0016 / 0.0070 / 0.0301 | 0.044 |
| 5e4 | `6729a8` | 512 vs 1024 | 0.0023 / 0.029 | 0.045 / 0.29 | 0.0020 / 0.015 | 0.044 / 0.25 | 0.047 (0.023) | 0.092 (0.025) | 0.0003 / 0.0020 / 0.0046 | 0.003 |

**What the numbers show.**

- **Second order.** Halving the cell cuts the difference by 4.0 to 5.7 in velocity and 3.8 to 14
  in vorticity at every 5th frame from 20 to 150, where the three grids are available (the ratio of
  the 256-512 difference to the 512-1024 difference; the largest vorticity ratios come early, while
  the 512-1024 difference is still near its frame-0 floor). The solver is second order, so the 512-1024
  difference estimates the error of the $512^2$ run (about four thirds of it, by Richardson's
  argument, my inference). At frame 0 the ratio is exactly 4.00 in every case: there the
  difference is only the block mean itself, which reduces one band-limited field differently from
  $512^2$ and from $1024^2$ (1.1e-4 in velocity between $512^2$ and $1024^2$, 4.3e-4 to 4.6e-4
  between $256^2$ and $512^2$); it is a property of the stored representation, not of the solver.
- **Chaos at the late frames.** From frame 350 on the ratio falls (to 2.1 to 3.5 at frame 550 at
  Re 5e4): any difference is amplified by the flow, so late-frame differences shrink more slowly
  than the grid error. How fast a small perturbation grows was measured at Re 5e4, where the
  archived realisation and the $512^2$ rerun differ only in their initial field (the archived run
  started from its own $512^2$ field, the rerun from that field's stored $256^2$ block mean,
  re-interpolated, a difference of 4.3e-4 in velocity at step 0): the velocity difference grows to
  1.5e-3 at frame 150 and 2.2e-2 at frame 550, vorticity to 5.3e-3 and 9.5e-2.
- **$256^2$ has a grid artifact.** On its own grid the $256^2$ run holds 10 to 38% of the energy of
  the $1024^2$ solution in the shells 97 to 128 and 68 to 96% in the shells 65 to 96: the scales
  near the grid are over-damped (the entropic stabiliser and the lattice's own dissipation; my
  reading of where the damping sits). On the stored grid the band 97-128 is off by 60 to 82%, the
  vorticity skewness by up to 0.044, and the velocity difference at frame 150 (0.0058 to 0.011) is
  as large as the mildest ladder steps in velocity (below).
- **$512^2$ is close to converged where the metrics look.** Against $1024^2$, energy, enstrophy and
  flatness change by at most 0.03%, 0.2% and 0.5%, skewness by at most 0.012, and every band of
  shells up to 64 (the $128^2$ analysis grid) by at most 2.3% on the stored grid. The band 97-128 of
  the stored grid differs by 3.2 to 8.3%; on the runs' own grids the $512^2$ solution holds 7 to 17%
  less energy there than the $1024^2$ solution (1 to 5% less in the shells 65 to 96), and on the stored grid the $2 \times 2$ block mean
  keeps more of those shells than the $4 \times 4$ one, which partly offsets it.

### The mildest steps of the degradation ladder

From the three `mse` pilot runs of section 3 (the default realisation of each Reynolds number, the
$128^2$ grid), the median over frames 150 to 550 of the relative $L^2$ distance of each degradation's
lowest non-degenerate level from the clean field, normalised by the fluctuation's rms as the
convergence differences are (`kinet_runs/isotropic_candidates/ladder_mildest_levels.py`, output
`kinet_runs/isotropic_fine/ladder_mildest_levels.txt`). These are the archived $256^2$ fields; the new ones were not run through the
ladder (the evidence step is reserved).

| Degradation (mildest level) | Velocity, Re 1.25e4 / 2.5e4 / 5e4 | Vorticity |
|---|---|---|
| `band_attenuate` | 0.011 / 0.012 / 0.012 | 0.069 / 0.079 / 0.075 |
| `translate_subpixel` (1/8 cell) | 0.013 / 0.016 / 0.016 | 0.049 / 0.060 / 0.060 |
| `coarsen_bandlimited` | 0.014 / 0.018 / 0.019 | 0.16 / 0.22 / 0.23 |
| `median_blur` | 0.020 / 0.023 / 0.024 | 0.13 / 0.18 / 0.20 |
| `gaussian_blur` | 0.039 / 0.041 / 0.036 | 0.038 / 0.024 / 0.017 |
| `bias`, `gain` | 0.010 | 0.010 |
| `additive_noise` | 0.001 | 0.001 |
| `multiplicative_noise` | 1e-4 | 1e-4 |

The structural degradations (smoothing, spectral, displacement, resolution) start at 0.011 in
velocity and 0.017 in vorticity. The pointwise noise, bias and gain levels start far lower, at 1e-4
to 1e-2, by design (their cards: the weakest levels are below what any eye sees); no affordable grid
brings a solver's error below 1e-4, and a smooth solver error is not what those operators add.

### The criterion, and the grid chosen

**Criterion** (the agent's; the coordinating session records it as a judgement for the whole repository).
A simulation grid is fine enough when the same initial field run on a grid with twice the cells per
side, both reduced to the stored grid the way the dataset is stored, shows, at every evaluated
frame:

1. the solver's order of convergence (here the difference falls about fourfold per halving), so
   that the difference is a trustworthy estimate of the coarser run's error;
2. no statistic a metric reads changed beyond a small tolerance: energy, enstrophy and vorticity
   flatness by at most 1%, vorticity skewness by at most 0.05, and the energy of every band of
   shells up to the analysis grid's Nyquist wavenumber by at most 5% (here $|k| \le 64$), and up to
   the stored grid's Nyquist wavenumber by at most 10%;
3. at the first evaluated frame, before chaotic amplification dominates, a field difference on the
   analysis grid below the mildest structural ladder step of the same field: at most a fifth of it
   in velocity, and below it in vorticity.

Late frames are not held to criterion 3: from frame 350 on the difference is dominated by the
amplification of any perturbation, which refinement shrinks only slowly, and a realisation that has
drifted from another but keeps converged statistics is another valid sample of the same flow, not an
artifact (my reasoning). The ladder applies its degradations to the stored field itself, so what can
taint a metric's response there is an artifact in that field (criterion 2), not its drift from an
exact trajectory.

**Applied.**

- $256^2$ fails criteria 2 and 3 at all three Reynolds numbers: the band 97-128 is off by 60 to 82%,
  and its velocity difference at frame 150 on the analysis grid (0.0054 to 0.0097) is a half to four
  fifths of the mildest velocity step (0.011 to 0.012).
- $512^2$ passes criteria 1 and 2 at all three: the ratios above; E, Z, F within 0.5%; S within
  0.012; bands up to 64 within 2.3%; bands up to 128 within 8.3%. Criterion 3 passes in velocity
  (0.0014 to 0.0021 on the analysis grid at frame 150, 0.13 to 0.17 of the mildest step of its
  Reynolds number) and passes in vorticity with a margin that shrinks with the Reynolds number
  (0.0073, 0.014 and 0.015 at Re 1.25e4, 2.5e4 and 5e4, which is 0.19, 0.61 and 0.90 of the
  mildest vorticity step, `gaussian_blur`, 0.038, 0.024 and 0.017).
- **Chosen: $512^2$ at every Reynolds number**, stored on $256^2$ by kinet's coarse graining.
- **Where it was marginal.** (a) At Re 5e4 the vorticity field difference at frame 150 is 0.90 of
  the mildest vorticity step (`gaussian_blur`) on the analysis grid, and on the stored $256^2$ grid
  it is 0.0096 to 0.029, at or above that step at Re 2.5e4 and 5e4. (b) The $512^2$ solution holds 7
  to 17% too little energy in
  the shells 97 to 128, the last octave of the stored grid; a metric run at
  `dataset.analysis_resolution=256` sees it, one run at the configured 128 does not. (c) $1024^2$
  would cut both about fourfold. It was not chosen on cost: with the coarse graining route below, a
  $1024^2$ realisation would write about 335 GB of dense output and coarse-grain it on the CPU in
  about 45 to 60 minutes (extrapolated from the measured 14 minutes for 84 GB at $512^2$, not run),
  about 70 minutes per realisation and 36 GPU-hours for the 31, against the 20 GPU-hours set for
  this task.

### The decisions that followed

1. **Every realisation is rerun from its own stored step-0 field.** Who: this agent. Why: the
   identity of a realisation (its key, its row in the drawn tables, the five evaluated keys in each
   configuration) is its initial field, and carrying that field across grids is exactly what the
   measurement above did; a seeded run on $512^2$ would give an unrelated field. The rerun's initial
   field is the stored field interpolated to $512^2$, so at Re 1.25e4 and 2.5e4 it is the archived
   run's own initial field (stored native, band-limited), and at Re 5e4 it is the archived $512^2$
   field after one $2 \times 2$ block mean and re-interpolation (a 4.3e-4 difference at step 0,
   grown to 2.2e-2 in velocity at frame 550; above). The Re 5e4 realisations were already on
   $512^2$ and pass the criterion; they were rerun anyway so that all three Reynolds numbers come
   from one pipeline and so that their degraded reruns can include an exact control (decision 3).
   Reverse: point the configurations back at the old folders.
2. **The Re 5e4 tool chain, kept exactly.** Simulate on $512^2$ saving every second step; coarse-grain
   with `python -m kinet.apps.coarse_grain ... task.targets_spatial=[256,256]` (block mean,
   `temporal_factor` auto = 2, `time_method` last, vorticity recomputed spectrally); keep coarse
   steps 1, 10, ..., 10 000 with `thin_every10.py`; convert with `python -m
   fmeval.data.convert_kinet`. The converted files have the layout, frame count, clock and
   `discretization` of the old ones (1001 frames on $256^2$, `temporal: {grid: 1000, resolution:
   10.0, length: 10000.0}`, `time_stride: 2`, ending at 2.2553). Why not a temporal factor of 20 with
   a save every 20 steps, which would have written ten times less: kinet's coarse graining then
   records the frame ordinal, not the step, as `time_index`, and keeps the fine run's lattice
   velocity under a time step 20 times longer, so the coarse file's units would no longer be those of
   a coarse run; the dense route is what the tool documents for acoustic scaling. The `processes`
   scheduler, which might have been faster, fails on this rollout ("h5py objects cannot be
   pickled"), and kinet's `.venv` has no `mpi4py` for the `mpi` one. Cost, measured on the first run:
   5 to 6 minutes of simulation with the dense output, 14 minutes of coarse graining, 1.3 minutes of
   thinning, under a minute to convert and check; about 21 minutes per realisation.
3. **The degraded reruns that differ from the realisation in one physical way run on $512^2$.**
   Who: this agent; the brief expected the Re 5e4 arrangement, with no control, at every Reynolds
   number. Why: on $512^2$ realisations, a $256^2$ rerun departs from its realisation by the $256^2$
   grid error (velocity 0.0058 to 0.011 at frame 150), which is larger than the own error of
   `re0.9` (0.0028 to 0.0051 at frame 150 at the two lower Reynolds numbers, section 7). The
   viscosity axis would have been hidden under the grid error at all three Reynolds numbers, as it
   was at Re 5e4, and dropped. So `control`, `re0.9`, `re0.75`, `re0.5` and `bgk` now run on the
   realisation's own grid ($512^2$, the driver's new `--grid 512`), started from the same
   interpolated field as the realisation, and are stored on $512^2$; `grid256` (new), `grid128` and
   `grid64` start from the new realisation's stored step-0 field and keep their grids. The `kinet_raw`
   reader already scales a candidate's cell to its grid (section 7, decision 4), so a $512^2$ rerun is
   read on the realisation's domain and clock with no code change, and the harness block-averages it
   to the analysis grid as kinet's coarse graining does. Reverse: run those kinds with `--grid 256`.
4. **Fine-grid output deleted** on Kareem's instruction of 2026-11-28 ("Since the finer grids take a
   lot of memory, after you downsample you should delete the fine grid simulation when you are
   finished with it"): each realisation's $512^2$ rollout (84 GB) is deleted by the job once its
   coarse-grained file is converted and checked, before the next realisation starts, and the
   convergence runs' $512^2$ and $1024^2$ rollouts once the comparison was written. The archived
   driver, configuration and Slurm lines regenerate every one of them
   (`kinet_runs/README.md`, "Fine-grid isotropic realisations"). Kept, at the simulated
   resolution: each realisation's step-0 fields, one frame, because the degraded reruns and the
   OpenFOAM candidate of build-order step 25 start from them.

### Which equilibrium the entropic stabiliser ran with

On 2026-11-28 another agent found that kinet's `entropic` stabiliser is consistent only with
kinet's `entropic` equilibrium: paired with the polynomial equilibrium it stays stable but lets the
relaxation factor $\alpha$ range from 1.0 to 10.5, gives negative local viscosity in 17 to 20% of
cells and raises the spectrum at the grid scale by about 30 000 against plain BGK (a $1024^2$ forced
run, reported through the coordinating session). Every run here was checked:

- **Configuration.** Every composed configuration of the convergence runs, the realisations and the
  degraded reruns other than `bgk` reads
  `simulate_equilibrium_closure: {F: {type: entropic}}` with
  `collision: {type: entropic_BGK, stabilizer: {type: entropic, max_iterations: 50, input_dists: [F, Feq]}}`
  (each job's `Re-<re>_<kind>.json` in `kinet_runs/isotropic_fine/job_<id>/`); the case
  `homogeneous_isotropic_turbulence/Re-50k_Ma-1en1` pairs them in its defaults. `bgk` swaps both,
  to plain BGK with the polynomial equilibrium, as step 20 did. No run used the stabiliser with the
  polynomial equilibrium, so none was redone.
- **The recorded $\alpha$** (`mesoscopic/stability_scale`, written with the driver's new
  `--record-stability`; `alpha_range.py`, output `kinet_runs/isotropic_fine/alpha_range.txt`): a $1024^2$ run at Re 5e4
  (`cf7333`, job 62140199) stays in [1.99992, 2.00009]; over the 15 runs of each kind and every saved
  frame, `control`, `re0.9`, `re0.75` and `re0.5` on $512^2$ stay in [1.99842, 2.00096] (the
  realisations run the configuration of `control`), `grid256` in [1.98909, 2.00793], `grid128` in
  [1.97397, 2.02286] and `grid64` in [1.91339, 2.07067]. $\alpha = 2$ is plain BGK, so the
  stabiliser corrects the relaxation by at most 0.05% on $512^2$ and by more as the grid coarsens.
  The step-20 rollouts of kinet `d1cd353b8`, which recorded $\alpha$ by default, show the same at
  $256^2$ and coarser (Re 2.5e4 `c95586`: [1.9941, 2.0035] at $256^2$, [1.951, 2.048] at $64^2$).
- **The spectra agree.** The tail of the $512^2$ runs matches $1024^2$ within the band differences
  above, and no run shows a rise at its grid scale; the $256^2$ runs are over-damped there instead.
- **Cost** (reported by the same agent): the consistent entropic collision costs 3.4 times plain BGK
  per step on $1024^2$. The measured wall times above include it.

### The reruns (2026-11-28)

- **Realisations.** All 31 (the ten drawn per Reynolds number and `004ae2`), one debug job each
  (31 jobs, 62136669 to 62151104, listed with their keys in `kinet_runs/isotropic_fine/submitted.txt`), 11.2 GPU-node hours in all, kinet `e67a1136e`. Per realisation: simulation
  291 to 423 s, coarse graining 792 to 907 s, thinning 76 to 80 s, conversion and check 14 to 31 s.
  Every run reached step 20 000; every converted file opens with `KinetRawTrajectory`, holds 1001
  frames at steps 0, 10, ..., 10 000 and no non-finite value. Six of them (the convergence keys)
  were also compared with their convergence runs, which were simulated separately with another
  save cadence: equal to the bit at every 5th frame in density and velocity (`pipeline_check.py`,
  output `kinet_runs/isotropic_fine/pipeline_check.txt`). Against the archived files the new realisations differ by 4.3e-4 to
  4.4e-4 in velocity at frame 0 (the block mean of the interpolated field against its point values),
  by 0.0016 to 0.0092 at frame 150 and 0.031 to 0.087 at frame 550, for `e81d9c`, `004ae2` and
  `e47e04`, with the energy within 0.13%, and on the same clock to the bit.
- **The stored step-0 fields on $512^2$**, one file per realisation in
  `sys_Re-<Re>_Ma-1en1_sim512_step0/<key>.h5`, 8 402 968 bytes each (260 MB for the 31): the
  rollout's `initial_conditions` group (density, velocity and kinet's vorticity on $512^2$, with the
  clocks) and its root attributes.
- **The jobs were moved to the debug queue** after the regular queue started none of nine jobs in
  about two hours; `kinet_runs/isotropic_fine/submitted.txt` lists every submission, the cancelled
  ones marked.
- **Degraded reruns.** 120 runs (the five evaluated realisations of each Reynolds number times
  `control`, `re0.9`, `re0.75`, `re0.5`, `bgk` on $512^2$ and `grid256`, `grid128`, `grid64`), 12 debug
  jobs, 2.1 GPU-node hours; every run reached its last step. Converted by `convert_candidates.py` to
  `sys_Re-<Re>_Ma-1en1_sim512_candidates/` (135 files with the 15 `reference.h5`, 14.7 GB), every
  kept frame checked equal to its rollout slot and every `reference.h5` equal to its realisation at
  stride 50. One short `evaluate.py` run (`mse`, `nrmse`; `kinet_hit_re12p5k_candidates`,
  `control.h5`) read a $512^2$ candidate against its $256^2$ realisation on the $128^2$ grid and
  scored it at 1e-32 or below, on the clock of solver steps 1500 to 5500. The step-20 checks,
  repeated (`kinet_runs/isotropic_fine/candidates_checks.txt`, median over the five realisations):

| Re | Field | Frame | control | grid256 | grid128 | grid64 | re0.9 | re0.75 | re0.5 | bgk |
|---|---|---|---|---|---|---|---|---|---|---|
| $1.25 \times 10^4$ | $u$ | 150 | 0 | 0.00725 | 0.0363 | 0.148 | 0.00513 | 0.0151 | 0.0435 | 0.0494 |
|  |  | 550 | 0 | 0.0955 | 0.386 | 0.775 | 0.0554 | 0.15 | 0.349 | 0.489 |
|  | $\omega$ | 150 | 0 | 0.0473 | 0.172 | 0.428 | 0.018 | 0.0512 | 0.133 | 0.128 |
|  |  | 550 | 0 | 0.313 | 0.772 | 1.14 | 0.188 | 0.407 | 0.661 | 0.925 |
| $2.5 \times 10^4$ | $u$ | 150 | 0 | 0.0101 | 0.0481 | 0.16 | 0.00279 | 0.00825 | 0.0238 | 0.0549 |
|  |  | 550 | 0 | 0.127 | 0.416 | 0.804 | 0.0442 | 0.121 | 0.277 | 0.733 |
|  | $\omega$ | 150 | 0 | 0.088 | 0.244 | 0.504 | 0.0128 | 0.0364 | 0.0962 | 0.184 |
|  |  | 550 | 0 | 0.465 | 0.964 | 1.24 | 0.19 | 0.43 | 0.689 | 1.12 |
| $5 \times 10^4$ | $u$ | 150 | 0 | 0.011 | 0.0456 | 0.153 | 0.00143 | 0.00425 | 0.0124 | 0.0474 |
|  |  | 550 | 0 | 0.153 | 0.382 | 0.831 | 0.0219 | 0.0592 | 0.161 | 0.542 |
|  | $\omega$ | 150 | 0 | 0.122 | 0.277 | 0.486 | 0.00814 | 0.0234 | 0.0633 | 0.169 |
|  |  | 550 | 0 | 0.542 | 0.908 | 1.28 | 0.12 | 0.291 | 0.518 | 0.999 |

  The control is 0 at every frame of every realisation. Four orderings hold for 5 of 5
  realisations at all 9 evaluated frames, in velocity and vorticity, at all three Reynolds numbers:
  the control below every other kind, `grid64` above `grid128` above `grid256`, and `re0.5` above
  `re0.75` above `re0.9`. At Re 5e4 the viscosity axis is back (it was dropped in section 7 because
  the grid error hid it): `re0.9` is 0.0014 in velocity at frame 150 where the old $256^2$ control
  was 0.011. `re0.9` on $512^2$ matches its step-20 value on $256^2$ at the two lower Reynolds
  numbers (0.0051 and 0.0028 against 0.0051 and 0.0028 at frame 150), as a difference between two
  runs on one grid should; `bgk` does not shrink with the grid (0.047 to 0.055 at frame 150 on both
  grids), because it changes the equilibrium as well as the collision. The plain-BGK runs took 17 s
  of stepping on $512^2$ against 80 s for the entropic ones.
- **Deleted from scratch** (`kinet_runs/isotropic_fine/deleted.txt`, one line per file with its size):
  the 31 realisation rollouts on $512^2$ (83 910 136 668 bytes each, 2.60 TB in all, each deleted by
  its job once its file was converted and checked); the 75 degraded reruns on $512^2$ (77.0 GB, once
  converted and checked); the convergence runs on $512^2$ and $1024^2$ (37.3 GB, once the comparison
  and the pipeline check were written); and the test runs (89.8 GB). Nothing that existed before
  this work was deleted, on scratch or on CFS. Every deleted run is regenerated by its job's command
  in `kinet_runs/isotropic_fine/` on kinet `e67a1136e`.
- **What the old files on CFS were on 2026-11-28, when this section was written.**
  `sys_Re-<Re>_Ma-1en1/<key>.h5` (the 31 realisations of 2026-11-26, 65.1 GB) and
  `sys_Re-<Re>_Ma-1en1_candidates/` (the 105 files of 2026-11-27, 3.51 GB) were unchanged and read by
  no configuration; the second set was deleted later that day (section 10). The old realisations remain the source of every
  realisation's initial field (each rerun starts from frame 0 of the old file), the converter's test
  file (`004ae2`, `tests/test_loader_contract.py`) and a record of the $256^2$ runs; at Re 1.25e4 and
  2.5e4 they carry the $256^2$ grid error measured above, and at Re 5e4 they are the earlier $512^2$
  runs from the seeded fields. The old reruns are scored against those old realisations only.
  Deleting either set is Kareem's decision.

### Open points

- The vorticity margin at Re 5e4 (criterion 3) and the 7 to 17% energy deficit of the $512^2$
  solution in the stored grid's last octave are the cost of not using $1024^2$ (above).
- No metric has been run on the new files for a card; the evidence step is reserved.
- The criterion was measured on two realisations per Reynolds number; the other 25 were rerun on
  the grid it chose without their own comparison.
- The root attributes of a rerun are those the driver writes: `identity_key` is the rerun's own
  kinet key, `candidate_reference_key` names the archive key the file is named by, and
  `candidate_kind` reads `grid512` on a realisation. The reader uses none of them.
- The OpenFOAM case of build-order step 25 was built against the old $256^2$ realisation of
  `c95586`; the $512^2$ step-0 fields it should now start from are in
  `sys_Re-<Re>_Ma-1en1_sim512_step0/`.

## 9. The OpenFOAM candidate: run, measured, not made (2026-11-28)

Build-order step 25 (spec 05, Sect. 4.2, Option C): the realisations' initial velocity run in an
independent solver, OpenFOAM, as a candidate scored against them; the difference between a weakly
compressible lattice-Boltzmann run and an incompressible finite-volume run of the same flow is a
realistic candidate error no degradation operator imitates. **No candidate file exists.** The
OpenFOAM solution does not meet the criterion of section 8 at a cost within the step's budget
(about 20 node-hours), so the work stopped at the convergence study and handed the choice to Kareem;
it is not yet made (the options are at the end). Scripts, job records and every check's output:
`kinet_runs/openfoam_isotropic/` (its README section says what is where). Measured numbers are
stated as measured; what is inferred is labelled so.

### What was run

- **Realisations.** The five evaluated ones at Re 2.5e4 (`c95586`, `49a8ad`, `2bf18d`, `0789a4`,
  `e72a16`), so that an OpenFOAM kind would join the five-realisation sweep every kinet kind has; one
  Reynolds number to bound the cost (the earlier plan's choice). The grid and time-step study used
  `c95586`, with `49a8ad` also on $256^2$.
- **Solver.** OpenFOAM v2406 `pisoFoam`, laminar, incompressible, on an $N \times N \times 1$ mesh
  with `cyclic` patches on both axes; `backward` time scheme, `Gauss linear` for convection,
  gradient and (corrected) Laplacian; PISO with a momentum predictor and three pressure correctors;
  GAMG pressure to an absolute tolerance of 1e-10 (relative 0.01 before the last corrector), U to
  1e-12. `pimpleFoam` with three outer correctors was tried as a variant.
- **Same physical problem.** Every mesh runs in the lattice units of the stored $256^2$ grid: box
  256, frame $F$ at $t = 10F$, velocity in cells per step, which is also the number kinet's $512^2$
  run stores (kinet keeps the lattice velocity of a run the same on every grid). kinet sets
  $\nu_N = u_l N / \mathrm{Re}$ on $N^2$ cells, $u_l = \mathrm{Ma}\, c_s = 0.1/\sqrt{3}
  = 0.057735026918962574$; on $512^2$, $\nu_{512} = 0.0577350 \times 512 / 25\,000 =
  1.1824133513003536 \times 10^{-3}$ cell²/step (the step-0 file's `normalization_plan.lattice.nu_l`).
  A cell of the $256^2$ grid is two of the $512^2$ grid's and a step two of its steps, so
  $\nu = \nu_{512} \times 2^2 / 2 = u_l \cdot 256 / \mathrm{Re} = 5.912066756501768 \times 10^{-4}$ on
  every mesh; the setup takes $u_l$ and $\nu$ from the step-0 file and checks them against the formula
  to 1e-12. The initial velocity is the realisation's own $512^2$ step-0 field
  (`sys_Re-25k_Ma-1en1_sim512_step0/<key>.h5`): as stored on $512^2$, Fourier zero-padded on
  $1024^2$ (the isotropic driver's `fourier_interpolate`), block-averaged on $256^2$. The clock is
  kinet's, $t\, u_l / 256$ domain crossings (0.11276 at step 500, as the realisation). Density is the
  constant 1 the solver assumes; no pressure is stored. The Mach-0.1 compressibility of the reference
  is not corrected: kinet's velocity is 0.45% dilatational from step 10 on (norm fraction, measured
  on `c95586`), which an incompressible run cannot reproduce, so about 0.0045 of the velocity
  distance between the two is compressibility (my inference).
- **Runs**, 23 debug jobs, 6.4 GPU-node hours (the regular queue started none of six submissions in
  about four hours): $512^2$, $\Delta t = 0.625$ (Courant number 0.29 at step 0), to frame 1000 for the
  five realisations; $256^2$ at $\Delta t$ 1.25, 0.625 and 0.3125; $512^2$ at 0.3125 to frame 550;
  $1024^2$ at 0.3125 to frame 150; `pimpleFoam` on $256^2$ at the three steps to frame 150. A $512^2$
  trajectory is about 19 minutes on 64 cores (0.07 s per step); a $1024^2$ step takes 0.49 to 0.54 s.

### The study (measured; `c95586`, frame 150, the $128^2$ analysis grid)

Relative $L^2$ distances $\lVert a - b\rVert / \lVert b \rVert$ of velocity and vorticity, as in
section 8 (`kinet_runs/openfoam_isotropic/checks/`: `grid_512_1024.txt`, `grid_256_512.txt`,
`timestep_256.txt`, `timestep_512.txt`, `pimple_256.txt`, `timing.txt`, `parallel_start.txt`).

| Pair | $d_u$ | $d_\omega$ |
|---|---|---|
| $512^2$, $\Delta t$ 0.625 (production) against $1024^2$, $\Delta t$ 0.3125 | 0.0161 | 0.0760 |
| $512^2$ against $1024^2$, both $\Delta t$ 0.3125 (grid only) | 0.0105 | 0.0652 |
| $256^2$ against $512^2$, both $\Delta t$ 0.3125 | 0.0316 | 0.186 |
| $512^2$, $\Delta t$ 0.625 against 0.3125 (time step only) | 0.0085 | 0.026 |
| $256^2$, $\Delta t$ 1.25 against 0.625 | 0.0205 | 0.0615 |
| $256^2$, $\Delta t$ 0.625 against 0.3125 | 0.0132 | 0.0389 |
| $256^2$ `pimpleFoam`, $\Delta t$ 1.25 against 0.625 | 0.0080 | 0.024 |
| $256^2$ `pimpleFoam`, $\Delta t$ 0.625 against 0.3125 | 0.0071 | 0.021 |
| Criterion 3 at Re 2.5e4 (a fifth of the mildest velocity step 0.012; the mildest vorticity step) | 0.0024 | 0.024 |

- **Grid.** The difference falls 3.0 to 3.8 times per halving (frames 50 to 150), about second order.
  Criterion 3 fails at $512^2$ by 6.7 times in velocity and 3.2 in vorticity, and on the grid part
  alone by 4.4 and 2.7.
- **Statistics, $512^2$ against $1024^2$ at frame 150** pass criterion 2: $E$ 0.9981, $Z$ 0.9963,
  flatness 0.9934, skewness 0.970 of 0.33 (0.010 absolute, against 0.05). On the stored grid every
  band of shells up to $|k| = 64$ is within 1%; the band 97 to 128 is 12% high at frame 140 (above the
  10% of criterion 2) and 5% at frame 150. On the $512^2$ grid itself the band 193 to 256 holds 1.36
  to 1.67 times the $1024^2$ run's energy: a central scheme's pile-up below its Nyquist wavenumber,
  small in absolute terms (the tail $E(256)/\max E$ is 1.2e-10) and removed by the block mean to the
  analysis grid. $256^2$ piles up strongly: its band 97 to 128 is 2 to 3 times $512^2$'s.
- **Time step.** The field depends on $\Delta t$ more than the time scheme's order suggests: on
  $256^2$ the differences fall only 1.55 times per halving of $\Delta t$ (an observed order of about
  0.6), and with `pimpleFoam`'s outer correctors 1.13 times, though its differences are smaller. At
  $512^2$ the statistics barely depend on it ($E$ within 0.04%, $Z$ 0.5%, flatness up to 2.2% late in
  the window) while the field at frame 150 moves by 0.0085 and 0.026. Reading (my inference, not
  checked against OpenFOAM's source): the momentum interpolation of OpenFOAM's collocated scheme
  ties its damping to the time step, so the solution keeps depending on $\Delta t$; outer correctors
  converge the splitting within a step but not that dependence.
- **Solver tolerances and decomposition.** Pressure relative tolerance 0.01 against 0: 6.4e-9 after
  80 steps on $512^2$. 16 against 64 ranks: 4.4e-13.
- **Energy budget** (`energy_budget.txt`). For incompressible flow on a periodic box
  $\mathrm{d}E/\mathrm{d}t = -2\nu Z$ exactly, so $-\dot E / (2 \nu Z)$ above 1 is the fraction of
  dissipation the scheme adds. $256^2$: 1.41 to 1.77; $512^2$: 1.07 to 1.16 over the five
  realisations; kinet's realisations on their stored grid: 0.90 to 1.07. The added dissipation falls
  about fourfold per halving of the grid (0.65 to 0.15 at $\Delta t$ 0.625 between frames 10 and 20)
  and only slowly with the time step (1.77, 1.65, 1.52 on $256^2$); `pimpleFoam` leaves it unchanged.

### How the $512^2$ runs sit against kinet (measured, median of the five realisations)

`grid512_vs_kinet.txt`: frame 0, 0 exactly; frame 10, $d_u$ 0.0056, $d_\omega$ 0.0052; frame 150,
0.065 and 0.21, energy 0.998 and enstrophy 0.991 of the realisation's; frame 550, 0.76 and 1.12. At
frame 150 kinet's own reruns are at 0 (`control`), 0.0028 (`re0.9`), 0.0101 (`grid256`), 0.048 and
0.244 (`grid128`) and 0.055 and 0.184 (`bgk`) (section 8), so the OpenFOAM runs sit beside `grid128`
and `bgk`. Their own error at frame 150, estimated by the $1024^2$ comparison as about 0.016 and
0.076, is roughly 25% and 35% of their distance from kinet (my inference): a candidate built from them
would score OpenFOAM's truncation error together with the solver-to-solver difference.

### Two things the parallel runs needed

- **MPI in the image.** OpenFOAM's Open MPI 4.1.6 hangs at start-up inside the Shifter image until
  hwloc's GL and GPU plugins are switched off (`HWLOC_COMPONENTS=-gl,-opencl,-cuda,-nvml,-rsmi,-levelzero`,
  with shared-memory transport only); the image's `mpirun` then works on one node. `srun --mpi=pmix`
  did not start in 420 s.
- **decomposePar's periodic processor patches.** decomposePar gives each `processorCyclic` patch (a
  processor cut that is also the periodic boundary) the values of the patch's own cells, where a
  processor patch must hold the cells across it, and the solver computes its first face flux from
  them. Uncorrected, a parallel run differed from the serial run by 6.2e-5 after 8 steps on $512^2$
  and was not invariant under a translation of the field by half the box, while the serial run was
  (2e-13). `foam_case.py coupled` writes the cells across into every such patch after decomposition;
  the parallel run then equals the serial run to 1.4e-13. Neither `foamFormatConvert -parallel`,
  `setFields -parallel` nor a `value` entry on the serial patch changes what decomposePar writes, and
  stating the cyclic translation explicitly made no difference. Every run in the study used the
  correction.

### The kinet layout, verified

On a 16-step $512^2$ test, the OpenFOAM output written as a kinet grouped rollout
(`foam_case.py rollout`: `observables/velocity` and `observables/density`, `initial_conditions/`,
`time/time_index` with step $s$ in slot $s-1$ and NaN elsewhere, `time/time_convection`, and the
root attributes of the realisation's rollout that describe the data, `boundary_conditions` among
them), reduced by `python -m kinet.apps.coarse_grain` with `task.temporal_factor=1` and converted by
`python -m fmeval.data.convert_kinet`, equals the $2 \times 2$ block mean of what OpenFOAM wrote
bitwise; kinet's recomputed vorticity matches the spectral curl to 5e-15; it is on the realisation's
clock to the bit, opens with `KinetRawTrajectory`, is 0 from the realisation at step 0 and 1.54 from
its own x-y transpose. A temporal factor above 1 would renumber `time_index` by frame and break the
clock the candidate must share with `reference.h5`. No product was converted.

### The options (Kareem's choice, not made)

1. **Accept the $512^2$ runs as they are**, documented as OpenFOAM at a typical resolution: smooth
   error, statistics and bands up to $|k| = 64$ converged within 1% on the analysis grid, its own
   error about a quarter to a third of its distance from kinet, a small pile-up at its own grid
   scale. Cost: no compute; coarse graining, conversion and checks take a few minutes on a login node
   (`run_job.sh` with `CONVERT=1`, or the same steps by hand), then a kind `openfoam.h5` beside the
   kinet kinds. It does not meet Kareem's rule that artifacts be negligible.
2. **Drop the OpenFOAM candidate.** kinet's `bgk` rerun already supplies an error from a different
   numerical scheme at about the same distance.
3. **Run $1024^2$** for the five realisations: about 5 node-hours each, about 25 in all (the measured
   step cost; the total is inferred), against the step's budget of 20. Projected from the measured
   factor of about 3 per halving, its grid error alone at frame 150 would be about 0.0035 in velocity,
   still above 0.0024, plus a time-step part; showing it would need a $2048^2$ run, about 8 times the
   $1024^2$ cost per realisation on one node (inference).

The agent leaned to 1 or 2 (its judgement); `pimpleFoam` does not change the picture.

### Where the output is

Nothing on CFS. On scratch, purged after about eight weeks:
`/pscratch/sd/k/khegazy/kinet_datasets/openfoam_isotropic/Re-25k/<kind>/` (each run's case and
grouped rollout; the five $512^2$ rollouts are 3.18 GB, the cases about 60 GB), the job logs beside
it, and the working copies under `/pscratch/sd/k/khegazy/kinet_datasets/_provenance/openfoam_isotropic/`.
Deleted (`kinet_runs/openfoam_isotropic/deleted.txt`): the agent's own test, diagnostic and timing
cases (8.7 GB) and two time folders a reconstruction cut off by a job's limit left partial. Option 1
would convert the five $512^2$ rollouts and then delete the $512^2$ cases; options 2 and 3 make all
of it deletable.

### Open points

- The choice above.
- The convergence study used one realisation; the time-step and solver comparisons one each.
- The earlier OpenFOAM case of 2026-11-27 (on the old $256^2$ realisation of `c95586`) is superseded;
  its scratch folder `_provenance/openfoam_isotropic/` (outside `kinet_runs/`) was left as it was.

## 10. The realisations and reruns rebuilt from $1024^2$ (2026-11-28)

Added on 2026-11-28 by the agent that made section 8. It supersedes section 8's choice of grid and
its files; section 8's measurements and criterion stand as they were.

### Why

The coordinating session put to Kareem that $512^2$ passes this family's three-point test but would
fail the stricter shear-layer test of judgement 021 in vorticity at Re 2.5e4 and 5e4 (1.4 to 1.5%
against the 1% gain level), and that $1024^2$ would cost about 36 GPU-hours. His answer, verbatim:
"run at 1024".

### Is $1024^2$ itself converged: one realisation against $2048^2$ (measured)

`cf7333` at Re 5e4, from the same interpolated initial field, on $1024^2$ and on $2048^2$ (job
62189659; 445 s and 2201 s of job time), every 5th frame saved, reduced to the stored grid by block
mean and compared by `convergence_checks.py grid1024,grid2048`, which now also reports the density
fluctuation's distance $d_\rho$ (`kinet_runs/isotropic_1024/convergence_checks.txt`):

| Grid pair | $d_u$ / $d_\omega$ / $d_\rho$ at 150, stored grid | at 550 | at 150, $128^2$ | at 550, $128^2$ | Bands to 128 (to 64) | Native 1024/2048, shells 97-128 | E / Z / F | S |
|---|---|---|---|---|---|---|---|---|
| 1024 vs 2048 | 5.7e-4 / 6.7e-3 / 4.4e-4 | 0.020 / 0.081 / 0.021 | 5.0e-4 / 3.7e-3 / 4.3e-4 | 0.020 / 0.066 / 0.021 | 2.4% (0.6%) | 0.98 to 1.00 | 0.01% / 0.04% / 0.10% | 0.001 |
| 512 vs 1024 (section 8) | 2.4e-3 / 0.029 / — | 0.069 / 0.26 / — | 2.0e-3 / 0.015 / — | 0.068 / 0.22 / — | 3.2% (2.0%) | 0.91 to 0.93 | 0.03% / 0.16% / 0.31% | 0.004 |

- **Order.** From the 512-1024 difference to the 1024-2048 one the velocity and vorticity
  differences fall by 4.1 and 4.3 at frame 150 on the stored grid (4.06 and 4.03 on the $128^2$
  grid) and by 3.4 and 3.2 at frame 550, where chaotic growth takes over. At frame 0 the difference
  is the block mean's own (2.7e-5 in velocity between $4 \times 4$ and $8 \times 8$ means).
- **The $1024^2$ solution's last octaves.** On their own grids $1024^2$ holds 98 to 100% of
  $2048^2$'s energy up to shell 128, 95 to 96% in shells 129 to 192 and 85 to 88% in shells 193 to
  256, all beyond the stored grid.

**The three-point test of section 8** passes with wide margins: (1) order about four; (2) E, Z, F
within 0.1%, S within 0.001, bands within 0.6% up to $|k| = 64$ and 2.4% up to 128; (3) on the
analysis grid at frame 150, velocity 5.0e-4 against 0.012 (0.04 of the mildest structural step) and
vorticity 3.7e-3 against 0.017 (0.22).

**The shear-layer test of judgement 021** (the estimated solver error of each field at each
evaluated frame below the change the mildest level of every degradation axis but the two noise
axes makes there; the error estimated as four thirds of the 1024-2048 difference, Richardson's
factor for second order; the levels per frame from the Re 5e4 `mse` pilot run of section 3 on the
$128^2$ grid, which now also reports density, `ladder_mildest_levels.txt`):

| Frame | Velocity: error / mildest (axis) | Vorticity | Density |
|---|---|---|---|
| 150 | 6.6e-4 / 0.010 (bias): 0.07 | 5.0e-3 / 0.010 (gain): 0.50 | 5.7e-4 / 0.0023 (`coarsen_bandlimited`): 0.25 |
| 200 | 1.1e-3 / 0.010: 0.11 | 7.9e-3 / 0.010: 0.79 | 8.9e-4 / 0.0025: 0.36 |
| 250 | 1.4e-3 / 0.010: 0.14 | 1.02e-2 / 0.010: 1.02 | 1.2e-3 / 0.0024: 0.52 |
| 300 | 2.4e-3 / 0.010: 0.24 | 1.4e-2 / 0.010: 1.39 | 2.5e-3 / 0.0025: 0.99 |
| 350 | 3.9e-3 / 0.010: 0.39 | 1.8e-2 / 0.010: 1.77 | 4.8e-3 / 0.0025: 1.95 |
| 400 | 7.1e-3 / 0.010: 0.71 | 2.8e-2 / 0.010: 2.82 | 9.5e-3 / 0.0022: 4.24 |
| 450 | 1.4e-2 / 0.0098 (`band_attenuate`): 1.41 | 4.3e-2 / 0.010: 4.28 | 1.9e-2 / 0.0019: 10.2 |
| 500 | 1.7e-2 / 0.0095: 1.82 | 6.0e-2 / 0.010: 6.00 | 2.3e-2 / 0.0017: 13.1 |
| 550 | 2.7e-2 / 0.0089: 3.01 | 8.9e-2 / 0.010: 8.86 | 2.8e-2 / 0.0016: 18.0 |

It holds at frames 150 and 200 in every field, reaches the level at frame 250 in vorticity and 300
in density, and fails from there on, by 3.0, 8.9 and 18 times at frame 550.

- **The late difference still falls with the grid, more slowly.** At frame 550 it falls by 3.4 in
  velocity and 3.2 in vorticity per halving, against about four at frame 150.
- **Why the factor falls below four late (inference).** The flow amplifies any small difference: a
  4.3e-4 change of the initial field, with the grid unchanged, grows to 2.2e-2 in velocity by frame
  550 (section 8), the size of the 1024-2048 difference there.
- **What holds at the late frames (measured).** The single-time statistics agree at every evaluated
  frame, 550 included: energy, enstrophy and vorticity flatness within 0.01%, 0.04% and 0.10%,
  skewness within 0.001, and every shell band within 0.6% up to $|k| = 64$ and 2.4% up to 128. The
  late fields are a faithful realisation of the flow; the pointwise difference says which trajectory
  it is. That is why the three-point test exempts the late frames, and why the set is usable there
  for metrics that read statistics, while a metric's pointwise response at late frames carries the
  trajectory's drift from a finer grid's.
- **Kareem's decision (2026-11-29), verbatim:** "Because this is a chaotic system there will be a
  divergence unless the resolution becomes very fine. Simulating at 1024 is too expensive. Do not
  simulate above Re=50000, if you want other Reynolds numbers the pick smaller ones". The late-frame
  point-for-point difference is the expected divergence of a chaotic flow; no finer isotropic grid
  will be run to chase it, and $1024^2$ is the finest grid of these sets. The rebuild was finished
  with the jobs already running (the coordinating session's call: the last job was nearly done and
  the $512^2$ files of the replaced realisations were already deleted), and the 13 realisations
  outside the evaluated subset and its three spares were not rebuilt.

### How the reruns were run, and what went wrong on the way

- **The pipeline**, unchanged in substance from section 8: for each key, the driver simulates on
  $1024^2$ (40 000 steps, every fourth saved so that kinet's coarse graining with its automatic
  temporal factor of four can pick the last step of each window), kinet's coarse graining reduces
  the run to $256^2$, `thin_every10.py` keeps every tenth coarse step, the step-0 fields are kept,
  `fmeval.data.convert_kinet` converts, the converted file is checked, and the $1024^2$ rollout
  (252 GB: density and velocity only, since the coarse graining recomputes vorticity, which the
  driver's new `--no-vorticity` leaves out) is deleted.
- **Coarse graining was the slow step, until its chunks were set.** With kinet's default chunks the
  coarse graining of one $1024^2$ realisation took 67 to 79 minutes for density and well over four
  hours for velocity with four running on a node (about 26 MB of coarse output a minute), at 20 to
  40% of a core per process, while the disk reads such a file at 0.9 GB/s (`dd`). The cause: kinet
  writes one frame per HDF5 chunk ($1024^2$ cells), its default dask chunks are 256 cells per side,
  and HDF5's 1 MB chunk cache cannot hold an 8 or 16 MB chunk, so each chunk is read once per
  $256 \times 256$ block, sixteen times (the agent's reading of the code, `contiguous_array_chunks`
  and `aligned_chunks` in `kinet/data/coarse_graining/schedule.py`). With
  `task.chunks={X0: 1024, X1: 1024}` the same velocity coarse graining wrote about 290 MB a minute
  on a login node, eleven times faster (measured over three minutes). The job script now passes it.
  The coarse-grained values do not depend on the chunking (a block mean over the same cells); the
  pipeline check below compares the output with an independent block mean.
- **Overlap.** The job script simulates the next key on the GPU while earlier keys are
  coarse-grained in the background, at most `MAXPOST` (4) at once, which bounds the $1024^2$
  rollouts that exist at a time to five per job.
- **Four jobs of 2 h 45 min ran out of time** (62197329, 62197331, 62197332, 62197333) with eight
  realisations simulated and their coarse graining unfinished; the script then gained a branch that
  post-processes a complete rollout found in its output folder instead of simulating it again, the
  eight rollouts were moved into the output folders of the jobs that finished them, and their keys
  were rerun from there. Their third keys were made to skip with empty placeholder files on CFS,
  removed once those jobs had ended. Four 8-hour jobs (62216389 to 62216392) simulated every
  remaining realisation and were cancelled at 08:15 on 2026-11-29 while their coarse graining crawled
  at the default chunks; two jobs of nine realisations each (62235881, 62235883) were cancelled
  after ten minutes, when eight coarse grainings on one node wrote no more in total than one alone
  (about 330 MB a minute per node, so nine per job would not have fitted in five hours). Six jobs of
  three realisations each (62240650 to 62240655, 4 h limit) then post-processed the 16 complete
  rollouts and simulated `e72a16` and `f19e41`; three coarse grainings in parallel took about
  8000 s, so each job ran about 2 h 20 min.
- **Parallel jobs on one kind of degraded rerun overwrote each other's records** in that kind's
  `summary.json` (two debug jobs on `control` at Re 1.25e4 and 2.5e4). The driver now merges the
  file before writing, and the lost records were restored from the jobs' own logs, where the driver
  writes every record as it writes the summary; every candidate kind's summary was checked to hold
  all five realisations before conversion.
- **The degraded reruns on $1024^2$** ran on the debug queue, two or three per job (about eight
  minutes each); the third of a job sometimes reached the walltime, where kinet's walltime guard
  stopped it cleanly, and those six were rerun.

### The realisations, checked (2026-11-29)

Eighteen realisations were rebuilt on $1024^2$: the five evaluated at each Reynolds number and
`3519ce`, `f3e96c` and `8a91f8` at $1.25 \times 10^4$, which were among the first jobs' keys. Each
was checked three ways before its $512^2$ file was deleted:

1. **By its job**: 1001 frames at coarse steps 0, 10, ..., 10 000, nothing non-finite, opened by
   `KinetRawTrajectory`.
2. **By `verify_realisations.py`** (`kinet_runs/isotropic_1024/verify_realisations.txt`): the
   stored $1024^2$ step-0 field equals the archived $256^2$ step 0 Fourier-interpolated to
   $1024^2$ (to 6.7e-16), frame 0 of the converted file is exactly the $4 \times 4$ block mean of
   that field, and frame 150 differs from the $512^2$ file's by 1.4e-3 to 2.5e-3 in velocity, the
   size the $512^2$ grid error has there.
3. **Against an independent route**, once: the converted `cf7333` equals, at every fifth frame, the
   $4 \times 4$ block mean of the separately run $1024^2$ convergence run of the same key, with no
   difference at all (`pipeline_check.txt`), as the $512^2$ pipeline did in section 8.

### The degraded reruns, checked

All 135 reruns (nine kinds, five realisations, three Reynolds numbers) reached their last step.
The control equals its realisation at every compared frame (345 frame entries, distance exactly
zero). Five orderings hold for all five realisations at every evaluated frame, in velocity and in
vorticity, at every Reynolds number: the control below every degraded rerun, $64^2$ above $128^2$
above $256^2$ above $512^2$, and Re × 0.5 above Re × 0.75 above Re × 0.9
(`candidates_checks.txt`; the page carries the median distances). The entropic relaxation factor
$\alpha$ stayed within [1.99987, 2.00010] on $1024^2$, [1.99842, 2.00096] on $512^2$, [1.989, 2.008]
on $256^2$, [1.974, 2.023] on $128^2$ and [1.913, 2.071] on $64^2$ (`alpha_range.txt`); every
configuration but `bgk` pairs the entropic stabiliser with the entropic equilibrium.

A cross-check: for `cf7333` the $512^2$ rerun differs from its realisation by 0.0024 in velocity
and 0.029 in vorticity at frame 150 and by 0.069 and 0.258 at frame 550, the same as the $512^2$
against $1024^2$ convergence comparison of that key on the stored grid (0.0024 and 0.029, 0.069 and
0.26). It should be: the two pairs are the same runs apart from their save cadence.

### Compute

51.6 node-hours of GPU nodes in all (`submitted.txt`, `sacct`). Each job held a whole node of four
A100s and used one, so these are node-hours; the "GPU-hours" of the estimates above (about 36) were
meant the same way. Realisations 40.1 (14.5 of them in the four cancelled 8-hour jobs, mostly coarse
graining at the default chunks, and 11.0 in the four that timed out), degraded reruns 10.7 and the
convergence runs 0.8. The overrun on the estimate is the coarse graining: its cost was not measured
before the first jobs, and at the default chunks it took longer than the simulation.

### Files

On CFS, under `kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/`:
`sys_Re-<Re>_Ma-1en1_sim1024/` (18 realisations, 37.8 GB), `sys_Re-<Re>_Ma-1en1_sim1024_step0/`
(their step-0 fields on $1024^2$, 0.45 GB) and `sys_Re-<Re>_Ma-1en1_sim1024_candidates/` (150
files, 57.0 GB). The configurations read only these. The $512^2$ files of the other 13
realisations stay in `sys_Re-<Re>_Ma-1en1_sim512/`, unread, and all 31 step-0 fields on $512^2$ stay
in `sys_Re-<Re>_Ma-1en1_sim512_step0/`.

### Deleted

Every deletion is listed with its size in `kinet_runs/isotropic_1024/deleted.txt`.

- **On CFS, by this work:** the 18 superseded $512^2$ realisation files (2 099 517 536 bytes each,
  37.8 GB), each only after its $1024^2$ replacement had passed the three checks above, and the
  three `sys_Re-<Re>_Ma-1en1_sim512_candidates/` folders (135 files, 14.7 GB) after the $1024^2$
  reruns had been converted and checked.
- **On CFS and scratch, by the coordinating session** (2026-11-29): the candidate folders of the
  first rebuild's step-20 runs, `sys_Re-{12p5k,25k,50k}_Ma-1en1_candidates/` (105 files, 3.51 GB),
  and their scratch output `/pscratch/sd/k/khegazy/kinet_datasets/isotropic_candidates/` (275.7 GB).
- **On scratch, by this work:** every $1024^2$ realisation rollout once its job had converted and
  checked it (251 715 215 461 bytes each), the $2048^2$ and $1024^2$ convergence rollouts of
  `cf7333` (27.1 GB and 6.8 GB) once compared, the 135 rerun rollouts (374 GB) and the 18 thinned
  $256^2$ tiers (37.8 GB) once converted and checked, and the $512^2$ work's scratch output under
  `isotropic_fine/` (118 GB).

### Open points

- The 13 realisations outside the rebuilt 18 exist only on $512^2$ and are not read. Kareem's
  decision of 2026-11-29 settles that they stay so.
- `docs/datasets/logs/kinet_runs/openfoam_isotropic/energy_budget.py` reads the $512^2$
  realisation files of the Re 2.5e4 evaluated keys, which are now deleted; the OpenFOAM records it
  produced stand, but it no longer reruns as archived. Its candidate starts from the $512^2$ step-0
  fields, which stay.
- No metric has been run on the rebuilt sets; the cards' runs on the earlier files predate them.

## 11. The OpenFOAM candidate, made from the $512^2$ runs (2026-11-30)

Added by the agent of section 9. It supersedes section 9's "not made" and its open choice; section
9's measurements stand, apart from the error share corrected below.

### The decision

Kareem was given section 9's three options and answered, verbatim: "Is this something that NeurDE
can simulate? Otherwise run at 512". kinet's learned solver has no trained model for a weakly
compressible case and training is outside this project (the coordinating session's reading of
kinet's code), so the answer is option 1: the five $512^2$ OpenFOAM runs are the candidate, labelled
with their own error. His later rule ("Simulating at 1024 is too expensive. Do not simulate above
Re=50000", 2026-11-29; build-order decision 20) rules out an OpenFOAM run on $1024^2$, so nothing was
simulated for this section.

### What was done

1. **Files made** (2026-11-28, before the realisations were rebuilt): each run's grouped rollout
   reduced to $256^2$ by `python -m kinet.apps.coarse_grain` (block mean, `task.temporal_factor=1`),
   converted by `python -m fmeval.data.convert_kinet --every 5` (frames 0, 50, ..., 1000, as every
   kinet kind), and checked against the OpenFOAM case it came from (`roundtrip_check.py`: velocity
   equal to the block mean bitwise, vorticity to the spectral curl within 9.0e-15, clock exact,
   1.36 or more from its own x-y transpose). Five debug jobs of `stage_candidates.sh`, 0.49 node-hours;
   on the login node the coarse graining would have taken about an hour per key, because it writes
   all 10 000 time slots densely and recomputes vorticity on each (about 21 GB per key).
2. **Placed on CFS** (2026-11-30) as `sys_Re-25k_Ma-1en1_sim1024_candidates/<key>/openfoam.h5`, five
   files of 44 069 384 bytes, compared byte for byte with the staged copies.
3. **Read as the other kinds are** (`reader_check.py`, `checks/cfs_reader_check.txt`): with the
   candidates configs' `cell: 1` and `candidate: openfoam.h5`, 21 frames on $256^2$ with density,
   velocity and vorticity, the clock equal to `reference.h5`'s (steps 0 to 10 000 of the $256^2$
   grid), every value finite, density exactly 1.
4. **Lined up as `grid512.h5` is** (`checks/cfs_alignment_with_grid512.txt`): the same domain (256 by
   256), clock and frames. It differs in how it is stored: `grid512.h5` is stored on $512^2$ and read
   with cells of 0.5, `openfoam.h5` was already reduced to $256^2$ by kinet's coarse graining and is
   read with cells of 1, so the harness labels its rows with resolution 256, not 512. Storing it on
   $512^2$ would need its rollout rewritten on the $512^2$ grid's step count, because its clock counts
   steps of the $256^2$ grid (section 9); the reduction is the block mean the harness would apply
   anyway.

### Measured against the $1024^2$-based realisations

`candidate_files_check.py` over every kind of the candidates folders (`checks/candidate_files_sim1024.txt`);
relative $L^2$ distances on the realisation's $256^2$ grid, median of the five realisations.

| Frame | $d_u$ openfoam | $d_\omega$ openfoam | energy ratio | enstrophy ratio | $d_u$ bgk | $d_u$ grid512 | $d_u$ grid128 |
|---|---|---|---|---|---|---|---|
| 0 | 1.13e-4 | 1.51e-4 | 1 | 1 | 3e-16 | 1.13e-4 | 1e-15 |
| 50 | 0.0143 | 0.0354 | | | 0.0123 | 0.00036 | 0.0108 |
| 150 | 0.0653 | 0.213 | 0.998 | 0.991 | 0.0551 | 0.00209 | 0.0496 |
| 550 | 0.746 | 1.12 | 0.996 | 0.976 | 0.729 | 0.0315 | 0.414 |

- **Step 0 is no longer zero**: the realisations now start from the $1024^2$ field and the OpenFOAM
  runs from the $512^2$ one; `grid512` starts from the same $512^2$ field and is the same 1.13e-4 away.
- Against the $512^2$-based realisations (stage 1, `checks/staged_candidate_files.txt`) the medians
  were 0.0655 and 0.212 at frame 150 and 0.757 and 1.12 at 550: the change of reference moves them by
  at most 1.5%.
- OpenFOAM is farther than every kinet kind in velocity at every evaluated frame for all five
  realisations, except `bgk` from frame 450 on (3 to 4 of 5). In vorticity it is nearer than
  `grid128` at frame 150 for 4 of 5 and farther from frame 250 on.
- **The share that is OpenFOAM's own error**, remeasured (`checks/own_error_share.txt`): OpenFOAM's
  $512^2$ run of `c95586` against its $1024^2$ run at frame 150 (section 9) over the candidate's
  distance from the new realisation, both on the same grid: **25% in velocity and 41% in vorticity on
  the $128^2$ analysis grid**, 26% and 50% on the $256^2$ stored grid. `c95586` is also the median
  realisation at that frame. It is a lower estimate: the $1024^2$ OpenFOAM run has an error of its own.
  Section 9's "roughly 25% and 35%" divided an own error on the $128^2$ grid by a distance on the
  $256^2$ grid, which understated the vorticity share; these figures replace it.
- **The part only compressibility explains** (`checks/dilatational_part.txt`): the realisations'
  dilatational velocity is 0.29 to 0.45% of their velocity norm at frames 50 to 550, which no
  incompressible run reproduces.

### Density

The candidate's density is exactly 1, and the realisation's spatial mean is 1, so on density the
candidate is the `mean_field` anchor. One evaluated frame of `c95586` scored on density alone with
the 20 metrics that read it (login node; `checks/density_probe.txt`) gave the candidate exactly the
anchor's value under every metric, and NaN under `increment_flatness` and `tail_index`, which are
computed on the prediction itself and are zero over zero on a constant field. The candidate is
therefore scored with `fields=[velocity,vorticity]`; the configurations' comments, the page and
`configs/cards/default.yaml` say so.

### Decisions and why

1. **`openfoam` is a kind of the existing candidates datasets, not a dataset of its own.** Why: the
   kind is chosen by file name, so the only changes are a file in each realisation's folder and the
   comments that list the kinds; it combines across realisations like every other kind. Reverse:
   delete the five files and the comment lines.
2. **Stored on $256^2$** (decision above). Reverse: rewrite the rollouts on the $512^2$ step count and
   convert without coarse graining; the runs would have to be regenerated, since the rollouts are
   deleted.
3. **Density left in the file and excluded on the command line.** Why: the file layout is the same
   for every kind, and a constant density is the honest output of the solver; leaving it out would
   make the reader report fewer fields for one kind. Reverse: drop `observables/density` from the
   rollout writer.
4. **Issue 152 deleted**: the candidate exists and its error share is measured; nothing it asked for
   remains open.

### Deleted

On scratch (`kinet_runs/openfoam_isotropic/deleted.txt`, 196.5 GB over sections 9 and 11): the five
$512^2$ rollouts (635 723 776 bytes each) and the staged copies (44 069 384 bytes each), after the
files on CFS were checked; before them, the cases, the sensitivity and $256^2$ runs, the $1024^2$
case and the coarse-grained tiers. Nothing on CFS was deleted or overwritten. `energy_budget.py`
reads inputs that no longer exist; its recorded output stands.

### Open points

- No metric has been run on the candidate for a card; the evidence step is reserved.
- The own-error share rests on one realisation's $1024^2$ OpenFOAM run, to frame 150 only.

## 12. The page brought to the dataset-page standard, with three videos (2026-11-30)

Added by the page agent. Nothing about the data, the configurations or the runs changed.

- **The page** (`docs/datasets/decaying_isotropic_2d.md`) now opens with the five sections of
  `docs/recipes/add-a-dataset.md`, step 6, in order. Existing text was moved, not rewritten, and no
  number, configuration name in backticks, code block or link was removed (checked by script
  against the previous version). The solver paragraph and the archive paragraph of "The problem"
  and the conversion paragraph went to "How it was generated"; the table "Variations of this
  problem in the repository", with the evaluation commands below it, became a subsection of "How it
  was generated", each configuration's first cell gaining GitHub links to its configuration and its
  solver configuration (`isotropic_1024/job_62240650/Re-12p5k_grid1024_config.yaml`,
  `job_62240653/Re-25k_...`, `job_62240655/Re-50k_...`; for the candidates the `isotropic_1024/`
  folder with `job_62195586/Re-50k_bgk_config.yaml` as an example, and at Re 2.5e4 the OpenFOAM
  `case_template/` and `runs/grid512/`), and a paragraph linking both fragments and the three run
  archives. "The converted subset", "Degraded solver runs scored against their realisations" and
  "An independent solver" follow unchanged, apart from one added sentence after the kinds table:
  every realisation and kinet rerun but `bgk` uses the full entropic collision, and `bgk` is plain
  BGK on purpose (section 8 records Kareem's request for the full entropic solver; spec 05,
  Sect. 4.2, the different collision model).
- **New:** a description of the flow and its three stages (from section 3 of this log, marked as
  measured on 2026-11-26 on the files of that date); a per-configuration "What it tests" table and
  list, from sections 1 and 7 of this log, spec 05 (Sects. 1, 4.1, 4.2), spec 01 (Sect. 1 and
  Option C) and `CLAUDE.md`; "Why this is the right test" with its limits, including Kareem's
  ruling of 2026-11-29 quoted verbatim from section 10, the result of judgement 021's test on the
  $1024^2$ run (section 10), and the palinstrophy lost on the $128^2$ grid at Re 5e4 (section 3 and
  the fragment's comment); a table of key variables, read from
  `kinet_runs/isotropic_1024/job_62240650/Re-12p5k_grid1024_config.yaml` and its `RUN.txt`,
  `coarse_grain/job_62240650_c5ccb2/resolved_config.yaml` and `isotropic_candidates/candidates_driver.py`;
  three videos; a References section.
- **Gaps filled, each from a source opened on 2026-11-30.** (1) That decaying two-dimensional
  turbulence from a random field is a flow on which numerical methods are tested: San and Staples
  (2012), read via ar5iv (arXiv:1212.0920), Sect. 6, quoted; its volume and pages taken from spec 01,
  Sect. 8. Kochkov et al. (2021), read via ar5iv (arXiv:2102.01010), Sect. III.A.3 (the decaying
  turbulence test and the numerical diffusion of a standard method at coarse resolution); its
  journal reference taken from `docs/datasets/forced_turbulence_2d.md`, not checked here. (2) The
  coherent vortices of two-dimensional turbulence: McWilliams (1984, *J. Fluid Mech.* 146, 21–43),
  the abstract on the publisher's page only. That the flow tests the double penalty and that
  independent realisations make a metric's behaviour a property of the flow are marked on the page
  as our reasoning. Why independent realisations matter for the statistics is taken from the
  repository (recipe step 3, section 3 of this log, `TEST_DESCRIPTION.md`), not from a published
  source.
- **The videos**, all on the stored data on CFS, so none depends on a scratch file:
  1. `python -m fmeval.cards dynamics kinet_hit_re12p5k --video vorticity` wrote
     `docs/datasets/_generated/kinet_hit_re12p5k_dynamics.webm` (231 129 bytes) and its JSON: the
     default realisation `c5ccb2`, every 4th frame from 150 to 550, 101 frames at 10 per second,
     10.1 s, colour range $[-0.0202, 0.0164]$.
  2. `python -m fmeval.cards dynamics kinet_hit_re50k --video vorticity` wrote
     `kinet_hit_re50k_dynamics.webm` (241 155 bytes): realisation `cf7333`, the same frames,
     colour range $[-0.0175, 0.0239]$.
  3. `python -m fmeval.cards dynamics kinet_hit_re12p5k_candidates --video vorticity` with
     `--override 'dataset.path=<data>/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-12p5k_Ma-1en1_sim1024_candidates/c5ccb2/grid64.h5'`
     and `--override dataset.reader.cell=4.0` (`<data>` written as the `paths.data` interpolation, as
     the JSON records it) wrote `kinet_hit_re12p5k_candidates_dynamics.webm`
     (56 157 bytes): the candidate `grid64` of `c5ccb2`, read as the trajectory in place of
     `reference.h5`, in the units and on the clock of the $256^2$ grid (the `cell` option divides
     vorticity by the cell and multiplies the clock by it), frames 3 to 11 (stride 1), solver steps
     1500 to 5500, 9 frames at 1 per second, 9.0 s, colour range $[-0.0184, 0.0167]$. Without the
     overrides the configuration draws `reference.h5`, which is the realisation, not a candidate.
  `ffprobe`: VP9, yuv420p, 600 by 500 pixels for all three. Frames were extracted and looked at:
  the first and last of each realisation video, and the first and last of the candidate beside
  the realisation's at the same times. The candidate reads as the same flow with blurred filaments
  at frame 150 and with displaced vortices by frame 550, so it was kept; it is a slideshow (frames
  50 apart, a sixth to a third of a turnover time), which its caption says. No video of
  `kinet_hit_re25k` (it would look like the other two) or of the other kinds (each nearer its
  realisation than `grid64` in the median distances at frames 150 and 550, so less visibly a
  candidate).
- **Not verified:** playback in a browser; the full texts of McWilliams (1984); the journal
  reference of Kochkov et al. (2021).

## 13. Two notes corrected (2026-11-30, fix agent)

- `docs/datasets/logs/kinet_runs/README.md`, at the top of its section on decaying isotropic
  turbulence, said these datasets read the $512^2$ reruns. It now says they read the $1024^2$
  reruns of 2026-11-28 and 11-29 (its section "The 1024² isotropic realisations"), which replaced
  the $512^2$ ones.
- The `notes:` string of `configs/dataset/_isotropic_candidates.yaml` now names the OpenFOAM
  candidate (at Re 2.5e4) beside the kinet ones. No committed file quotes that string, so nothing
  was regenerated.

## 14. The solver named NeurDE, with its commit (2026-11-30, rename agent)

- **Why.** Kareem, 2026-11-30: "Make sure the simulated datasets say with what code they were generated from. For kinet, use NeurDE, I will be changing the repo name from kinet to NeurDE." The page's prose now calls the solver NeurDE. Identifiers keep `kinet`,
  because renaming them would break configurations, commands, data paths and links: configuration
  names, the readers, the converter, data paths, `kinet_runs/`, module paths such as
  `kinet/reference/...`, and anything in backticks. The repository is linked as `khegazy/kinet`,
  which GitHub redirects after a rename. `## How it was generated` says once, in the same sentence
  as every other page, that NeurDE was previously named kinet and which names keep the old one.
- **Code now stated** in `## How it was generated`, with a new `Code` row: NeurDE `origin/main` at
  `e67a1136e` with no uncommitted changes for the 18 realisations and every NeurDE rerun (all 68
  driver lines and 52 job lines of `kinet_runs/isotropic_1024/job_*/RUN.txt` give that commit); the
  archive runs whose step-0 fields start them, NeurDE `main` at `6ccfafc73` with case files
  committed later on `changes_while_running_hit` (tip `37861b9fc`); the `openfoam` candidate,
  OpenFOAM v2406 (`pisoFoam`, image `docker:opencfd/openfoam-default:2406`), reduced by NeurDE's
  coarse graining at `e67a1136e`. Sources: the run archive README, sections "Decaying isotropic
  turbulence", "The 1024² isotropic realisations" and "OpenFOAM reruns of isotropic realisations".
- **Verified:** a script compared the page before and after: every number, link and backticked
  token survives; the default test suite, `python -m fmeval.cards check --all` and
  `mkdocs build --strict` pass. No number changed.

### 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The configurations are tested on the $128^2$ analysis grid, a block mean by 2 of the stored $256^2$ grid, so the twelve stills and the two realisation videos are now drawn there (panel statistics, minimum, maximum and rms, move by up to 1.9% in velocity and 2.3% in vorticity; video colour ranges $[-0.0200, 0.0164]$ and $[-0.0176, 0.0239]$). The `grid64` candidate's video is drawn on its own $64^2$ grid, the analysis grid its evaluation sets, with `--override dataset.analysis_resolution=64` added to its command; its vorticity is now the spectral curl of its velocity, as the evaluation computes it, rather than the stored field, which differs from it by 21 to 25% rms (correlation 0.97 to 0.98, frames 3, 7 and 11, measured for this entry), so its colour range moved from $[-0.0184, 0.0167]$ to $[-0.0220, 0.0188]$. Captions updated. The candidate configurations also score a second field against a reference; no side-by-side still was drawn for them, as the brief named four configurations only.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).

### 2026-11-30: side-by-side stills of what the candidates score (scored-stills agent)

- **Why.** Kareem, 2026-11-30: the pictures on a dataset page should reflect how the dataset is used, at the resolution the metrics are tested on, with a side-by-side picture wherever a metric scores a second field against the reference. Drawn with `python -m fmeval.cards dynamics <name> --scored <channel>` (`fmeval/cards/dataset_figures.py`, `scored`), which draws, at the last tested frame and on the tested grid, the reference beside what is scored against it on one colour range, with the difference from the reference below on one signed range, and writes the numbers to a JSON beside the figure. No code changed.
- **What changed.** Three stills, one per candidate configuration, at frame 11 (the realisation's 550), vorticity, the default realisation of each: `kinet_hit_re12p5k_candidates` with `grid64` (overrides `dataset.reader.candidate=grid64.h5`, `dataset.analysis_resolution=64`, on $64^2$), `kinet_hit_re25k_candidates` with `openfoam` and `kinet_hit_re50k_candidates` with `bgk` (on the $128^2$ analysis grid). Embedded after the existing pictures of "The dynamics" with an introduction and captions. **Decision (agent):** the tool draws one candidate per configuration and writes `<name>_scored.png`, so a figure of several kinds at one Reynolds number would need new code or renamed files; one kind per Reynolds number gives three distinct, reproducible files. `grid64` was chosen as the furthest from its realisation, `openfoam` because it exists only at $2.5 \times 10^4$, `bgk` as a different collision model on the realisation's own grid. To reverse: redraw any configuration with another `dataset.reader.candidate` and update its caption. The relative distances in the captions (1.21, 1.11, 1.05, rms of the difference over rms of the realisation) are our arithmetic from the JSON, one realisation each, so they differ from the medians in the table of the candidates section.
- **Verified.** Every new still looked at; the numbers quoted in the captions read from the JSON beside each; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit message).

### 2026-11-30: the side-by-side stills call the scored field the "candidate"

- **What changed.** `fmeval/cards/dataset_figures.py` titled the second panel of each `--scored` still "prediction", although on this page what is scored is a solver run, a degraded rerun or a computed field, not the output of a model; it now says "candidate". This page's side-by-side stills were redrawn with the commands and overrides their JSON records, and any caption that quoted the old title now quotes the new one.
- **Verified.** The redrawn JSON differs from the committed one only in the panel title; every number is unchanged.

### 2026-12-01: the 13 realisations that were not rebuilt, deleted (cleanup agent)

- **Why.** Kareem, 2026-12-01: "removed old stuff if it is not being used and if it will not be
  used in the future". An audit listed the project's own files that nothing reads and nothing
  will, and the coordinating session deleted them on 2026-12-01. Kareem had decided on 2026-11-29
  not to rebuild these 13 on $1024^2$ (section 10), so no configuration reads them and none will.
  The audit's table is not committed, so this entry is the deletion record for this page.
- **Deleted from CFS**, under
  `/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/`,
  for the keys `ad4dde`, `e81d9c` (Re $1.25 \times 10^4$, folder tag `12p5k`); `004ae2`, `264498`,
  `6dd7f2`, `a9446b`, `d89acb`, `eec89d` (Re $2.5 \times 10^4$, `25k`); `32651c`, `85bd60`, `b73884`,
  `e47e04`, `f2f9a7` (Re $5 \times 10^4$, `50k`):
  - their $512^2$ realisations `sys_Re-<tag>_Ma-1en1_sim512/<key>.h5`, 13 files of 2 099 517 536
    bytes, 27 293 727 968 bytes in all; the three `_sim512/` folders are now empty;
  - their $512^2$ step-0 fields `sys_Re-<tag>_Ma-1en1_sim512_step0/<key>.h5`, 13 files of 8 402 968
    bytes, 109 238 584 bytes;
  - the converted archive copies of the same keys except `004ae2`, `sys_Re-<tag>_Ma-1en1/<key>.h5`,
    12 files of 2 099 513 720 bytes, 25 194 164 640 bytes.

  In all 38 files, 52 597 131 192 bytes. This supersedes section 10's "Files" (the 13 "stay in
  `sys_Re-<Re>_Ma-1en1_sim512/`, unread, and all 31 step-0 fields on $512^2$ stay") and its first
  open point. What stays: the $1024^2$ sets the configurations read; the $512^2$ step-0 fields of
  the 18 rebuilt keys (the OpenFOAM candidate of section 11 starts from those at Re
  $2.5 \times 10^4$); the converted copies of the 18 rebuilt keys; and `004ae2`'s converted copy,
  which `test_a_converted_rollout_matches_its_grouped_source` in `tests/test_loader_contract.py`
  reads. The original runs of all 13 remain in NeurDE's archive
  `/global/cfs/cdirs/m4790/Data/neurde/hit_scaling/`, which is not this project's (checked present
  on 2026-12-01).
- **Deleted from scratch:** `/pscratch/sd/k/khegazy/kinet_worktrees/hit_fine` (28 001 232 bytes),
  the NeurDE worktree that the runs of sections 8 and 10 and the OpenFOAM candidate's Python steps
  used. Its commit `e67a1136e` is on NeurDE's `main`, so `git worktree add <path> e67a1136e` in a
  NeurDE checkout recreates it; the archived `env.sh` files of `kinet_runs/isotropic_fine/`,
  `isotropic_1024/` and `openfoam_isotropic/` still name the old path.
- **Text changed with it:** the three configurations' comments, the page ("Its limits" under "Why
  this is the right test", "How it was generated" and "The converted subset"), the run archive
  README and step 2 of `dataset_specs/BUILD_ORDER.md`. No number of any measurement changed.
