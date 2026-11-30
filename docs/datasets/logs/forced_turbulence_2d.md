# Log: forced stationary two-dimensional turbulence

The log of the page `docs/datasets/forced_turbulence_2d.md`, for the next agent who updates the
dataset. One configuration exists, `kinet_forced_re40k`. Every number here was measured by the
named command or read from the named file; anything else is labelled as reasoning.

## 1. What the dataset is for

Build-order step 22 (`dataset_specs/BUILD_ORDER.md`), Option B-dc of
`dataset_specs/04_forced_stationary_turbulence.md`. Every other flow in the repository decays,
so no metric could yet be shown reading the statistic its field defines on stationary
turbulence with a scaling range (spec 04, Sect. 1). It serves:

- the eight spectral, increment and tail metrics spec 04 names (`spectrum_l2`,
  `spectral_energy_flux`, `increment_w1`, `increment_w1_by_separation`, `increment_flatness`,
  `energy_distance`, `tail_index`, `tail_exceedance`), each as one more experiment of the
  degradation ladder;
- the data half of `proposals/EXP-tail_exceedance-base-period-climatology.md` (a base period is
  on disk; the harness half is issue 095);
- the forced data that issue 085's two-dimensional cascade checks wait on (the checks are not
  built);
- physical scales in cells for issue 128 (forcing scale 32 cells, integral scale 141 cells,
  native grid);
- the weakly compressible, forced, dual-cascade part of
  `proposals/EXP-spectral_energy_flux-forced-2d-compressible-flux-loop.md`, not its compressible
  Mach 0.3 to 0.5 case.

## 2. How it is treated

Since 2026-11-28 the dataset is a $2048^2$ run block-averaged to $1024^2$ (decision 9). The
$1024^2$ BGK run it replaces is described at the end of this section.

- **Source.** One kinet run, identity key `d1528bc2`, on $2048^2$: D2Q9, entropic BGK with the
  entropic stabiliser and the entropic equilibrium (decision 10), Mach 0.1, Reynolds number
  40 000, doubly periodic, `random_modes` forcing in the shell $31 \le |\mathbf n| \le 33$
  (correlation time 20 steps, variance 6.375e-12, seed 1729), the `linear` law at the constant
  rate -2.5e-5 (a drag), 440 000 steps saved every 2000th, macroscopic observables only. Job
  62135614 on the regular queue, one A100, 2026-11-28 04:01 to 09:07, 17 563 s of stepping
  (39.9 ms per step); kinet branch `datasets/forced-drag` at `6126d8d4b` with no uncommitted
  changes, the case's collision, equilibrium and grid set by command-line overrides. The record,
  the command and the checks are in `docs/datasets/logs/kinet_runs/forced_turbulence_2d/`
  (`entropic_eq_2048_440000/`, `sbatch_entropic_2048.txt`, `entropic_2048_job.sh`).
- **Why these numbers on $2048^2$.** The physics is the $1024^2$ calibration's (decision 1) on
  a grid refined by 2 at fixed Reynolds and Mach numbers. kinet takes Re on the domain, so the
  lattice viscosity doubles (`nu = U N / Re`, kinet
  `physics/weakly_compressible_isothermal_fluids/optimize_grid.py`; tau = 0.50887 recorded). The
  lattice velocity stays the same (acoustic scaling), so the time step halves: per step the drag
  halves, the acceleration (cell per step²) halves so its variance falls by four, the
  correlation time doubles in steps, and 220 000 steps become 440 000. The lattice injection
  rate, variance times correlation time, changes by 1/4 x 2 = 1/2, as energy per unit mass over a
  halved step requires. The forcing shell is in integer Fourier indices (kinet
  `forcing/laws/random_modes.py`), so it is the same physical wavelength, 64 cells of the run.
  The run is a different realisation from the $1024^2$ runs from step 0: kinet draws the
  initial phases over the whole grid (`simulations/homogeneous_isotropic_turbulence/initialize.py`,
  `torch.rand` of the grid's shape) and keys the forcing noise by step.
- **Reproducing it.** kinet commit `7111dc48f` on `datasets/forced-drag` (pull request 289 of
  `khegazy/kinet`, not pushed by the agent) makes the case file this run:
  `case=homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d io.save_every_n=2000
  io.record_populations=false io.record_equilibria=false` composes to identity key `d1528bc2`,
  computed by kinet's `Identity.from_run` on the composed run. On kinet `main`,
  `io.record_distributions` is now `io.record_populations`. Whether a rerun is bitwise identical
  was not checked.
- **Coarse graining.** In the same job, by kinet: `python -m kinet.apps.coarse_grain
  task=coarse_grain case=homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d
  task.input_file=<rollout.h5> task.output_dir=<dir> task.tier_layout=flat
  '++task.targets_spatial=[1024,1024]' task.temporal_factor=2000 task.time_method=last`, 5 min
  42 s on the GPU node's CPUs. A temporal factor equal to the save interval with
  `time_method=last` keeps every saved frame and reads no unsaved slot; `temporal_factor=1`
  keeps the gapped time axis and walks all of its slots (a test wrote 54.9 GB of fill before it
  was stopped). Vorticity is recomputed spectrally from the coarse velocity. Verified in the job:
  220 coarse frames equal to the 220 saved fine steps after step 1, no non-finite value, and the
  first frame equal to the $2 \times 2$ block mean of the fine one to 0.0
  (`checks/entropic_eq_2048_440000_coarse_verify.txt`).
- **The coarse file's clock.** `time/time` counts the $2048^2$ run's steps (2000, ..., 440 000),
  `time/time_index` is the frame ordinal, `time/time_convection` is the physical clock (0.05638
  per frame, the same as the $1024^2$ runs'), and its `discretization.temporal` claims one step
  per frame. `onto_coarse_clock.py` (in the run folder) rewrites it into the layout a $1024^2$ run
  writes, step $s$ of the stored grid in slot $s - 1$ and the unsaved slots NaN, keeping the
  physical clock, the initial condition and every attribute but the step counts (decision 11).
- **Conversion.** `python -m fmeval.data.convert_kinet <that file> <destination> --every 4`, no
  change to the converter: the initial condition and steps 4000, 8000, ..., 220 000 of the stored
  grid (56 frames, frame i is step 4000 i), density, velocity and vorticity. The pressure is the
  gauge $(\rho - 1)c_s^2$ and is not carried (issue 101); the stability fields are dropped.
- **Where.** `/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-40k_Ma-1en1_forced_drag/d1528bc2_coarse-1024-1024.h5`,
  1 879 077 384 bytes, named after the run and kinet's suffix for a coarse-grained file, as the
  double Mach reflection's `N240_coarse-480-120.h5` is.
- **Checked.** Every one of the 56 frames and three fields equal to its frame of kinet's coarse
  file (largest difference 0), `time_index` and the clock `time` equal to those of `7a817df3.h5`
  (difference 0), no non-finite value; read back by `kinet_raw`; one `evaluate.py` run
  (`'metrics=[rmse]' dataset=kinet_forced_re40k dataset.time.max_frames=2`, 9 s on a login node)
  read steps 140 000 and 144 000 and wrote 546 finite rows (`checks/evaluate_smoke_rmse_new_file.log`).
  The data-marked test `test_the_forced_run_reproduces_the_jobs_check_on_its_evaluated_frames`
  in `tests/test_loader_contract.py` asserts E, Z and the density range on all 21 evaluated
  frames through the pipeline against `checks/entropic_eq_2048_440000_coarse1024.txt`.
- **Reader and options.** The existing `kinet_raw` reader with `cell: 1`, so the clock is the
  stored grid's step. Boundaries periodic on both axes (the reader's default). Vorticity is
  recomputed from velocity on the analysis grid, as for every dataset.
- **Deleted from scratch (2026-11-28), by the owner's rule** that the fine output goes once it
  is coarse-grained: the $2048^2$ rollout (52.1 GB, by the job after its checks), the coarse file
  and its relabelled copy, the $1024^2$ entropic run, and every debug and control rollout of
  this work (section 5 lists them with sizes). Every statistic they gave is kept as text in the
  run folder's `checks/`.

**The earlier source, 2026-11-27 to 2026-11-28.** One kinet run, identity key `7a817df3`, on
$1024^2$ with plain BGK and the polynomial equilibrium, the drag at -5e-5 and the variance at
2.55e-11 over 220 000 steps saved every 500th; job 62116382 at `55e7edfda`, stored as
`7a817df3.h5` (1 879 077 104 bytes) in the same folder by `convert_kinet --every 8`. That file
stays on CFS, read by no configuration; its raw rollout
(`/pscratch/sd/k/khegazy/kinet_datasets/forced_turbulence/homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d/7a817df3/tiers/full/rollout.h5`)
stays on scratch until it is purged. Its records stay in the run folder (`final_220000/`,
`final_debug_20000/`, `checks/final_220000.txt`), with the pilots and the three kinet patches
that rebuild the branch it was run from (`git checkout -b datasets/forced-drag d1cd353b8 && git am
kinet_patches/*.patch`). Its statistics are the first column of the three-run table in section 3.

## 3. What part is evaluated

**Kept:** steps 140 000 to 220 000, frames 35 to 55 of the converted file, every one (21
frames), on the $256^2$ analysis grid, with the default ladder (91 severity levels over 23
axes), density, velocity and vorticity. Unchanged by the new file (2026-11-28): same grid, frames
and clock.

**On the stored file since 2026-11-28** (the paragraphs after this one were measured on the BGK
file and hold for it; the costs depend only on the grid and the frames, so they stand):

- *The window.* From step 50 000 on the energy stays between 1.52e-3 and 1.59e-3 with a standard
  deviation 1.0% of its mean (`checks/entropic_eq_2048_440000_coarse1024.txt`, 171 rows 1000
  steps apart). The base period (steps 52 000 to 128 000, 77 rows) and the evaluation period
  (140 000 to 220 000, 81 rows) have mean energies 1.5492e-3 and 1.5400e-3, 0.6% apart. The
  velocity field's correlation time is 2 220 steps (autocorrelation 0.054 at 4000 steps), about
  36 per period; the energy's is 4 725 steps here against 15 970 on the BGK run, so the number of
  independent energy samples per period is between about 5 and 17, not known.
- *What the analysis grids keep* (`grid_keep.py` in the run folder over the 21 evaluated frames,
  `checks/grid_keep_stored_files.txt`, which reproduces the BGK rows below to three digits):

  | Grid | Energy kept | Enstrophy kept | Palinstrophy kept | Shell energy kept at 32, 40, 64, 96, 120, 128 | Slope 6–28 | Slope 40–120 |
  |---|---|---|---|---|---|---|
  | 1024 (stored) | 1 | 1 | 1 | 1 | −1.503 | −4.499 |
  | 512 | 0.997 | 0.975 | 0.822 | 0.99, 0.985, 0.962, 0.916, 0.871, 0.854 | −1.508 | −4.611 |
  | 256 | 0.986 | 0.898 | 0.513 | 0.953, 0.927, 0.822, 0.645, 0.568, 0.572 | −1.526 | −5.010 |

- *How fine the grid is.* The same problem run three ways, statistics over steps 50 000 to
  220 000 (`checks/three_way_50000_220000.txt`; over the evaluation period alone,
  `checks/three_way_140000_220000.txt`; both by `stats_compare.py`, units of the stored grid):

  | Statistic | 1024², plain BGK (`7a817df3`) | 1024², entropic (`300fb09d`) | 2048² entropic block-averaged to 1024² (`d1528bc2`, stored) |
  |---|---|---|---|
  | Energy, its standard deviation over its mean | 1.5354e-3, 1.17% | 1.5311e-3, 0.95% | 1.5455e-3, 0.98% |
  | Energy, first and second half | 1.5243e-3, 1.5464e-3 | 1.5307e-3, 1.5315e-3 | 1.5499e-3, 1.5412e-3 |
  | Enstrophy | 1.8312e-5 | 1.8404e-5 | 1.8459e-5 |
  | rms Mach, largest local Mach | 0.0960, 0.374 | 0.0958, 0.377 | 0.0963, 0.389 |
  | Density range | 0.935 to 1.028 | 0.935 to 1.025 | 0.933 to 1.024 |
  | Injection $2\alpha E + 2\nu Z$; drag share | 2.077e-7; 0.739 | 2.075e-7; 0.738 | 2.091e-7; 0.739 |
  | Slopes 6–28, 40–120 | −1.529, −4.478 | −1.548, −4.475 | −1.519, −4.497 |
  | Energy flux at shells 8, 16, 29; 48, 64 | −6.92e-8, −1.241e-7, −1.598e-7; 1.46e-8, 8.2e-9 | −6.72e-8, −1.209e-7, −1.615e-7; 1.49e-8, 9.4e-9 | −6.94e-8, −1.223e-7, −1.636e-7; 1.52e-8, 8.9e-9 |
  | E(512)/E(peak); energy above shell 256 | 2.2e-10; 8.2e-6 | 2.2e-10; 8.1e-6 | 3.1e-9; 8.6e-6 |
  | Integral scale; velocity, energy correlation times | 141 cells; 2146, 15 970 steps | 139 cells; 2190, 3463 steps | 141 cells; 2220, 4725 steps |

  Shell by shell, the two native runs differ from each other by 1.6% on average over shells 6 to
  28 and 0.3 to 0.5% over 40 to 256 (1.5 to 3.5% over the 21-frame evaluation period). The BGK
  run over the stored file: 1.00 over shells 40 to 128, 1.02 over 129 to 256, then 0.94 at 320,
  0.58 at 384 and 0.06 to 0.07 at 448 to 512. Against the $2048^2$ field before block averaging
  (`checks/entropic_eq_2048_440000_fine_stats.txt`, computed in the job before the fine file was
  deleted) the BGK run reads 0.97 at shells 96 to 128, 0.96 at 160, 0.94 at 192, 0.87 at 256,
  0.73 at 320, 0.40 at 384 and 0.04 at 448 to 512: the $2 \times 2$ block mean damps the fine
  field near the stored grid's last shell by about what the native run loses there, so in cell
  averages, the repository's way of comparing across meshes, the native run is converged to
  shell 256 and short of energy above about 300. The $2048^2$ field's own last shell holds
  1.6e-15 of the peak's energy.
- *The criterion applied.* A statistic stored at resolution $N$ is taken as free of numerical
  artifacts where the native $N$ run and the $2N$ run block-averaged to $N$ agree within the
  spread of two independent realisations (here about 3% shell by shell), at every shell up to
  the last shell of the analysis grid used. By it, either file is clean on the 256 and 512 grids,
  and only the stored file is clean on the native 1024 grid above shell 300. That the stored file
  is clean at every shell it holds is inferred from its fine field's tail, not checked against a
  $4096^2$ run.
- *Calibration* (the `evaluate.py` check above, two frames, steps 140 000 and 144 000, 256 grid):
  characteristic scales 17.7, 19.5 and 7.7 cells for density, velocity and vorticity, against
  17.8, 19.5 and 7.6 on the BGK file; the same smoothing levels collapse as listed below.

**Why this window.** The check shows the spin-up over by step 50 000: the energy relaxes on
$1/(2\alpha) = 10\,000$ steps, and from step 50 000 on the energy stays between 1.49e-3 and
1.57e-3 with a standard deviation 1.2% of its mean (`checks/final_220000.txt`). Steps 50 000 to
130 000 are proposed as a base period and 140 000 to 220 000 as the evaluation period, the
split of spec 04 (a base and an evaluation period with a gap of a few large-eddy times, 2550
steps here). The mean energies of the two exact windows are 1.5245e-3 and 1.5479e-3 (81 frames
each, every 1000 steps, computed from the check's rows; the check's own "first half" and
"second half", 1.52432e-3 and 1.54637e-3, are the halves of steps 50 000 to 220 000, not these
windows), 1.5% apart. The energy's correlation time on this run is 15 970 steps (the 150 000-step
pilot gave 6 010 steps; the longer record supersedes it, but the figure is itself uncertain), so
an 80 000-step period holds only about five independent samples of the total energy, and a 1.5%
difference is within its slow wander. The velocity field's correlation time is 2 146 steps,
about 37 per period. So the two periods are statistically alike for the velocity field and only
loosely tested alike for the total energy.

**Why every stored frame of it.** Frames 4000 steps apart are about two velocity correlation
times apart (autocorrelation 0.052 at that lag), so the 21 frames are close to independent
samples of the field, which is what the per-frame rank statistics need. Spacing them 8000 steps
apart (11 frames) would halve the cost and the sample.

**Why the 256 grid.** Measured on steps 140 000, 180 000 and 220 000, curl taken spectrally on
each block-averaged grid (script run from the scratchpad on 2026-11-27, numbers here):

| Grid | Energy kept | Enstrophy kept | Palinstrophy kept | Shell energy kept at 32, 40, 64, 96, 120, 128 | Slope 6–28 | Slope 40–120 |
|---|---|---|---|---|---|---|
| 1024 (native) | 1 | 1 | 1 | 1 | −1.507 | −4.482 |
| 512 | 0.997 | 0.975 | 0.832 | 0.99, 0.985, 0.962, 0.916, 0.871, 0.854 | −1.511 | −4.594 |
| 256 | 0.986 | 0.897 | 0.517 | 0.953, 0.927, 0.822, 0.645, 0.570, 0.578 | −1.529 | −4.989 |
| 128 | 0.947 | 0.718 | 0.241 | — | — | — |

A second agent's measurement over all 21 evaluated frames agrees (energy 0.997 / 0.986 / 0.947,
enstrophy 0.975 / 0.897 / 0.718, palinstrophy 0.831 / 0.515 / 0.240 on 512 / 256 / 128;
`scratchpad/grid_retention.py`, reported by the coordinator). The 256 grid keeps every shell to
128: the inverse range (6 to 28) and the forcing shell (32) almost whole, and the direct range
to the grid's last shell, attenuated by the block average above shell 64, which steepens its
measured slope from −4.48 to −4.99. The 128 grid would put the forcing shell at a quarter of the
way to its last shell (64) and lose 28% of the enstrophy. The 512 grid keeps the direct range
nearly whole (slope −4.59) at 4.3 times the cost.

**Measured cost** (one frame, step 140 000, default ladder, a shared login node, metric time
summed from `wall_time_s` in `results.csv`; runs under
`/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/forced_cost/`, `log256.txt`,
`log512.txt`, `logpd512.txt`):

| Metric | 256 grid | 512 grid |
|---|---|---|
| `mse` | 0.04 s | 0.14 s |
| `wasserstein` | 6.1 s | 27.2 s |
| `increment_w1_by_separation` | 6.5 s | 31.0 s |
| `spectral_energy_flux` | 14.3 s | 121.8 s |
| `energy_distance` | 26.6 s | 106.9 s |
| `persistence_distance` | 60.2 s | 204.1 s |
| every other metric of the panel (18) | 7.4 s in all | 30.5 s in all |
| **panel without `persistence_wasserstein`** | **121.2 s** | **521.6 s** |
| whole run, wall | 146 s | 420 s without `persistence_distance` |

The panel is every pairwise and single-field metric that runs on these fields (24 bundles);
the shock metrics need pressure and the ensemble metrics members, so neither runs. The second
agent's runs agree: at 512 `persistence_distance` 199 s, `spectral_energy_flux` 122 s,
`energy_distance` 108 s, `increment_w1_by_separation` 31 s, `wasserstein` 27 s; with `mse` alone
the whole run takes 5.8 s at 256, 13.9 s at 512 and 74.9 s on the native grid (`mse256.log`,
`mse512.log`, `mse1024.log`, `exp512.log` in the same folder, reported by the coordinator).

**`persistence_wasserstein` is not run.** On one frame (step 140 000) with the default ladder,
density and vorticity, it did not finish within 900 s on the 64 grid (`logpw64.txt` in the
folder above) nor within 900 s on the 128 grid (`logpw128.txt`); both were stopped by `timeout`
(exit 124). A second run at 64, made while the first was still going and so sharing the login
node with it, was stopped after 560 s, also unfinished (`logpw64b.txt`). The ladder asks for 91 comparisons per field, 182 in all, so 900 s is at least 4.9 s per
comparison, far above the 0.015 to 0.08 s issue 144 measured per comparison at 64 on
`kinet_re5e4`; whether this is the stall inside Hera that issue 144 records or a uniformly slow
diagram was not diagnosed. The 64 grid is already the coarsest that holds the forcing shell
(at its last shell, 32), so no `slow_metrics` grid or stride brings it within a frame's budget,
and none is set. Not measured at 256. Issue 144 records it.

**Projected panel time:** about 45 minutes for the 21 frames at 256 in one process without
`persistence_wasserstein` (121 s each plus reading and calibration); about 3 hours at 512.
`dataset.time.shards` splits it across processes.

**Disk:** 1.88 GB on CFS for all 56 frames, of which 21 are evaluated and 20 form the base
period; the initial condition and 14 spin-up and gap frames ride along because the converter
keeps every Nth frame from the start.

**Calibration** (from the cost runs' `data/calibration.csv` and warnings). On the 256 grid the
characteristic scales are 17.8 cells (density), 19.5 (velocity) and 7.6 (vorticity); on 512,
35.3, 38.2 and 13.3. On the 256 grid the mildest smoothing levels collapse: vorticity
`box_blur` and `median_blur` levels 1 and 2 and `gaussian_blur`, `disk_blur` and
`epanechnikov_blur` level 1 leave the field unchanged, `box_blur` levels 2 and 4 repeat 1 and
3, `median_blur` level 2 repeats 1; on density and velocity `box_blur` and `median_blur` level
1 leave the field unchanged. On 512 only vorticity collapses (`box_blur`, `disk_blur`,
`epanechnikov_blur` and `median_blur` level 1 do nothing; `box_blur` and `median_blur` level 3
repeat level 2); on the native grid nothing collapses (the second agent's `mse1024.log`). These
are facts about the fields: the smoothing widths are fractions of a characteristic scale of a
few cells, which a window of whole cells cannot resolve. The harness excludes them; no severity
list was changed.

## 4. Decisions and why

1. **The plan's viscosity and drag were changed (the job agent, from the pilots).** Spec 04
   designed Re 2700 and a drag of 2.26e-4 per step for an arrest scale of 256 cells. On a
   60 000-step pilot at those settings viscosity removed 77% of the injected energy (drag 0.233
   of it), the spectrum peaked at shell 32, the forcing shell, and the inverse-range fit read
   +1.50: no cascade formed, because the viscous scale was too close to the forcing scale. Re
   20 000 at the same drag still peaked at 32. Lowering the drag to 1e-4, 7e-5 and 5e-5 at Re
   40 000 moved the peak to shell 9 and then 4 and the inverse slope to −0.78, −1.37 and −1.53;
   5e-5 was chosen (`calibration_summary.txt`). The cost: the arrest-scale estimate
   $\ell_\alpha \simeq \epsilon_\alpha^{1/2}\alpha^{-3/2}$ is 1108 cells, above the box, so the
   box, not the drag, bounds the inverse range; the lowest shells do not grow over the record.
   To reverse: a larger box (spec 04 suggests $2048^2$) with the plan's arrest scale inside it.
2. **The existing converter and reader, no new code (the agent, under the build order's rule).**
   `convert_kinet --every 8` and `kinet_raw` with `cell: 1` do everything; nothing in `fmeval/`
   changed. The only new code is the data-marked test.
3. **Keep every 8th saved frame of the whole run (the agent).** 4000 steps is about two velocity
   correlation times, so neighbouring frames are near-independent; both periods stay on disk for
   1.88 GB. Alternatives: `--every 4` (2000 steps, 111 frames, about 3.7 GB), which adds frames
   correlated at 0.14 with their neighbours; a window option in the converter (new code, refused
   by the rule) to drop the 15 spin-up and gap frames, 0.5 GB. To reverse: reconvert from the raw
   run while scratch holds it.
4. **`cell: 1` (the agent).** It changes only the clock, to solver steps, the unit of every
   rate and time scale of this run. Without it the clock is in domain crossings,
   $5.64 \times 10^{-5}$ per step, and spacing and velocity are the same. To reverse: delete the
   `reader` block.
5. **The 256 analysis grid and every frame of the evaluation period (the agent).** Section 3.
   Since 2026-11-28 the 512 grid is as free of numerical artifacts as the 256 grid (section 3,
   the criterion), so the choice between them is cost alone: 256 is kept, 512 costs 4.3 times as
   much. To reverse: `dataset.analysis_resolution=512` (about 3 hours) or
   `dataset.time.reduction=2`.
6. **The base period is kept but not evaluated (the agent).** A threshold set from it needs a
   path the harness does not have (issue 095). Evaluating it as a second window would only
   double the cost of the same experiment.
7. **Not built, by the build order's rule ("change the plan to fit the code").** (a) The
   base-period threshold of the `tail_exceedance` proposal: issue 095 updated, proposal narrowed.
   (b) A known-answer check of the flux plateau against the injection and drag rates: the run's
   rates are not dataset metadata and no analysis reads a companion curve against a value; issue
   150, with what the real run gave. (c) The spectral constants, $S_3$ and the viscous scale:
   not measured.
8. **Folder name `sys_Re-40k_Ma-1en1_forced_drag` (the agent),** after the `sys_Re-<Re>_Ma-1en1`
   folders beside it, with the forcing named; the file is the eight-character identity key kinet
   now writes.
9. **A $2048^2$ run block-averaged to $1024^2$ replaces the native $1024^2$ run (the owner,
   2026-11-28).** The owner's rules, verbatim: "For all simulations, you should simulate them at
   fine enough resolution that the simulation is stable and so that the artifacts are quite small
   to negligable."; "I want you to rerun simulations using a finer grid unless you are sure that
   the current simulation is sufficiently free from artifacts. If artifacts exist then a metric
   might pick up on that artifact rather than the physics and thus our measurement of the
   metric's response will be tainted."; "Use the full entropic solver"; "Since the finer grids
   take a lot of memory, after you downsample you should delete the fine grid simulation when you
   are finished with it." A clean spectral tail did not establish freedom from artifacts here:
   the native run's tail was clean because its dissipation range was damped, up to fifteen times
   too little energy above shell 300 (section 3). The new run keeps every statistic the page
   reports within about 1% (slopes within 0.03), so the drag, the variance and the Reynolds
   number were not recalibrated. Cost: 4.9 GPU-hours of stepping and about an hour of checks and
   coarse graining, against 13 minutes for the BGK run. To reverse: point `trajectory` back at
   `7a817df3`, whose file stays on CFS.
10. **"The full entropic solver" is the entropic stabiliser with the entropic equilibrium (the
    agent; `judgements/020-the-full-entropic-solver-uses-the-entropic-equilibrium.md`).** With the
    case's polynomial equilibrium the stabiliser created noise at the grid scale and locally
    negative viscosity; with the entropic equilibrium, as every shipped weakly compressible kinet
    case pairs them, it stays within $2 \pm 0.004$ and matches BGK. The case header's earlier
    reason for plain BGK, that "its stabilizer measures the force", is false: kinet measures the
    departure from the equilibrium of the populations' own moments, not from the force-shifted one
    (`EntropicBGK.reads_state_equilibrium`, kinet `solver/lbm/collisions/common/base_stabilizer.py`,
    `forward`). The judgement holds the evidence and how to reverse it.
11. **A small archived script puts kinet's coarse file on the stored clock, and the converter is
    unchanged (the agent).** `onto_coarse_clock.py` writes the layout a $1024^2$ run writes; the
    converter then needs nothing new, as the isotropic set's `kinet_hit_launch/thin_every10.py`
    did for its tier. An option in the converter (a step divisor) would have been about as long
    and permanent; the relabel is needed once. To reverse: add that option and reconvert.
12. **The new file is `d1528bc2_coarse-1024-1024.h5`, written beside `7a817df3.h5`, which was kept
    at the time and deleted afterwards (entry of 2026-11-28 below).** The name is the run's identity key with kinet's suffix for a
    coarse-grained file (`_coarse-<nx>-<ny>`), as the double Mach reflection's is.

## 5. Log entries

### 2026-11-27: the dataset added (dataset agent, step 22)

- Converted the run to CFS (section 2) and checked every frame. Archived 88 provenance files
  byte for byte into `docs/datasets/logs/kinet_runs/forced_turbulence_2d/` and screened them for
  addresses and credentials; checked each kinet patch against its commit.
- Measured the cost at 256 and 512 and what each grid keeps (section 3); chose the evaluated part.
- Added `configs/dataset/kinet_forced_re40k.yaml`, this log, the page and its dynamics figures
  (`python -m fmeval.cards dynamics kinet_forced_re40k`), the registration in
  `configs/cards/default.yaml`, the data-marked test, rows in `docs/datasets/README.md` and
  `AGENTS.md` §1, step 22 of `dataset_specs/BUILD_ORDER.md`; updated issues 085, 095, 128 and 144,
  wrote issue 150, and narrowed three proposals.
- kinet's own tests on the branch (`kinet_tests_pytest.txt`, 737 passed) ran at `ef76ae40b`, not
  at the final `55e7edfda`, which changes only the case file, one initialiser list and one
  smoke-test list (`git show --stat 55e7edfda`).

### 2026-11-27: two real evaluations of the evaluated part (dataset agent)

Both on the configuration as committed (21 frames, steps 140 000 to 220 000, $256^2$, default
ladder), results under `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/`, read with
`fmeval.analysis.analyse`. Each was run twice, by two agents started on the same task, and the
two runs agree value for value (`rmse_1795830083` and `rmse_1795830548`;
`spectral_energy_flux_1795830149` and `spectral_energy_flux_1795830583`, 316.1 s).

- **`rmse`** (`rmse_1795830083`, 25.7 s for the run: reading 4.8 s, degradations 16.6 s, metric
  0.6 s). Calibration over the 21 frames: characteristic scales 17.4, 19.7 and 7.6 cells for
  density, velocity and vorticity, spread over the frames 2%, 1% and 0%, far below the 25% at
  which the run warns, as a stationary flow should give. The anchor (the field's spatial mean)
  scores a median 0.00561 on density, 0.0390 on velocity and 0.00576 on vorticity. Every
  ordinal axis has a per-frame rank correlation `rho` of 1 on every field except vorticity
  `box_blur` and `median_blur`, which have too few distinct levels left (section 3,
  calibration) and read NaN; vorticity `translate_x` and `translate_y` are fully ordered in 81%
  and 76% of frames. The Gaussian impostor scores a damage of 1.39 (density), 1.43 (velocity)
  and 1.42 (vorticity), close to $\sqrt 2$, the value for a field uncorrelated with the
  reference. `multiplicative_noise` on density reaches a damage of 89, the known effect of
  multiplying a field of mean 1 (issue 139).
- **`spectral_energy_flux`** (`spectral_energy_flux_1795830149`, 310.9 s: metric 299.1 s, 14.2 s
  per frame). The reference's own flux curve is negative below the forcing shell in every frame
  at $K = 8$ and 16 (median $-5.9 \times 10^{-8}$ and $-1.15 \times 10^{-7}$ per step), changes
  sign at the forcing shell (median $-4.0 \times 10^{-9}$ at $K = 32$, negative in 67% of
  frames) and is small and positive above it ($1.08 \times 10^{-8}$ at 64, $1.6 \times 10^{-9}$
  at 128, positive in every frame). Beside the check's rates over the same steps, drag
  $\epsilon_\alpha = 1.548 \times 10^{-7}$ and injection $\epsilon_I \approx 2.1 \times 10^{-7}$:
  the median at $K = 16$ is 0.74 of $\epsilon_\alpha$, and on the last frame, whose whole curve is
  stored, the flux is most negative at $K = 29$, $-1.48 \times 10^{-7}$ (0.96 of
  $\epsilon_\alpha$), and averages $-1.01 \times 10^{-7}$ over shells 6 to 28. So the sign and the size are those of the
  inverse cascade removed by the drag, but the magnitude grows up to the forcing shell rather
  than standing on a plateau. This is an observation, not a pinned known answer (issue 150).
  The registered number: `rho` 1 on 14 of the 20 ordinal axes, 0.8 on `lowpass_butterworth`,
  0.4 on `lowpass_ideal`, $-0.71$ on `translate_subpixel` (a small response: its largest damage
  is 0.009), and NaN on `bias`, `translate_x` and `translate_y`, which leave
  the flux unchanged, as does the `uncorrelated` probe (a large translation, damage 6e-16); the Gaussian impostor scores 1.15, so the flux, unlike an energy
  spectrum, sees the randomised phases.

### 2026-11-28: the dataset rerun on $2048^2$ with the entropic solver (dataset agent)

The owner's rules that drove this are quoted in decision 9. What was done, in order; every run is
in `docs/datasets/logs/kinet_runs/forced_turbulence_2d/` (the README section lists them):

- **The case header's reason for plain BGK, read against kinet.** "entropic BGK with a body force
  is much slower and its stabilizer measures the force." The first half holds only for the
  collision itself: entropic BGK cost 18.9 ms per step with the polynomial equilibrium and 11.2
  with the entropic one, against 3.3 for BGK, and the force adds 7% (17.6 ms per step unforced).
  The second half is false at both kinet commits used: the stabiliser solves its entropy balance
  against the equilibrium of the populations' own moments, not the force-shifted `Feq`, and
  kinet's tests pin it (`tests/solver/lbm/forcing/test_collision_rule.py`, "a uniform force does
  not move the entropic stabilizer"). The momentum a step delivers is the force whatever alpha is.
- **The entropic stabiliser with the polynomial equilibrium** (20 000 steps on $1024^2$, job
  62134018, everything else as the BGK run): numerically stable, but alpha ranged over 1.0 to
  10.5, departed from 2 by more than 0.01 in about half the cells and passed 4 tau (a negative
  local viscosity) in 17 to 20%, the viscous dissipation with the local viscosity was 1.8 to 2.7
  times the nominal one, and the spectrum rose at the grid scale: E(512) 3e4 times the BGK value,
  slope +0.45 over shells 448 to 512. Unforced (job 62134399, against unforced BGK, job 62134848)
  it did the same, more so, so the force is not the cause. With the entropic equilibrium (job
  62134867) alpha stayed within 1.9977 to 2.0012 and every statistic matched BGK
  (`checks/stats_debug_eq_10000_20000.txt`). Decision 10 and judgement 020.
- **How the entropic run departs from BGK.** BGK at the replayed commit `6126d8d4b` reproduced
  the archived BGK debug run bitwise (job 62134019), so the code is not a confounder. The
  entropic run's velocity differs from BGK's by 7.6e-6 after one step, 3.5e-3 at step 500, and
  grows about 2.3 times per 1000 steps, the rate at which a 4e-9 perturbation of the forcing
  variance grows in BGK (job 62135617), until the two are uncorrelated by about 12 000 steps:
  chaotic amplification of a small difference, not a different flow.
- **The full runs.** $1024^2$ entropic, 220 000 steps (job 62135180, 2492 s, 11.1 ms per step,
  identity key `300fb09d`), and $2048^2$ entropic, 440 000 steps (job 62135614, section 2),
  each checked in its job. Section 3 gives the three-run comparison and the criterion. No
  statistic the page reports moved by more than about 1%, so nothing was recalibrated.
- **The stored file**, written, verified and smoke-evaluated as section 2 says;
  `configs/dataset/kinet_forced_re40k.yaml` reads it. The page's numbers were updated from the
  new file's check; the label in `configs/cards/default.yaml` gives its slopes; the data test
  reads its check; `python -m fmeval.cards catalog` and `python -m fmeval.cards dynamics
  kinet_forced_re40k` were rerun. No metric card had cited a run on the earlier file, so no
  recorded evidence describes it; the owner's evidence step will run on the new file.
- **kinet.** Commit `7111dc48f` on `datasets/forced-drag`, local and not pushed: the case file
  is now this run (2048², 440 000 steps, the scaled drag, variance and correlation time, the
  entropic collision, stabiliser and equilibrium), its header corrected and given the
  convergence finding; it composes to identity key `d1528bc2`. kinet's forcing, checkpoint, tagged
  union and case smoke tests: 789 passed, exit code 0 (`kinet_tests_pytest_2048_case.txt` in the run folder).
- **Deleted from scratch, every file by explicit path after listing it, all written by this
  work** (169 880 347 079 bytes): a partial coarse-graining test, 54 890 332 884; a
  coarse-graining test output, 523 308 852; the three $2048^2$ debug rollouts (`2c8368d8`
  2 316 733 015, `3fa9e558` 2 014 743 127, `c4d5474b` 1 376 505 224); the $2048^2$ production
  rollout `d1528bc2`, 52 149 035 099, by its job after the checks; the coarse file, 12 972 299 139,
  and its relabelled copy, 7 437 678 936; the $1024^2$ entropic run `300fb09d`, 25 965 781 107; the
  $1024^2$ debug and control rollouts `b2df7275` and `2452c2d6` (2 459 713 807 each), `2b880dc4`
  and `c4f4d4bc` (2 115 781 207 each), `fbcc2e30` (579 218 570) and `87bbc0bd` (503 721 098). Each
  `rollout.vtkhdf` beside a `rollout.h5` is a hard link to it, counted once. The BGK run's
  rollout, the pilots and `7a817df3.h5` on CFS were not touched.
- **Later the same day, the earlier run's files were deleted** (orchestrator), on Kareem's instruction of 2026-11-28 for files nothing reads any more ("only delete them if you made them"):
  the stored file `7a817df3.h5` on CFS (1 879 077 104 bytes) and everything left under
  `/pscratch/sd/k/khegazy/kinet_datasets/forced_turbulence/` (the BGK rollout, the pilots and the
  debug run, 88 GB). All were made by this project on 2026-11-27, and no configuration or test
  read them. Their configurations, job records and checks stay in the run archive.
- Not verified: whether a rerun of the committed case is bitwise identical to job 62135614; the
  stored file against a $4096^2$ run.

### 2026-11-30: the page brought to the dataset-page standard, with a video (page agent)

- **The page** (`docs/datasets/forced_turbulence_2d.md`) now opens with the five sections of
  `docs/recipes/add-a-dataset.md`, step 6, in order. Existing text was moved, not rewritten, and
  no number changed: the second paragraph of "The problem", "Two additions to kinet", "The
  settings differ" and the former "Configurations" section went to "How it was generated"; the
  "What it does not show" bullets of "What this run shows, and what it does not" went to the
  limits in "Why this is the right test", and that section is now "What this run shows". "What it
  tests" takes spec 04, Sect. 1 and section 1 of this log. New: a table of the key configuration
  variables with where each is set (read from `kinet_runs/forced_turbulence_2d/entropic_eq_2048_440000/config.yaml`
  and `command_62135614.txt`), GitHub links to the configuration and to the solver
  configuration, and the video.
- **Gaps filled, each from a source opened on 2026-11-30.** (1) Why a stationary reference is the
  right test for learned surrogates: Kochkov et al. (2021, *PNAS* 118(21), e2101784118), read via
  ar5iv (Sect. III: Kolmogorov forcing with a drag $-0.1\,\mathbf u$ "preventing accumulation of
  energy at large scales"; Sect. III.A.1: loss of correlation "expected due to the chaotic nature
  of turbulent flows"; Fig. 2c caption: spectra averaged after decorrelation); volume, issue and
  article number from the DOI's metadata at doi.org. (2) That the friction is what makes the
  state stationary: Boffetta and Musacchio (2010), arXiv:1006.4110 via ar5iv, the sentence after
  Eq. 1; Eqs. 4–5, the arrest scale and $\delta$ of Table I were checked against it too. (3) The
  decaying contrast, the vorticity variance of `kinet_re5e4` falling to 0.70 between steps 5000
  and 9000, from the docstring of `degradations/random_large_translation/degradation.py`. That
  a stationary reference makes a time average and a base-period threshold mean the same thing
  over the window is marked on the page as our reasoning.
- **Not filled.** Boffetta and Ecke (2012) still could not be opened: the copy found has an
  expired TLS certificate, as spec 04 recorded, and the repository copy at openaccessrepository.it
  returned 404; the page keeps its "not opened" note. Boffetta (2007), opened via ar5iv for this
  entry, was summarised as not stating $\Pi_E = -\epsilon_\alpha$ as an equation; the page's
  citation of it "as read in spec 04" was left as it was and not re-verified line by line.
- **The video.** `python -m fmeval.cards dynamics kinet_forced_re40k --video vorticity`
  wrote `docs/datasets/_generated/kinet_forced_re40k_dynamics.webm` (263 114 bytes) and its
  JSON: every stored frame of the window (stride 1), frames 35 to 55, 21 frames at 2 frames per
  second, 10.5 s, VP9, yuv420p, 600 by 500 pixels (`ffprobe`), on the colour range
  $[-0.0412, 0.0375]$ shared by every frame. The stored frames are 4000 steps apart, about two
  velocity correlation times (autocorrelation 0.054 at that lag, section 3), so consecutive
  frames are nearly independent samples; the caption says so. A denser video would need the
  rollout, which was deleted (section 2).
- **Verified:** `mkdocs build --strict`, with the video copied into the built site and its tag
  intact; the default test suite. **Not verified:** playback in a browser.

## 6. Open points

- The arrest scale exceeds the box; a larger box would give the inverse range room to end on the
  drag rather than the box.
- The total energy's correlation time (4 725 steps on the stored run, 15 970 on the BGK run, 6 010
  on a shorter pilot) is uncertain, so the number of independent energy samples per period is
  between about 5 and 17, not known.
- The energy in the lowest shells is 16% higher in the second half of the window than in the
  first on the stored run (the same in both halves on the BGK run); whether a slow condensate
  begins or this is the energy's slow wander is not known.
- No second realisation (spec 04 suggests a second forcing seed).
- The effect of the weak compressibility (local Mach up to 0.39) on the incompressible scaling
  laws is not quantified.
- Issues 095 and 150 (the two known-answer tests the harness cannot run), 144
  (`persistence_wasserstein`).

## 2026-11-30: the video's record regenerated (fix agent)

- `python -m fmeval.cards dynamics kinet_forced_re40k --video vorticity`, the caption's command,
  was run again so the video's JSON records its (empty) `overrides`, which the video command did
  not record when it was first drawn. The new video is byte-identical to the old (263 114 bytes),
  and the JSON differs only by `"overrides": []`.

## 2026-11-30: the solver named NeurDE, with its commit (rename agent)

- **Why.** Kareem, 2026-11-30: "Make sure the simulated datasets say with what code they were generated from. For kinet, use NeurDE, I will be changing the repo name from kinet to NeurDE." The page's prose now calls the solver NeurDE. Identifiers keep `kinet`,
  because renaming them would break configurations, commands, data paths and links: configuration
  names, the readers, the converter, data paths, `kinet_runs/`, module paths such as
  `kinet/reference/...`, and anything in backticks. The repository is linked as `khegazy/kinet`,
  which GitHub redirects after a rename. `## How it was generated` says once, in the same sentence
  as every other page, that NeurDE was previously named kinet and which names keep the old one.
- **Code now stated** in `## How it was generated`, with a new `Code` row: NeurDE, branch
  `datasets/forced-drag` at `6126d8d4b` with no uncommitted changes (the job header
  `kinet_runs/forced_turbulence_2d/entropic_eq_2048_440000/job_62135614_header.txt`; the run
  archive README, "The rerun on 2048² with the entropic solver"). "Pull request 289 of
  `khegazy/kinet`" is kept as written.
- **Verified:** a script compared the page before and after: every number, link and backticked
  token survives; the default test suite, `python -m fmeval.cards check --all` and
  `mkdocs build --strict` pass. No number changed.

## 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The configuration is tested on the $256^2$ analysis grid, a block mean by 4 of the stored $1024^2$ grid, so the four stills and the video are now drawn there; the vorticity is the spectral curl of the coarse velocity. The panel statistics (minimum, maximum, rms) move by up to 4.3% in velocity and 7.9% in vorticity against the previous $1024^2$ drawing. The video is now the owner's slideshow ("show a representative amount of those 21 as a slideshow"; every third tested frame, 7 frames): `python -m fmeval.cards dynamics kinet_forced_re40k --video vorticity --stride 3`, frames 35, 38, ..., 53, one per second, 7 s, 0.10 MB (was 21 frames, 0.26 MB). No override of the selection gives every third frame (the video's stride is the smallest that keeps 120 frames, and the reader's `frame_stride` must divide 55), so `--stride` was added to the video command. Captions updated.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).
