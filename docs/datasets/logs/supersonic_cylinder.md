# Log: supersonic flow past a cylinder

This log covers [the supersonic cylinder page](../supersonic_cylinder.md). One configuration,
`kinet_supersonic_cylinder`, reads this flow (its section is the last).

## The kinet run `a92b16`

### What it is for

It is the planned test of a shock detector on a real curved front. The bow shock is normal
to the stream at the nose (Mach 1.8, a pressure ratio of 3.61) and weakens along its arc, so
the length of front that a detector flags depends on its threshold
(`dataset_specs/03_two_dimensional_shocks.md`, Sect. 4.7). Build-order step 4 asked for it to
be converted. Completing it is now build-order step 28.

### How it is treated

- **Source.** `/global/cfs/cdirs/m4790/Data/kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-1000_H-a92b16.h5`
  (12 GB), with its run configuration in `configs/a92b16.yaml` and two simulation checkpoints,
  at steps 133 and 156, beside it.
- **Solver.** kinet, compressible D2Q9 with entropic BGK collision; $\gamma = 1.4$, Prandtl
  number 0.71, Reynolds number 300, on 500 × 300 nodes. It starts from a uniform stream with
  $\rho = 1$, $T = 0.2$ and Mach 1.8.
- **Obstacle.** A cylinder of radius 20 nodes, centred at (166, 150).
- **Boundaries.** The run configuration has an inlet on the low-x face and Neumann on the
  other three faces.
- **Layout.** It is kinet's older grouped layout, as the Sod runs are: no `pressure_convention`
  and no `time_convection`; its clock is `time/time`, 1/300 per step. Pressure equals
  $\rho T$ exactly.
- **Not converted.** No configuration reads it.

### What part will be evaluated (planned for the rerun, build-order step 28)

This is a plan written before the rerun exists. The agent made it on 2026-11-26, and the
measurements after the rerun confirm or replace it.

- **What to save.** Save only the macroscopic observables: `io.record_distributions=false
  io.record_equilibria=false` (`BUILD_ORDER.md`, "How kinet runs are configured"). The stored
  file then holds density, velocity, pressure, temperature, energy and Mach number, plus the
  two stability fields kinet always writes. That is about 9 channels, or 72 bytes per node per
  saved frame: 10.8 MB per frame on 500 × 300 nodes. The converter keeps density, velocity and
  pressure, which is 4.8 MB per frame (the agent's arithmetic).
- **How often.** Save every 10th step (`io.save_every_n=10`) for the 1000 steps of step 28:
  101 frames, about 1.1 GB stored and 0.5 GB converted. The inflow moves at
  $1.8 \sqrt{1.4 \times 0.2} = 0.95$ nodes per step, so the stream crosses the cylinder's
  diameter of 40 nodes in about 42 steps. Saving every 10th step resolves that time, and
  saving every step, as the interrupted run did, multiplies the disk by ten without adding
  independent frames.
- **Which part is evaluated.** Steps 550 to 1000. The run starts from a uniform stream with
  the cylinder already in place, so a starting disturbance must leave the domain before the
  bow shock and the wake represent the flow. One pass of the stream through the 500 nodes
  takes about 525 steps, so the first 550 steps are treated as transient. This estimate is
  reasoning, not a measurement: after the rerun, measure the bow shock's stand-off distance on
  the centre line against time, and start the window where it has settled to within one node.
- **Stride.** Every 50th step to start with, which gives 10 frames. The bow shock should be
  nearly steady, so its frames will be close to duplicates, and the independent information
  comes from the unsteady wake at Reynolds number 300. The stride should then be set from the
  measured Politis–White block length of a dense run, as was done for the Sod runs
  (`logs/sod_shock_tube.md`, "What part is evaluated").
- **Length.** If the settled window turns out shorter than one wake period, or holds fewer than
  about five independent frames, run to 2000 steps rather than 1000. At 1.5e5 nodes that is
  still minutes of GPU time (not measured for this solver).

### Decisions and why

1. **The run is not converted.**
   - Made by: the agent, 2026-11-26, applying the converter's existing rule that only a
     complete rollout is converted. The coordinator's brief for step 4 also said to refuse
     what cannot be converted exactly.
   - Reason: the root attribute `kinet_rollout_status` is `interrupted`. The file holds steps
     1 to 155, and the other 845 time slots are NaN. Its metadata also disagree with each
     other: `kinet_completed_sim_steps_global` is 156 and `kinet_last_completed_step` is 23.
   - Alternative: convert the 155 stored steps. That would be exact for those frames, but it
     needs a converter option to accept an unfinished run, and it would only give the shock
     while it is still forming.
   - To reverse: add such an option to `fmeval/data/convert_kinet.py` and convert the stored
     steps.
2. **What completing it needs (build-order step 28).**
   - **A finished run.** Rerun it to step 1000, saving only the macroscopic observables
     (`BUILD_ORDER.md`, "How kinet runs are configured"), or resume it from its step-156
     checkpoint. Then convert it as the Sod runs were.
   - **An inlet boundary type.** `BOUNDARIES` in `fmeval/data/base.py` has only `periodic`
     and `neumann`. An inlet is not a zero-gradient face, so the low-x face needs a new type
     whose extension is continuous across its seam. The other three faces can be declared
     `neumann`.
   - **A cylinder mask.** The file stores no mask. Inside the cylinder the solver holds the
     fluid at rest with $\rho = 1$, so a metric would score those nodes as flow. The mask has
     to be built from the centre and radius in `configs/a92b16.yaml`, or recorded in a rerun.
   - Made by: the agent, 2026-11-26; Kareem's build order lists the same three needs at
     step 28.

### Log entries

**2026-11-26, agent (build-order step 4).**

- Inspected the file's HDF5 tree and attributes, and its run configuration.
- Ran `python -m fmeval.data.convert_kinet` on it. It was refused with "kinet_rollout_status
  is 'interrupted', not 'complete'", and nothing was written.
- Measured inside the cylinder at step 155: $\rho = 1$ and speed below $10^{-16}$.
- Wrote `docs/datasets/supersonic_cylinder.md` and its row in `docs/datasets/README.md`.
- Not verified: whether resuming from the step-156 checkpoint works with the current kinet.

**2026-11-26, agent (planned evaluation for build-order step 28).**

- Added the section "What part will be evaluated". It plans macroscopic observables only,
  saved every 10th step for 1000 steps, with steps 550 to 1000 evaluated every 50th step.
- The transient length and the stride are estimates from the flow speed. They are to be
  measured on the rerun, as described in that section.
- Nothing was run.

**2026-11-27, dataset agent (where the run's configuration is kept).**

- The configuration of the run `a92b16`, with the command that rebuilds it on the current kinet
  and why that is not an exact reproduction, is in
  `docs/datasets/logs/kinet_runs/supersonic_cylinder/` (README section "Supersonic cylinder"),
  step 31 of `dataset_specs/BUILD_ORDER.md`. The rerun of step 28 is archived in
  `supersonic_cylinder_rerun/` there; it is not converted or read yet.

**2026-11-27, dataset agent (batch 2, build-order step 28): the rerun converted, not configured.**

- **Converted.** The 2000-step rerun `cyl_m1p8_re300_T2000` (kinet `perf/cleanup` at `d1cd353b8`,
  job 62103249; record in `docs/datasets/logs/kinet_runs/supersonic_cylinder_rerun/`) by
  `python -m fmeval.data.convert_kinet /pscratch/sd/k/khegazy/kinet_datasets/supersonic_cylinder/flow_around_objects/cylinder/33f78849/tiers/full/rollout.h5 /global/cfs/cdirs/m4790/Data/kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-2000_H-33f78849.h5`
  (965 MB, 2.1 s): 201 frames (step 1 dropped, then every 10th step), density, velocity and the
  absolute pressure (`pressure_convention: absolute`); the run stores no vorticity. Every frame
  and the clock (`time_convection`, 0.0019 per step) read back equal to the source. The old
  `a92b16` file is untouched.
- **The inlet.** Measured in frames 120 and 200: every field uniform over the first 60 columns
  to $1.7 \times 10^{-13}$ (density), and over 90 columns to $1.7 \times 10^{-9}$. A `neumann`
  declaration extends the field by a mirror image, which here is the stream itself, so no inlet
  type is needed in `BOUNDARIES`. This supersedes the "inlet boundary type" need of decision 2.
- **The cylinder.** Inside it the run holds $\rho = 1$, $p = 0.2$, $|u| < 10^{-16}$ (the solid mask
  `geometry/masks/solid` of the rollout, 1257 nodes, x 146 to 186, y 130 to 170; the converter
  does not carry it). On the whole domain, `shock_mask` (the detector of `shock_set_distance`,
  default threshold) flags 229, 234 and 227 nodes in frames 120, 160, 200; 178 of them within two
  nodes of the body (90 inside), about 50 on the bow shock (x 107 to 145, y 125 to 175), one
  behind the body, none on the outer faces.
- **Stopped, as the brief says to when neither an existing selector nor an existing mask
  leaves the body out with little code.** The harness has no spatial selector or mask
  (`DatasetConfig` in `fmeval/config.py`; searched `fmeval/` for a crop, window or mask). The
  options and what each costs are on the page ("What stands in the way"): a spatial window on
  `kinet_raw` (about 10 lines; upstream of x = 146 it holds the detected shock and none of the
  body), the whole domain (no code; the body dominates the shock-set metrics), or a pipeline
  mask (largest). The choice is left to the coordinator.
- **Evaluated part, if the window is built** (proposal, not decided): frames 120 to 200, the
  settled flow; the stand-off is constant at 37 cells there (the job's
  `_scripts_batch2/cylinder_settling_T2000.txt`), so a few frames, every 40th, would suffice.

### Open points

- No configuration: the choice among the three options of the 2026-11-27 entry (a spatial
  window, the whole domain, a pipeline mask) is open.
- The rerun's start-up transient and wake period were measured only through the stand-off and one
  wake probe (`_scripts_batch2/cylinder_settling_T2000.txt`); the wake's period is not measured.
- Spectral metrics on its non-square, non-periodic grid are not run (they need a periodic
  domain); issue 046 concerns the wavenumber magnitude on non-square grids.

## `kinet_supersonic_cylinder` (the bow shock in a window upstream of the body, 2026-11-27)

### What it is for

The repository's only two-dimensional solver shock: the bow shock of a steady Mach 1.8 flow, a
real curved front for the shock detector and the shock-set metrics
(`dataset_specs/03_two_dimensional_shocks.md`, Sect. 4.7; build-order step 28). It supersedes the
open point of the batch-2 entry above: the coordinator chose option 1 of the three, a spatial
window.

### How it is treated

- **Source.** The converted rerun
  `/global/cfs/cdirs/m4790/Data/kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-2000_H-33f78849.h5`
  (batch-2 entry above; run record in `docs/datasets/logs/kinet_runs/supersonic_cylinder_rerun/`).
- **Reader.** `kinet_raw` with `include_redundant: true` (the pressure is the absolute $p = \rho T$),
  and a new option `window: [[0, 144], [6, 294]]`: cells `[start, stop)` per axis, read as the
  spatial part of every field read (the time position stays an integer); the grid's shape is
  the window's, $144 \times 288$, and its origin the window's first cell, $(0, 6)$, so a position
  keeps the run's coordinate; `run_meta.json` records the window among the reader options.
- **Fields.** Density, velocity, pressure. The run stores no vorticity.
- **Boundaries.** `neumann` on every face; the low-x face is the inlet, the other three are cuts
  (decision 2).

### What part is evaluated

- **Kept:** frames 120, 160 and 200 (steps 1200, 1600, 2000), on the native $144 \times 288$ grid.
- **Why.** The stand-off on the centre line is 37 cells from step 1200 on (the job's
  `_scripts_batch2/cylinder_settling_T2000.txt`), so frames before 120 are the start-up. The
  settled frames are not identical: measured against frame 200 in the window, the rms difference
  over the spatial standard deviation is, for pressure, 9.1e-2 at frame 120, 5.1e-2 at 140,
  2.5e-2 at 160 and 9.7e-3 at 180 (density alike, velocity a quarter of that), and the flagged
  cells move from x 108 to 110 (frame 120) to x 107 to 109 (frame 200): the shock creeps upstream
  by about one cell. So the 81 settled frames hold one state with a slow drift; three frames
  sample it, and each added frame is a near copy. A per-frame rank statistic here is a median of
  three nearly equal frames, not three independent samples.
- **Not set:** an exclusion (every default-ladder level runs, decision 3), an analysis grid (native),
  or a slow metric.
- **Measured cost** (login node, 2026-11-27, `evaluate.py`, the three frames, default ladder of 91
  levels): the 15 deterministic metrics that run here (12 need a periodic domain and are not run),
  30.9 s in the pipeline and 52.7 s wall; `persistence_distance` 41.1 s (about 11 s of metric time a
  frame). `persistence_wasserstein` not measured. Disk: the 965 MB file, of which the window reads
  28% of each frame.

### Decisions and why

1. **A window option on `kinet_raw`** (the coordinator chose it among the three options above;
   the agent built it). About 10 lines: a pair of cell bounds per axis, applied to the spatial part
   of each read, the grid's shape and origin set from it. Alternatives: the whole domain (no code;
   the shock-set metrics would mostly score the body's outline), a mask carried through the
   pipeline (a change to every metric and degradation). To reverse: remove `window` from the
   configuration (and the option, if nothing else uses it).
2. **Every face declared `neumann`, three of them cuts** (agent). A cut is not a boundary of the
   flow, and the vocabulary (`BOUNDARIES` in `fmeval/data/base.py`) has only `periodic` and
   `neumann`. At the high-x cut the mirror makes the field continuous but reflected: a degradation
   whose kernel reaches the cut mixes the field with its mirror image instead of the flow beyond,
   so within a kernel width of it a degraded field differs from the same degradation of the whole
   domain. `periodic` would join the shock layer (p up to 0.93) to the inflow (p 0.2), a jump that
   the FFT-based degradations would smear into a false shock across the seam. At the y cuts and the
   inlet the flow is uniform to 3e-5 (y faces, frames 120 to 200) and 2e-13 (inlet), so the mirror
   is the flow. The detector pads by repeating the edge value, never wrapping, so the declaration
   does not change what it flags. To reverse: a boundary type for an open face, with an extension
   continuous across its seam, would be a new `BOUNDARIES` entry.
3. **The window is $144 \times 288$, not $146 \times 300$** (agent). The first window, x below 146
   (the page's suggestion) and all of y, dropped the four default-ladder levels of factors 8 and 16
   of `coarsen`, `coarsen_bandlimited` and `subsample`, because the mirror-extended grid
   ($292 \times 600$) is not divisible by 8 along x or by 16 along y. Ending two columns earlier and
   six rows inside each y face keeps every level and moves the cuts into uniform flow (y) or two
   nodes ahead of the body (x). The flagged cells are the same in both windows.
4. **Three frames** (agent): the reason is under "What part is evaluated". To reverse: lower
   `time.reduction`.
5. **The wake is not evaluated** (follows from decision 1): it is downstream of the body. A
   dataset of the wake would need a window behind the body, where the cylinder's outline is again
   a cut, and its unsteady shedding at Re 300 would supply the independent frames this window
   lacks. Not built.
6. **Registered as evidence** with a label that says it is the bow shock of a steady flow in a
   window upstream of the body, with cuts declared Neumann (`configs/cards/default.yaml`).

### Log entries

**2026-11-27, dataset agent (build-order step 28 completed).**

- Code: `window` on `KinetRawTrajectory` (`fmeval/data/kinet_raw.py`); configuration
  `configs/dataset/kinet_supersonic_cylinder.yaml`; page sections "The window upstream of the
  body"; registration and `python -m fmeval.cards catalog`.
- Measured with `shock_mask` (the detector of `shock_set_distance`, default threshold) in the
  window at frames 100 to 200: 45 to 56 flagged cells per frame, x 107 to 111, y 125 to 175, at
  least 38 nodes from the cylinder (centre (166.5, 150.5), radius 20); none at the cut.
- Tests: `test_window_keeps_a_block_of_cells_at_the_runs_coordinates` (synthetic, non-square;
  shape, origin, values, refusals) and the `data` test
  `test_the_cylinder_window_holds_the_bow_shock_and_none_of_the_body`, both in
  `tests/test_loader_contract.py`.
- Smoke runs under `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/cylinder_smoke`
  (the deterministic panel on the three frames; `persistence_distance`).
- Not verified: what each degradation does within a kernel width of the high-x cut, compared with
  the same degradation of the whole domain (decision 2 states it, no run measures it).

**2026-11-27, dataset agent (the resolution rule and the full entropic solver: this dataset is
exempt).**

Kareem set two rules for every simulation on 2026-11-27: run fine enough that the run is stable and
its artifacts are small to negligible, and use the full entropic solver (the `entropic` stabiliser,
a Newton solve, rather than the `piecewise` lookup table). For this case he then decided, in two
sentences quoted verbatim: "For the supersonic cylinder, use the config that currently exists. You
can use the piecewise stabiliser here." and "For the supersonic cylinder, the 500×300 grid is
sufficient". **So `kinet_supersonic_cylinder` keeps the 500 × 300 run `33f78849` with the `piecewise`
stabiliser, its file, configuration, window and frames unchanged.** What was measured before the
decision is recorded here so that nobody repeats it.

*The full entropic stabiliser does not run this case.* Every run below used kinet `origin/main` at
`e67a1136e` (the 500 × 300 run used `perf/cleanup` at `d1cd353b8`), the case's settings otherwise
(Mach 1.8, Re 300, T 0.2), `collision/stabilizer@case.collision.stabilizer=entropic`, on one A100.
Each stopped with `ERROR: rollout aborted: stop_reason='solver_stopped:nonfinite_observables'`:

| Grid | Shift | Step at which values went non-finite | Job |
|---|---|---|---|
| 1000 × 600 | 0.4 (the run's value) | 31 | 62134009 |
| 1000 × 600 | 0.2 | 20 | 62134336 |
| 1000 × 600 | 0.3 | 53 | 62134336 |
| 1000 × 600 | 0.55 (kinet's shipped value) | 34 | 62134182 |
| 500 × 300 | 0.4 | 49 | 62134604 |
| 500 × 300 | 0.55 | 32 | 62134604 |

- **Why it falls back almost everywhere.** The shift is kinet's moving frame for the lattice. On it
  the product-form equilibrium is non-negative only where $|v| \le T + v^2 \le 1$ along x, with
  $v = u - s$ (kinet, `docs/notes/research/lattice_shift_dissipation.md`). Measured with the
  populations recorded: at shift 0.4 on 1000 × 600, the equilibrium `Feq` has a negative entry in
  100% of the inflow cells and in 89 to 100% of all cells over steps 1 to 600; at shift 0.55 on
  500 × 300, 98 to 99% of the fluid cells over steps 1 to 40. In such a cell the stabiliser skips
  its Newton solve and relaxes straight to `Feq`:
  `kinet/solver/lbm/collisions/entropic/numeric/stabilizer.py` lines 145 and 146,
  `failed = (F < -self.numeric.eps).any(...) | (Feq < -self.numeric.eps).any(...)`, and line 160,
  `alpha = torch.where(failed, 2.0 * tau, root.alpha)`, which `entropic.py` line 120 turns into a
  relaxation rate of 1.
- **Why it still fails where the equilibrium is positive.** At shift 0.2 on 1000 × 600 only 146
  cells beside the body had a negative entry at step 1 (0.02%), and the run stopped at step 20.
  In the cells that do take the Newton root, the root is bounded below by 1 and above only by
  population positivity: in a run saved at every step (500 × 300, shift 0.55, job 62135325) it
  reached $\alpha = 13$ at step 2 and 86 at step 4, a relaxation rate $\alpha/(2\tau)$ of up to about
  38 against 0.88 for plain BGK. kinet's own docstring (`entropic.py`, `state_equilibrium_inertia`)
  says $\alpha = 2$ at $f = f^{eq}$ holds only where $f^{eq}$ is the maximum of the entropy at the
  moments. *Inference:* the shifted product-form equilibrium is not that maximum for the entropy
  the stabiliser evaluates, so the root is unconstrained.
- **Other settings tried, before Kareem's decision ended the attempts.** Lattice temperatures that
  keep the inflow, post-shock and stagnation equilibria non-negative (`_work/positivity_windows.py`:
  shifts 0.20 to 0.77 at T 0.25, 0.33 to 0.71 at T 0.3, 0.41 to 0.67 at T 1/3, which overlap the
  stable 0.5 to 0.6; 0.64 to 0.71 at T 0.15 and 0.68 to 0.82 at T 0.2, where the cross-stream
  condition also fails in the shoulder flow), each on 500 × 300, stopped sooner: T 0.25 shift 0.5
  at step 5, T 1/3 shift 0.55 at 5, T 0.3 shift 0.52 at 6, T 0.15 shift 0.67 at 8, T 0.2 shift
  0.75 at 13, with 0.01 to 0.06% of fluid cells falling back at step 1. A ramped start is not
  available without a code change: the cylinder's initial state is always the uniform stream
  (`simulations/flow_around_objects/initialize.py`, `init_cylinder`), so an inlet ramp
  (`boundary.x.low.velocity.x`) has nothing to ramp from.
- **Cost.** `piecewise` steps 1000 × 600 at 0.024 s per step (4000 steps in 174 s of rollout, job
  62134182). The entropic stabiliser took 0.6 to 1.6 s per step on 1000 × 600 and 0.7 to 0.9 s on
  500 × 300 over the steps it ran, warm-up included, so these are not steady rates.

*How far the 500 × 300 run is from a finer one.* The same problem was run on 1000 × 600 with
`piecewise` (every length in cells doubled: radius 40, centre (333, 301); 4000 steps saved every
20th, since the step scales with the cell; Re stays 300 because kinet takes it on the diameter;
kinet run `38f0cc92`, job 62134182), coarse-grained by kinet to 500 × 300 (2 × 2 block mean,
`temporal_factor=20` with `time_method=last`, so the stored frames are the old frames' physical
times, verified on the convective clock, 0.019049 per frame), and compared with the old file at
frames 120, 160 and 200:

| Check | 500 × 300 run | 1000 × 600 run coarse-grained to 500 × 300 |
|---|---|---|
| Stand-off on the centre line | 37 cells, steady from step 1200 | 36, 36, 37 cells (74 fine cells), within one cell of final from frame 110 |
| Density jump at the nose, $\rho_2/\rho_1$ against 2.3592 | 2.334, 2.332, 2.328 (−1.1 to −1.3%) | 2.348, 2.342, 2.342 (−0.5 to −0.7%) |
| Shock width, steepest slope, stored cells | 3.91, 3.88, 3.82 | 2.73, 2.82, 2.90 |
| Shock width, 10% to 90% of the jump, stored cells | 3.2, 3.7, 2.9 | 2.7, 2.4, 2.6 |
| Overshoot behind the shock, over the jump | 0.0021 to 0.0025 | 0.0011 to 0.0015 |
| Grid-scale ripple in the shock layer, x and y, over the jump | 5.8e-5, 1.3e-4 | 5.0e-5, 1.2e-4 |
| Non-finite values, all frames | 0 | 0 |

- The ratio 2.3592 is the normal-shock relation, from conserving mass, momentum and energy across
  a stationary normal shock in a perfect gas:
  $\rho_2/\rho_1 = (\gamma+1)M^2/((\gamma-1)M^2+2) = 2.4 \times 3.24/(0.4 \times 3.24 + 2) = 2.3592$
  for $\gamma = 1.4$, $M = 1.8$. The post-shock density is the line fitted to the profile behind
  the shock (where the subsonic flow keeps compressing toward the body), evaluated at the point of
  steepest rise.
- Relative L2 difference of the two in the window, at each of the three frames: density 2.6%,
  pressure 3.7 to 3.8%, velocity 1.7% of the field's norm (7.1 to 7.3%, 6.7 to 6.8% and 7.9 to
  8.1% of its departure from the inflow), of which 97 to 99% lies in the shock band. In the smooth
  layer behind the shock (x 120 to 133, rows 135 to 165): density 0.06%, pressure 0.15%, velocity
  1.9%.
- On the 1000 × 600 grid itself the shock was 5.3 fine cells wide; block-averaged further to
  250 × 150 it was 1.6 to 1.8 cells, against 2.1 to 2.3 for the 500 × 300 run averaged the same
  way, and the smooth-layer velocity difference stayed 1.9%.
- With `piecewise`, 2000 × 1200 does not run: shift 0.4 stopped at step 80, shift 0.55 at step 5
  (also at T = 20/121).
- *Inference:* the width shrank by a factor of 0.68 when the cell was halved, so it is mostly
  numerical. One known source is the shift's interpolation viscosity, 0.12 in lattice units (kinet
  note above), about as large as the physical viscosity on 500 × 300.

*Disk.* On Kareem's instruction the fine-grid output was deleted once the checks were saved: the
1000 × 600 rollout (12.6 GB; its `.vtkhdf` is a hard link to it), its 500 × 300 coarse-graining
(3.1 GB), a scratch conversion (0.96 GB), the test rollouts of the 1000 × 600, 2000 × 1200 and
entropic attempts (6.7 GB) and the compile cache (0.38 GB). The commands in `_work/runs_*.txt` regenerate them. The scripts, the
resolved configurations and the text and JSON check outputs remain under
`/pscratch/sd/k/khegazy/kinet_datasets/supersonic_cylinder_fine/` (`_work/` and `checks/`); scratch
is purged after about eight weeks. Before the decision, the coarse-grained run was also converted
to CFS, beside the file this dataset reads:
`.../Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-1000-600_T-4000_H-38f0cc92_cg-500-300.h5` (965 MB). No
configuration read it, and the orchestrator deleted it on 2026-11-28 on Kareem's instruction
("only delete them if you made them").

### Open points

- No dynamics figure.
- `persistence_wasserstein`'s cost here is not measured.
- The wake, behind the body, is not a dataset (decision 5).

### 2026-11-30, page agent (the page brought to the dataset-page standard, with its video)

- **What changed on the page.** `docs/datasets/supersonic_cylinder.md` now opens with the five
  standard sections (`docs/recipes/add-a-dataset.md`, step 6). Existing text was moved, not
  rewritten: the sentence on the planned test of a shock detector moved from "The problem" to
  "What it tests", and "What is on disk" became a subsection of "How it was generated". A script
  compared the old and new text: every number, every backticked name and every link of the old
  page is still there. "The window upstream of the body" and "Spectral metrics" are unchanged,
  after the five. New: an explanation of a detached bow shock; "What it tests" with a
  configuration table; "Why this is the right test" with its limits; a table of the key
  variables with where each is set; GitHub links to the configuration, the solver configuration,
  `RUN.txt` and the run folders; the video; references.
- **The video.** `python -m fmeval.cards dynamics kinet_supersonic_cylinder --video pressure`
  wrote `docs/datasets/_generated/kinet_supersonic_cylinder_dynamics.webm` and its JSON: frames
  120 to 200 at a stride of 1, 81 frames at 8 per second, 10.1 s, 22 341 bytes, VP9 yuv420p,
  600 × 500, colour range 0.2 to 0.916. Pressure was chosen because the detector reads it and
  its jump (3.6) is larger than density's (2.4); density also peaks at 3.45 against the
  isothermal wall, which would squeeze the shock into the lower part of its colour range. The
  flow is steady over the window, so the caption says the video barely changes. The start-up
  before frame 120 is not drawn: the command draws only the evaluated frames, and drawing it
  would need a change to the configuration. No still figures were drawn: the three evaluated
  frames are near copies, and the video shows the same field. This closes the open point "No
  dynamics figure" above.
- **Gaps filled, and their sources** (each opened on 2026-11-30):
  - The normal-shock relations and the Rayleigh pitot formula: Ames Research Staff 1953, NACA
    Report 1135, Eqs. 93, 94, 96 and 100, pp. 618–619, read from the scanned report on NTRS
    (rendered with Ghostscript). At Mach 1.8 they give $p_2/p_1 = 3.613$,
    $\rho_2/\rho_1 = 2.3592$, $M_2 = 0.617$ and $p_{t_2}/p_1 = 4.670$, so $p_{t_2} = 0.934$.
  - Billig's stand-off and vertex-curvature correlation for a cylinder: Roohi 2026,
    arXiv:2609.17593, Sect. 5.10.3, Eq. 8, which also reports an Euler solution at Mach 2.7
    reading its stand-off 7.7 to 12.3% above Billig's, and says agreement with Billig "checks
    the Euler solution and the detector together". Billig 1967 itself was not opened (AIAA
    paywall). The constant 4.67 is checked twice: Roohi's Billig value at Mach 2.7,
    $\Delta/D = 0.36624$, and Cengizci and Uğur 2026 (arXiv:2608.14883, Table 1), $\Delta/R = 1.241$
    at Mach 2, both follow from Eq. 8 with 4.67. Huang et al. 2026 (arXiv:2604.00953, Eq. 4)
    print 4.76, which neither value fits; it is not cited.
  - Stand-off against Mach number as a kinetic solver's validation on a 2D cylinder:
    Bhadauria and Karlin 2023, arXiv:2306.03821, Sect. V.C, Fig. 7 (read via ar5iv).
- **Measured for the page** (scratch script `/pscratch/sd/k/khegazy/tmp_dataset_pages/cyl_work/arc.py`
  through the configuration's reader, and the converted file read directly):
  - The pressure at the last fluid node ahead of the nose, (145, 150): 0.9265, 0.9257 and
    0.9253 at frames 120, 160 and 200, 0.8 to 0.9% below the pitot value 0.934.
  - The largest two-cell pressure ratio per row (the detector's ratio, both axes), frames 120 and
    200: 1.830 and 1.882 on the centre line (y 150), 1.781 and 1.791 at y 180, 1.713 and 1.706
    at y 190, 1.48 at y 250, against $R = 1.805$. The pressure six cells behind the front, over
    the inflow: 3.735 and 3.708 at y 150, 3.388 and 3.395 at y 190, 2.703 and 2.744 at y 250.
    Cells at or above 1.805: 51 and 49, y 125 to 175, as the page's 45 to 56.
  - *Inference:* the flagged set ends where the front, spread over three to four cells, stops
    giving a two-cell ratio of 1.805, not where the shock weakens to a normal Mach number of 1.3
    (spec 03, constraint 2 rather than constraint 3). Spec 03, Sect. 4.7, expected the flagged
    set to be an arc truncated where the shock weakens toward the threshold, and the build
    order's "a real curved front" follows it; on this run the flagged set is a short, nearly
    straight segment. The page states this under "Its limits".
  - Billig's correlation at Mach 1.8 gives a stand-off of 32.6 cells for $R = 20$; the run's
    37 cells is 13% larger, and the 1000 × 600 run's 36 to 37 cells shows it is not the grid.
    The cause is not established.
- **Found doubtful, not changed on the page.** The first entry of the section above
  (2026-11-27) and build-order step 28 call this "the repository's only two-dimensional solver
  shock"; the double Mach reflection (`kinet_double_mach_reflection`) is now a second one, with
  moving shocks. The page does not repeat the claim; it says this front is the one that stands
  still compared with the double Mach reflection.
- **Not verified.** The suite and the site build were run on the final text (the commit
  message records the counts). The causes of the 13% stand-off excess and of the 0.8 to 0.9%
  pitot deficit were not investigated. What a degradation of the candidate does to a reference
  set with a margin of 1.4 to 4.3% (the empty-set conventions of issues 102 and 120) is reasoning,
  not measured on the ladder.

### 2026-11-30: build-order wording and the video's record (fix agent)

- **Corrected:** `dataset_specs/BUILD_ORDER.md`, step 28, called this run "the only
  two-dimensional solver shock on disk". It now says it was the only one when the step was
  planned, and that step 18 has since added the oblique Riemann runs and
  `kinet_double_mach_reflection`. The same phrase in this log's entry of 2026-11-27 stays.
- **Regenerated:** `python -m fmeval.cards dynamics kinet_supersonic_cylinder --video pressure`,
  the caption's command, so the video's JSON records its (empty) `overrides`, which the video
  command did not record when it was first drawn. The new video is byte-identical to the old
  (22 341 bytes), and the JSON differs only by `"overrides": []`.

### 2026-11-30: the axis offset recorded as an issue (fix agent)

- The video's $y$ axis counts the window's rows from 0 rather than from 6, as its caption says.
  The cause, the shared field drawing ignoring the grid's origin, and what fixing it requires are
  now issue 153; the drawing code and the video are unchanged.

### 2026-11-30: the solver named NeurDE, with its commit (rename agent)

- **Why.** Kareem, 2026-11-30: "Make sure the simulated datasets say with what code they were generated from. For kinet, use NeurDE, I will be changing the repo name from kinet to NeurDE." The page's prose now calls the solver NeurDE. Identifiers keep `kinet`,
  because renaming them would break configurations, commands, data paths and links: configuration
  names, the readers, the converter, data paths, `kinet_runs/`, module paths such as
  `kinet/reference/...`, and anything in backticks. The repository is linked as `khegazy/kinet`,
  which GitHub redirects after a rename. `## How it was generated` says once, in the same sentence
  as every other page, that NeurDE was previously named kinet and which names keep the old one.
- **Code now stated** in `## How it was generated`, with a new `Code` row: NeurDE `perf/cleanup` at
  `d1cd353b8`; whether the tree had uncommitted changes is not recorded
  (`kinet_runs/supersonic_cylinder_rerun/cyl_m1p8_re300_T2000/RUN.txt`; the run archive README,
  "Runs of the second batch"). The unfinished first run `a92b16` is now described as made by an
  older NeurDE whose commit is not recorded (README, "Supersonic cylinder").
- **Verified:** a script compared the page before and after: every number, link and backticked
  token survives; the default test suite, `python -m fmeval.cards check --all` and
  `mkdocs build --strict` pass. No number changed.

### 2026-11-30: why the bow shock is too thick for the detector, and what thins it (cylinder-shock agent, exploration)

Kareem's ruling, verbatim: "This is a simulation/dataset problem. The dataset needs to have the
correct behavior so that the metrics can be properly judged. Launch an agent to explore how to fix
this. It's possible that the Levermore calculation of feq is needed (double check this). If needed,
you can run the simulation at a finer resolution." This entry records exploration in debug-queue
runs only. The configuration, the file it reads and the page are unchanged until he confirms a
plan. Every run's command and configuration is in `kinet_runs/supersonic_cylinder_shock/` (README
section "The supersonic cylinder's bow shock"), the measurement scripts in its `_scripts/`, and
their outputs and one table of every run in its `checks/` (`summary_table.md`).

**The page's numbers reproduce.** `_scripts/bow_shock_check.py` on the stored file, frames 120 and
200: the largest two-neighbour pressure ratio at the front is 1.830 and 1.882 on the centre row,
1.781 and 1.791 thirty rows off it, 1.713 and 1.706 forty rows off it, 1.48 a hundred rows off it;
51 and 49 cells are flagged. The same configuration rerun on kinet `origin/main` (`e67a1136e`) gives
the same numbers to every printed digit.

**The front is strong across the whole window.** The normal Mach number from the front's local
angle, M_n = M_1 sin(beta) with sin(beta) = 1/sqrt(1 + (dx_s/dy)^2), where x_s(y) is the front's
position: the oblique-shock pressure ratio is the normal-shock ratio at M_1 sin(beta) (NASA Glenn
Research Center, "Oblique Shock Waves", N. Hall ed.). It falls from 1.80 on the axis to 1.59 a
hundred rows off it and 1.51 at the domain's edge. The M_n inverted from the pressure just behind the
front agrees with it to within 0.02. Inside the window (x < 144, which the front leaves about 110
rows off the axis) M_n is at least 1.57, a full pressure jump of at least 2.7. The stored flagged
set ends 18 to 20 rows off the axis, where M_n is still 1.78. M_n = 1.3 is not reached anywhere in
the 500 × 300 domain, so this window cannot test where the flagged set ends at the threshold. On
this window, "flag the bow shock wherever M_n >= 1.3" means "flag all of it".

**Why the front is 4 cells wide (measured cause).**

- *Physical thickness.* The steady one-dimensional Navier–Stokes shock at the run's viscosity
  (mu = rho U D / Re = 0.127, constant, Prandtl number 0.71, gamma 1.4, Mach 1.8), integrated from
  Johnson (2014), J. Fluid Mech. 745, R1, arXiv:1403.6754, Eqs. (2.1)–(2.2)
  (`_scripts/ns_shock_thickness.py`), has a maximum-slope pressure thickness of 0.70 cells with a
  longitudinal viscosity of mu (two dimensions, no bulk viscosity) and 0.87 cells with Johnson's
  4 mu / 3. The thickness scales with mu, through Johnson's length scale L_mu = 4 mu_0 / (3 m_0).
  The kinet model's own bulk viscosity was not established, hence the bracket. The measured width
  is 4.0 cells, so about four fifths of it is numerical. Re 300 is not the obstacle: its physical
  front is under one stored cell.
- *The `piecewise` stabiliser.* From the 500 × 300 rollout's own `momentum_time_scale` and
  `stability_scale` at step 2000, the stabiliser engages over the five cells of the front and raises
  the effective viscosity there from 0.127 to between 0.14 and 0.27, up to 2.2 times the physical
  value. Switching it off (scales 2, 2, 2, last tolerance 1e30, so alpha = 2 everywhere: plain BGK)
  on the same grid and Reynolds number runs to completion and narrows the front from 4.0 to 2.95
  cells, and moves the nose pressure from 0.991 to 0.998 of the pitot value.
- *The lattice shift's interpolation.* It adds a diffusion of 0.12 cells²/step along x
  (kinet `docs/notes/research/lattice_shift_dissipation.md`), about the physical viscosity. It
  cannot be removed: an integer shift of 1 (no interpolation) stops at step 2, as that note's cubic
  and integer trials did.
- *The grid.* The two numerical parts are fixed per lattice cell, so each halving of the cell halves
  them in stored cells.

**The Levermore equilibrium.** In kinet it is the maximum-entropy closure
f_eq = w exp(lambda · basis), with the multipliers lambda found by a Newton solve so that the
equilibrium reproduces chosen moments (`kinet/equilibrium_closures/numeric/maxent.py`). The
compressible version, `levermore`, is the equilibrium of the energy population G, fixing its sum
2 rho E and its flux 2 rho H u (`levermore.py`, after Saadat, Bösch and Karlin 2019, Eqs. 11–12).
The mass population F of the compressible LBM accepts only the product-form `extended` closure
(`kinet/physics/compressible_fluids/physics.py`, `numeric_closures=frozenset({"extended"})`).
Its comment says that `levermore_isothermal` carries the lattice's temperature, not the gas's,
"33 % off at T = 0.25". **The cylinder run already uses Levermore for G** (`resolved_config.yaml`
of the 500 × 300 run, `simulate_equilibrium_closure.G.type: levermore`), as the NeurDE paper does
for this case (Lara Benitez et al. 2025, arXiv:2501.06933 v1, Sect. 5.2, Eq. 27 for g and the
extended equilibrium, Eq. 28, for f; Sect. 5.4: "The reference simulation corresponds to
Levermore's moment system closure for the g_i^eq"). The paper also says Newton's method on both
populations is impractical. Run evidence: replacing it by the `extended` G on the same 500 × 300
case stops non-finite at step 51 (`n500_re300_Gext`). kinet's compressible notes describe an
unstable band of the default energy closure at low viscosity
(`docs/kinetic-theory/compressible.qmd`, "the band grows by up to 1.2 per step"). So Levermore is
needed for this case to run at all, and it is already in use in the thick-front run. It is not
what sets the width, and a Levermore F does not exist in kinet's compressible LBM. Levermore
(1996), J. Stat. Phys. 83, 1021–1065, doi:10.1007/BF02179552, was read only as its abstract on
OSTI (record 476038); the full text is behind a paywall.

**Finer grids do not start.** Every impulsive start (a uniform Mach 1.8 stream meeting the body at
once) tried above Re 300 on 1000 × 600 (Re 450, 600 and 1200), and every one on 1500 × 900 (Re 600
and 900) and 2000 × 1200 (Re 600 and 1200; Re 300 in the 2026-11-27 entry), stops non-finite within
54 to 93 steps, with the stabiliser or without it.
This includes 2000 × 1200 at Re 600, whose lattice relaxation time equals that of the stable 1000 ×
600 Re 300 run. A run saving every 4 steps (`diag_n2000_re1200_bgk`) shows the cause. By step 40
the density behind the body falls to 0.06; by step 52 the temperature 12 cells above the front
shoulder falls to 0.029. The start-up leaves a near-vacuum and a cold layer that the shifted lattice
cannot hold, and they are larger on a larger body. The settled flow of the same problem stays above
density 0.29 and temperature 0.17 (500 × 300 and 1000 × 600 Re 300 runs). Two runs on 500 × 300 at
lower viscosity complete but carry a grid-scale oscillation in the shock layer of 6 to 12 % of the
jump, against 2e-4 in every clean run: Re 1200 with the stabiliser, and Re 600 without it. Those
two runs are rejected. Their larger ratios are partly that oscillation.

**What fixes it: start the fine run from a settled coarse frame.** A new case in my kinet worktree
(`/pscratch/sd/k/khegazy/kinet_worktrees/cylinder_shock`, branch `cylinder_shock`, commit
`335bda516`; the patch is `_scripts/kinet_cylinder_from_frame.patch`) is `cylinder_from_frame`.
Its initializer paints density, velocity and temperature from a stored frame of a coarser
`cylinder` run, interpolated bilinearly by fraction of the box, with the body's solid cells at rest
as `init_cylinder` sets them. The standard `simulate` app runs it, so the saving, identity key and
checkpoints are unchanged. Every such run completed, with plain BGK and the shift of 0.4. kinet's
`coarse_grain` of one of them equals the block mean to 0 (`checks/coarse_grain_vs_block_mean.txt`).
Measured on the stored 500 × 300 grid at the run's last saved frame:

| Run | Width (cells) | Ratio, axis | Ratio, 100 rows off | Ratio where the front leaves the window (110 rows off, M_n 1.58, full jump 2.75) | Flagged in the window | Stand-off | Nose / pitot | Shock-layer ripple |
|---|---|---|---|---|---|---|---|---|
| Stored (500 × 300, Re 300, `piecewise`) | 4.00 | 1.88 | 1.48 | 1.46 | 49 | 38.0 | 0.991 | 2.2e-4 |
| 500 × 300, Re 300, BGK | 2.94 | 2.20 | 1.63 | – | 227 | 37.5 | 0.998 | 2.0e-4 |
| 1000 × 600, Re 300, BGK, impulsive | 2.52 | 2.48 | 1.86 | 1.78 | 348 | 36.9 | 0.995 | 1.9e-4 |
| 1000 × 600, Re 600, BGK, from frame | 1.80 | 3.05 | 2.18 | 2.05 | 428 | 36.6 | 0.993 | 1.9e-4 |
| 1500 × 900, Re 900, BGK, from frame | 1.49 | 2.97 | 2.37 | 2.44 | 430 | 36.4 | 0.995 | 1.9e-4 |
| 2000 × 1200, Re 600, BGK, from frame | 1.50 | 3.06 | 2.28 | 2.24 | 424 | 36.5 | 0.996 | 1.9e-4 |
| 2000 × 1200, Re 1200, BGK, from frame | 1.67 | 3.48 | 2.64 | 2.54 | 432 | 36.2 | 0.995 | 1.9e-4 |

The ratios are the threshold 1.805 exceeded by 14 % (1000 × 600) to 41 % (2000 × 1200, Re 1200) at
the weakest point of the front in the window, and by 65 to 93 % on the axis. In each from-frame run
the flagged set runs along the whole front, to the domain's edge 150 rows off the axis. The width is
the maximum-slope thickness of pressure on the axis; it moves by up to 0.2 cells between frames as
the front's position within a block changes. The window's drift against the last frame falls by
about half every 200 stored steps (`checks/settling_window_drift.txt`). The stand-off of every
run is 36.2 to 38.0 cells, 11 to 17 % above Billig's 32.6, so that excess does not depend on the
grid or the width.

**Deleted** (only output of these runs, on scratch, 2026-11-30): the rollouts of every run except
the two used as starting frames, `n1000_re300_bgk` (1345 MB) and `n500_re300_bgk` (336 MB). Sizes
in MB: `diag_n2000_re1200_bgk` 3629, `ff_n1000_re600_bgk` 1276, `ff_n1500_re900_bgk` 1901,
`ff_n2000_re1200_bgk` 2881, `ff_n2000_re600_bgk` 2881, `n2000_re300_bgk` 1716, `n500_re300_s0p4`
3145, `n500_re1200` 336, `n500_re600` 336, `n500_re600_bgk` 336, `n1000_re600_bgk` 492,
`n2000_re1200`, `n2000_re600_bgk`, `n2000_re600_pw` 385 each, `n1500_re600_bgk`,
`n1500_re900_bgk` 217 each, `n500_re1200_bgk` 123, `n1000_re1200`, `n1000_re450_bgk`,
`n1000_re600` 97 each, `n500_re2400`, `n500_re300_Gext`, `n500_re300_s1` 24 each, and
`ff_n1000_re900_bgk` 492 (stopped by the walltime guard at step 2, so it has no result); about
21 GB in all. The last frame of each from-frame candidate and of `n1000_re300_bgk`, block-averaged to
500 × 300, is kept in `/pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock/kept_stored_grid/`
(five files of about 5 MB each).

**The double Mach reflection, diagnostic only** (`kinet_double_mach_reflection` unchanged;
`checks/dmr_detector.txt`). In the window, `shock_mask` flags 526, 663 and 806 cells at t = 0.071,
0.137 and 0.2: the incident shock, the Mach stem and the reflected shock's long arc. Every one of
the 216 columns from x = 0.3 to 2.1 is flagged on that arc, with two-neighbour ratios of 2.27 to
3.32, against a full jump of 2.46 at x = 1.5 (ratio there 2.31). Two fronts are not flagged, and both
are weaker than the threshold. First, the reflected shock between the two triple points (x 2.3 to
2.7): ratio 1.64 to 1.76, full jump 1.64 to 1.70. Second, the secondary front below the kink
(y = 0.28, x = 2.30): ratio 1.26, full jump 1.41. So on this dataset the 4 × 4 block mean already
puts nearly the full jump into two cells, and what is unflagged is unflagged because it is below
Mach 1.3, not because it is smeared.

**Cost.** Six debug jobs on one GPU node each, 98 node-minutes in all (1.64 node-hours; two of the
jobs were cancelled after 2 and 4 minutes). About 9 to 11 minutes of each job went to compiling,
with four runs compiling at once.

**Not verified.** That BGK without the stabiliser stays stable over a full 8000-step fine run (the
longest from-frame run was 4000 fine steps); the step rate of a 2000 × 1200 run alone on a GPU (125
ms/step was measured with four runs sharing the node); a from-frame 2000 × 1200 run at Re 300; the
kinet model's bulk viscosity; any metric on the candidates (no `evaluate.py` was run).

### 2026-12-01: the production run on 2000 × 1200 at Re 1200, and the switch to it (cylinder-production agent)

Kareem's decision, verbatim: "Run the cylinder production run under your recommended: 2000×1200,
Re 1200, no stabiliser, started from a settled run". A taller domain: "not now". This entry
supersedes, for `kinet_supersonic_cylinder`, the source, the numbers under "What part is evaluated"
and the decision that the dataset stays on the 500 × 300 run (entry of 2026-11-27, "the resolution
rule and the full entropic solver"). The window, the boundaries and the evaluated frames are
unchanged. Every run's record is in `kinet_runs/supersonic_cylinder_shock/` (README section "The
production run of `kinet_supersonic_cylinder`").

**NeurDE.** The exploration's patch, reviewed and committed in a fresh clone,
`/pscratch/sd/k/khegazy/kinet_worktrees/cylinder_from_frame`, branch `datasets/cylinder-from-frame`,
commit `a3b672ba8` on `origin/main` `e67a1136e`; not pushed. Changes from the patch:

- The frame is read with `GroupedRolloutReader` at slot `step - 1`, as the porosity case reads its
  trajectory, rather than by h5py paths and a match on `time/time` (which is the step only at a
  temporal resolution of 1). A step the source did not record is refused by its recorded slots.
  On the source `n1000_re300_bgk` the arrays read at step 4000 equal the patch's bitwise.
- New refusal: a source whose box has another aspect ratio than the run's grid.
- `source` is a `Path`, `step` at least 1; the docstring says that fluid cells beside the body
  interpolate between the source's fluid and its solid cells, and that one process paints the
  whole grid.
- The case file states `step: 1000` (the last step of a default `cylinder` run; the source stays
  `???`), because `tests/simulations/test_case_hooks.py` validates every case's block as written and
  `???` is not an integer. Its comment's "non-finite by step 56 to 93" is now "after 54 to 93
  steps", as the archived runs record (`diag_n2000_re1200_bgk` stopped after 54).
- Test `tests/simulations/test_cylinder_from_frame.py` (new): a synthetic grouped rollout of a field
  linear in the box fraction, 16 × 8 painted onto 32 × 16, exact to 1e-12, the body at rest at the
  reference state, a decoy frame at another step (a mutation reading the wrong slot fails it), two
  steps taken, and the two refusals. `test_case_smokes.py` lists the case in a new `_FRAME_FILES`,
  skipped only by the two-step test. Run on CPU, 592 passed: `test_cylinder_from_frame.py`,
  `test_case_smokes.py`, `test_case_hooks.py`, `test_obstacle_initial_velocity.py`,
  `test_cylinder_plugins.py`, `test_porosity_packed_channel.py` (all under `tests/simulations/`),
  `tests/initialization/test_loader.py`, `tests/config/common/test_boundary_conditions.py`,
  `tests/runtime/hydra/test_mixture.py`, `tests/training/test_per_dataset.py`; `ruff check` and
  `ruff format --check` clean. NeurDE's whole suite was not run.

**Environment.** The `.venv` of `/global/u2/k/khegazy/projects/pde/kinet` that `env.sh` named is
gone (that checkout was replaced on 2026-11-30); the runs used the `.venv` of
`/global/u2/k/khegazy/projects/pde/kinet_clean_attempt` read only, with the same torch
(`2.15.0+cu132`), triton and h5py versions, and the clone first on `PYTHONPATH`.

**Runs.**

1. *Coarse source.* The exploration's `n1000_re300_bgk` (1000 × 600, Re 300, plain BGK, identity key
   `0f87a141`) is complete (`kinet_rollout_status complete`, last step 4000), written at 11:30 on
   2026-11-30 before the exploration's from-frame runs started at 12:08, so its step 4000 is the
   frame they used. Reused, not rerun.
2. *Start check*, job 62346952 (debug queue, 4 min 57 s): the production configuration for 300 steps.
   The logged minimum and maximum of density, velocity, specific energy, temperature and pressure
   at steps 100, 200 and 300 equal those of the exploration's `ff_n2000_re1200_bgk` to every printed
   digit; 47.8 ms per step alone on the node, so 8000 steps project to about 6.5 minutes.
3. *Production*, job 62348087 (debug queue; the same job on the regular queue, 62347215, was
   cancelled while pending): 8000 steps in 579 s of rollout (606.8 s with start-up, 165 s of it the
   compile), 50 ms per step, `stop_reason=completed`; then `coarse_grain` to 500 × 300, 152 s. The
   job took 13 min 0 s of one GPU node. **Cost: 0.22 node-hours for the run, 0.30 with the start
   check**, against the exploration's estimate of about 1 node-hour.
4. *Conversion* (login node): `python -m fmeval.data.convert_kinet` of the coarse-grained rollout to
   `/global/cfs/cdirs/m4790/Data/kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-12e2/D2Q9_shape-2000-1200_T-8000_H-eb9af790_cg-500-300.h5`,
   964 880 472 bytes, md5 `3a341379cbaa011649e069d8c20b3bd6`; 201 frames: the painted start and one
   frame per 40 fine steps, the clock NeurDE's convective time from 0 at the painted frame, 0.019049
   per frame as on the earlier file. Its `time_index` counts frames (0 to 200), not run steps,
   because `coarse_grain` writes one slot per coarse frame.

**Checks** (outputs under `kinet_runs/supersonic_cylinder_shock/checks/prod_*`):

- *Stability over the whole 8000 steps.* No non-finite value of density, velocity, temperature or
  pressure in any of the 201 recorded fine frames (steps 1, 40, ..., 8000); density 0.287 to 4.527
  and temperature 0.145 to 0.328 over them. The lowest values are at step 200, early in the
  relaxation from the painted frame; at step 8000 density is 0.346 to 4.475 and temperature 0.160 to
  0.328. The converted file has no non-finite value either.
- *Reproduction.* Frame 100 (fine step 4000) equals the exploration's kept frame of the same
  configuration at step 4000 to 5.5e-6 of the largest value (pressure; density 3.9e-6, velocity
  3.0e-6), not bitwise.
- *Detector* (`shock_mask`, threshold 1.805, unchanged) on the dataset's window at frames 120, 160,
  200: 424, 426 and 428 cells, from x 109 on the centre line to the window's cut at x 143, rows 42 to
  258 (every row the front crosses inside the window), symmetric about row 150, at least 36 nodes
  from the cylinder's outline. The largest two-neighbour ratio per row (`bow_shock_check.py`, frames
  120 / 160 / 200): 3.49 / 3.51 / 3.51 on the centre row, 3.33 / 3.34 / 3.35 30 rows off, 3.02 /
  3.01 / 3.00 60 rows off, 2.65 / 2.66 / 2.66 100 rows off, and its smallest along the front inside
  the window 2.35 / 2.35 / 2.37 near row 45, 105 rows off the axis: the threshold exceeded by 30% at
  the weakest point and 94% on the axis (the exploration's 4000-step run: 3.48 on the axis, 2.54 at
  the window's edge by its definition, 432 cells). The flagged set does not end inside the window:
  the normal Mach number from the front's angle is 1.80 on the axis, 1.585 where the front leaves
  the window (row 43) and at least 1.51 across the domain; where the flagged set ends is the cut.
  On the whole domain the detector flags 698 to 699 nodes, 131 of them within two nodes of the body
  (74 inside it). `bow_shock_check.py` counts 426, 428 and 430 cells in the window because it
  applies the detector to the whole domain; reading the window alone pads at the cut and flags two
  fewer.
- *Width.* The maximum-slope thickness of pressure on the centre row is 1.72, 1.77 and 1.79 stored
  cells (frames 120, 160, 200; 1.67 at frame 100, the exploration's 1.67), and of density 1.69 to
  1.76 (10 to 90%: 1.59). On the 2000 × 1200 grid itself, rows 601 and 602 at steps 4800, 6400 and
  8000: 3.19, 3.12 and 3.09 fine cells. The lattice viscosity is the one of the 500 × 300 Re 300
  run (0.952 × 160 / 1200 = 0.127, against 0.952 × 40 / 300), so the Navier–Stokes thickness the
  exploration integrated, 0.70 to 0.87 cells of that run, is 0.70 to 0.87 fine cells here (our
  arithmetic): the front is still about four times the physical thickness on its own grid.
- *Stand-off and nose.* Stand-off 36.16, 36.14 and 36.12 cells, 11% above Billig's 32.6 (the
  exploration's runs: 36.2 to 38.0). Pressure at the last fluid node ahead of the nose, (145, 150):
  0.9297 at all three frames, 0.9955 of the pitot value 0.934. Density jump at the nose by the
  2026-11-27 method (`_scripts/cylinder_refinement_check.py`): 2.3509, 2.3512 and 2.3506 against
  2.3592, 0.34 to 0.36% low (the earlier file, rerun with it: 2.334, 2.332, 2.328). Overshoot behind
  the shock 3e-4 to 6e-4 of the jump (earlier 2.1e-3 to 2.4e-3); grid-scale ripple in the shock
  layer 4e-5 to 5e-5 (x) and 1.1e-4 (y) of the jump.
- *Drift between evaluated frames, and the coarse source's effect.* Against frame 200 in the
  window, the rms difference over the spatial standard deviation, pressure (density alike, velocity
  a quarter of it): 1.2e-1 at frame 0 (the painted Re 300 frame), 4.0e-2 at 50, 1.1e-2 at 100,
  6.6e-3 at 120, 3.6e-3 at 140, 1.8e-3 at 160, 7.0e-4 at 180; it falls 0.7- to 0.8-fold every 10
  frames (400 fine steps) over 100 to 160, about the halving every 20 frames the exploration found. So the evaluated frames hold one
  state with a decaying drift of under 1%, against 9% and 2.5% (frames 120 and 160) on the earlier
  run. *Inference:* if the decay stays geometric, frame 200 is within about 1e-3 of the run's own
  steady state; not measured.
- *Faces.* The first 60 columns equal the inflow to 5e-7 and the window's rows 6 and 293 to 3e-6
  (frames 120 to 200), against 2e-13 and 3e-5 on the earlier run.
- *Against the earlier file*, in the window: relative L2 difference 6 to 10% in pressure, 4 to 7% in
  density, 3 to 4% in velocity (11 to 21% of each field's departure from the inflow), 97.7 to 99.6%
  of it in the shock band, growing from frame 120 to 200 as the earlier run's shock crept upstream.

**Decisions** (agent).

1. *Window and frames kept.* The flagged set is now the whole front in the window, and the window
   still keeps the body out (36 nodes from it at the nearest). Frames 120, 160 and 200 are past the
   relaxation from the painted frame to within 0.7%, so no reason to move them.
2. *The file's folder.* The new file is in `Pr-71en2_vuy-1.4_Re-12e2/`, a sibling of the earlier
   file's `Pr-71en2_vuy-1.4_Re-3e2/`, because the folder names the Reynolds number (as
   `Re-375e2` does elsewhere under `kinet/`); a Re 1200 file in the Re 300 folder would mislabel
   it. The coordinator had asked for it "beside the current file"; to reverse, move the file and
   change `path` in the configuration. The earlier file is unchanged and no configuration reads it.
3. *Nothing extra kept for the video.* The converted file holds every coarse-grained frame, one per
   40 fine steps, on the tested grid, so the video and stills are drawn from it with no override.

**Repository changes.** `configs/dataset/kinet_supersonic_cylinder.yaml` (the file, Reynolds number
1200 in `complexity.params`, the comments and notes); the `data` test
`test_the_cylinder_window_holds_the_bow_shock_and_none_of_the_body` (410 to 440 cells, x from at
least 105 to 143, rows reaching 45 and 255, symmetric, 30 nodes from the body); the page (the
tests, the right-test numbers, the limits, the generation section, the dynamics with a new video
and the pressure and density stills, the window section); `dataset_specs/BUILD_ORDER.md` step 28;
`judgements/021` (the cylinder is still left out of that rule, now with the owner's new grid); the
run archive. `configs/cards/default.yaml` describes the dataset without the run's numbers and is
unchanged. No metric card states the old run's numbers in its own text. Metric cards are not
regenerated (build-order step 30, deferred), so their generated results still come from the
earlier file.

**Deleted** (output of my own runs only, scratch, 2026-12-01): the fine rollout of `eb9af790`,
50 305 349 901 bytes (its `.vtkhdf` is a hard link to it); its coarse-grained rollout,
3 130 325 756 bytes; the start check's rollout `aaafcfa0`, 1 132 955 629 bytes (a hard link alike).
Their `config.yaml` and manifests, and the job folders under `_work/`, remain (under 1 MB).

**Not verified.** NeurDE's whole test suite; the from-frame initializer on a decomposed (several
process) run; that frame 200 is the run's steady state (the drift is still decaying); the cause of
the 11% stand-off excess; any metric on the new file (no `evaluate.py` was run, so the cost of the
panel on it is the earlier file's, not measured); what each degradation does near the cut where the
flagged set now meets it.

### 2026-12-01: the superseded Re 300 file and old scratch output deleted (cleanup agent)

- **Why.** Kareem, 2026-12-01: "removed old stuff if it is not being used and if it will not be
  used in the future". An audit listed the project's own files that nothing reads and nothing
  will, and the coordinating session deleted them on 2026-12-01. The audit's table is not
  committed, so this entry is the deletion record for this page: every path below with its size
  in bytes.
- **Deleted from CFS:**
  `/global/cfs/cdirs/m4790/Data/kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-2000_H-33f78849.h5`
  (964 880 472 bytes), the 500 × 300 Re 300 file the dataset read until the production run
  superseded it earlier that day. This supersedes the previous entry's "The earlier file is
  unchanged and no configuration reads it". Its record, `kinet_runs/supersonic_cylinder_rerun/cyl_m1p8_re300_T2000/`,
  and the conversion command of the entry of 2026-11-27 regenerate it. The folder's older,
  unfinished `D2Q9_shape-500-300_T-1000_H-a92b16.h5` and `latest.h5` stay. The cards' results
  computed on the deleted file, and the `stored_33f78849` rows of
  `kinet_runs/supersonic_cylinder_shock/checks/summary_table.md`, stay as measured.
- **Deleted from scratch** (a folder's size counts a hard-linked `rollout.h5` and
  `rollout.vtkhdf` pair twice):
  - `/pscratch/sd/k/khegazy/kinet_datasets/supersonic_cylinder` (9 457 607 220 bytes): the
    rollouts of the 2026-11-27 reruns, `33f78849` (2000 steps) and `0c3cc349` (1000 steps);
  - `/pscratch/sd/k/khegazy/kinet_datasets/supersonic_cylinder_test` (1 344 454 705 bytes): the
    two 200-step tests of the lattice shift;
  - `/pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock/_work/cftest` (691 372 783 bytes): a
    test rollout of the bow-shock exploration;
  - `/pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock/_cache` (486 224 088 bytes): the
    exploration's compile cache, which a run rebuilds;
  - `/pscratch/sd/k/khegazy/kinet_worktrees/cylinder_fine` (28 001 237 bytes): the NeurDE
    worktree of the 1000 × 600 refinement runs of 2026-11-27, which the scripts under
    `/pscratch/sd/k/khegazy/kinet_datasets/supersonic_cylinder_fine/_work/` name. Its commit
    `e67a1136e` is on NeurDE's `main`, so `git worktree add <path> e67a1136e` in a NeurDE
    checkout recreates it.
- **Kept:** the two source rollouts of the exploration under `cylinder_shock/runs/`, its
  `kept_stored_grid/` frames, and `supersonic_cylinder_fine/`.
- **Text changed with it:** the page's "What is on disk", the run archive README and step 28 of
  `dataset_specs/BUILD_ORDER.md`. No configuration read any deleted file, and no number of any
  measurement changed.
