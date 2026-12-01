# Decaying two-dimensional isotropic turbulence

!!! note "Simulated; registered as evidence, not yet cited by any metric's page"
    Eighteen realisations are readable, at three Reynolds numbers, each simulated on $1024^2$
    cells and stored on $256^2$, and NeurDE reruns of fifteen of them, degraded on purpose, are
    scored against them. The six configurations are registered as evidence (`evidence_datasets`
    in `configs/cards/default.yaml`); no metric has been run on them for its page yet.

## The problem

A two-dimensional, weakly compressible, isothermal flow on a doubly periodic square, started
from NeurDE's random-mode initial condition (`k0: 4`) and left to decay. *Weakly compressible*
means that the solver does not impose incompressibility; at Mach number 0.1 the density departs
only slightly from its mean (the [shear-layer page](reynolds_ladder_2d.md#the-problem) explains
this for the same solver). *Isotropic* means that the flow's statistics are the same in every
direction: the initial field is drawn at random, with its energy around wavenumber
$|k| = 4$, and has no preferred direction. Nothing drives the flow, so viscosity slowly removes
its energy.

A *realisation* is one run of this flow from its own random initial field. The flow passes
through three stages, measured on 2026-11-26 on the default realisation of each Reynolds number,
in the files of that date (the log, `docs/datasets/logs/decaying_isotropic_2d.md`, section 3):

1. **Frames 0 to 149, the initial transient.** Frame 0 is a random-phase field with no content
   above $|k| = 32$; the small scales form within about one initial turnover time.
2. **Frames 150 to 599, developed decaying turbulence.** Thin filaments of vorticity wind around
   the vortices, and the energy peak moves from $|k| = 4$ towards the box scale. This is the
   evaluated window.
3. **Frames 600 to 1000, a box-scale condensate.** The energy sits at $|k| = 1$ and the flow
   evolves slowly.

The movement of energy to ever larger scales is the *inverse cascade* of two-dimensional
turbulence, and the vortices that survive it are the coherent vortices that McWilliams (1984,
abstract) found in numerical calculations of two-dimensional turbulent flow, with "vorticity
concentrated in a small fraction of the spatial domain" and lifetimes long compared with an eddy
turnover time.

The flow is run at Mach number 0.1 and Reynolds numbers $1.25 \times 10^4$, $2.5 \times 10^4$
and $5 \times 10^4$, and each realisation is the rerun, on a fine grid, of a run of NeurDE's
archive, from that run's initial field ([How it was generated](#how-it-was-generated)).

## What it tests

Each metric in this repository is tested by damaging a trusted field in controlled steps, the
*degradation ladder*, and asking whether its score grows with the damage, measured by a
per-frame rank correlation, and whether it is fooled by a *Gaussian impostor*, a random field
with the reference's energy spectrum but none of its structure (`CLAUDE.md`, "Evaluation
protocol"). This page provides two kinds of test: the realisations are the ladder's trusted
field, and the candidates replace the ladder's operators by real solver errors. What the flow
puts in front of a metric is a population of coherent vortices and thin, moving filaments of
vorticity, in every direction alike, in a flow that decays.

| Configuration | What metrics are tested on with it |
|---|---|
| `kinet_hit_re12p5k` | The degradation ladder's reference at $\mathrm{Re} = 1.25 \times 10^4$: whether each metric's score rises with the strength of each damage, where it first departs from the clean field, and how it scores the Gaussian impostor, on five independent realisations, each an independent sample |
| `kinet_hit_re25k` | The same at $\mathrm{Re} = 2.5 \times 10^4$ |
| `kinet_hit_re50k` | The same at $\mathrm{Re} = 5 \times 10^4$, where the flow holds the most small-scale structure of the three |
| `kinet_hit_re12p5k_candidates` | Real solver errors in place of the ladder's operators: a NeurDE rerun of each realisation with one stated change, a wrong viscosity (`re0.9`, `re0.75`, `re0.5`), a coarser grid (`grid512` to `grid64`) or a different collision model (`bgk`), scored against the realisation it started from, at $\mathrm{Re} = 1.25 \times 10^4$. Whether a metric puts the reruns in their known order, and how it reads an error that grows along the prediction (spec 05, Sect. 1) |
| `kinet_hit_re25k_candidates` | The same at $\mathrm{Re} = 2.5 \times 10^4$, and also a different solver, `openfoam` (OpenFOAM's incompressible finite-volume `pisoFoam`): a solver-to-solver discrepancy that no degradation operator imitates |
| `kinet_hit_re50k_candidates` | The same as at $\mathrm{Re} = 1.25 \times 10^4$, at $\mathrm{Re} = 5 \times 10^4$ |

What the realisations and the candidates serve, from the log (section 1 and section 7, "What
they are for") and `dataset_specs/BUILD_ORDER.md` (steps 2, 20 and 25):

- **A reference set of many initial conditions.** Specification 05 uses the realisations as the
  references against which degraded solver runs are scored
  (`dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, Sect. 4.1, Option B). Its
  thirteen per-step metric cards (`mse`, `nrmse`, `vrmse`, `spectrum_l2`, `enstrophy` and others)
  say their field reports them as the error of a candidate against the reference at each step,
  then a mean and a spread over the starts (spec 05, Sect. 1).
- **A known answer, which is an ordering.** No exact error curve exists. What is known in advance
  is that the control reproduces the realisation, that a coarser grid is further off than a finer
  one, and that the error grows with the viscosity error (spec 05, Sects. 4.1 and 4.2). No
  analysis in the repository reads that ordering across runs yet (issue 147).
- **Two orthogonal degradation axes**, as the protocol asks: the grid and a wrong viscosity, with
  a third kind, a different collision model, and at $\mathrm{Re} = 2.5 \times 10^4$ a fourth, a
  different solver (spec 05, Sect. 4.2).
- **Independent realisations of the same physics.** Any two realisations share their statistics
  and no initial field, which is what `dataset_specs/01_physical_ensemble.md` (Sect. 1 and
  Option C) asks for to measure a metric's score for an unrelated field. No configuration scores
  one realisation against another today.

The candidates are solver runs degraded on purpose; no machine-learning model is involved.

## Why this is the right test

- **It is a reference flow on which numerical methods are tested.** McWilliams (1984, abstract)
  found in numerical calculations of two-dimensional turbulent flow the coherent vortices that
  dominate it. San and Staples (2012, Sect. 6) solve "two-dimensional homogenous
  decaying turbulence" from a random-phase initial field "to examine the accuracy and efficiency
  of the presented finite difference approximations", using "exactly same initial vorticity field
  when we compare the numerical schemes". Kochkov et al. (2021, Sect. III.A.3) test solvers on
  decaying turbulence "by starting with a random initial condition with high wavenumber
  components" and "letting the turbulence evolve in time without forcing", in which "the small
  scales coalesce to form large scale structures", and report that "a standard numerical method
  at the same resolution" as their coarse learned solver "is corrupted by numerical diffusion". The
  candidates here follow the same design: every rerun starts from its realisation's own initial
  field, so the only difference is the stated one.
- **Independent realisations are independent samples.** The rank statistics are computed per
  frame and never pooled across frames, so their precision comes from independent frames, and
  frames of one run closer together than its autocorrelation time add cost, not information
  (`docs/recipes/add-a-dataset.md`, step 3). Inside the window one realisation holds about 6 to
  11 independent samples, at an integrated autocorrelation time of about 41 to 70 frames, while
  separate realisations are independent outright, so five per Reynolds number give about 32 to 55
  (the log, section 3, "Why this stride" and "Why five trajectories"). The analysis reads the
  five as one sample, with the realisations independent and the frames within each dependent
  (`TEST_DESCRIPTION.md`, "Several trajectories of one dataset"). A metric's behaviour is then a
  property of the flow, not of one realisation's particular vortices (our reasoning).
- **Its sharp features are the ones pointwise norms penalise twice.** The repository's central
  problem is the *double penalty*: a norm such as $L^2$ charges a sharp feature that is correct in
  shape but slightly displaced once where it should be and once where it is (`CLAUDE.md`, "Core
  problem framing"). The vortices and filaments here are small and move, so a small error of
  position is that case; and in a decaying flow the candidates' errors grow along the run, from
  slight displacement towards decorrelation. That this makes the flow a good test of the double
  penalty is our reasoning, not a cited result.
- **Its grid error is small where the comparison is pointwise.** Against a $2048^2$ run of the same
  initial field, the $1024^2$ run changes energy, enstrophy and vorticity flatness by at most 0.1%
  and its velocity and vorticity by 0.05% and 0.37% on the $128^2$ analysis grid at the first
  evaluated frame ([How it was generated](#how-it-was-generated); `judgements/021`).
- **Every axis is periodic and the flow is isotropic**, so every metric and degradation runs on
  it without boundary handling, and no direction is special. The evaluation protocol's reference
  is isotropic and doubly periodic (`CLAUDE.md`, "Evaluation protocol"); the shear layer of
  `kinet_re5e4` is not isotropic.
- **The candidates' order is measured.** At every Reynolds number five orderings hold for all
  five realisations at every evaluated frame, in velocity and in vorticity
  ([below](#degraded-solver-runs-scored-against-their-realisations)), so a metric's ranking of
  the reruns can be checked against an order known to hold in the data. That a metric of solver
  error should respect that order is our reasoning.

**Its limits.**

- **Late frames diverge point for point from a finer grid.** The flow is chaotic: a small
  difference grows. At frame 550 the $1024^2$ run differs from the $2048^2$ run by 2% in velocity
  while their statistics still agree. Kareem ruled on 2026-11-29: "Because this is a chaotic
  system there will be a divergence unless the resolution becomes very fine. Simulating at 1024 is
  too expensive. Do not simulate above Re=50000, if you want other Reynolds numbers the pick
  smaller ones". This is the expected divergence of a chaotic flow, and no finer grid is run. By
  the stricter test of judgement 021 (the solver error below the mildest level of every
  degradation axis but the two noise axes), the $1024^2$ run holds at frames 150 and 200 in every
  field, reaches the level at frame 250 in vorticity and 300 in density, and fails from there on,
  by 3.0, 8.9 and 18 times in velocity, vorticity and density at frame 550 (the log, section 10). A metric's pointwise
  response at late frames therefore carries the trajectory's drift from a finer grid's; a metric
  that reads statistics does not.
- **The analysis grid loses small scales at $\mathrm{Re} = 5 \times 10^4$.** On the $128^2$
  analysis grid about 30% of the palinstrophy (the mean squared vorticity gradient) is lost at
  $\mathrm{Re} = 5 \times 10^4$, against 3 to 8% at the two lower Reynolds numbers, so the
  gradient metrics (`palinstrophy`, `h1_seminorm`, `h1_relative`) see a field missing about a
  third of its palinstrophy there (measured on 2026-11-26 on the files of that date; the log,
  section 3, "Why the 128 grid"; the comment in `configs/dataset/_decaying_isotropic_2d.yaml`).
- **It is two-dimensional and weakly compressible**, with no shocks. It is not the reference the
  evaluation protocol asks for, direct numerical simulation at $\mathrm{Re} \approx 500$
  (`issues/001`). Its stored pressure is the gauge $(\rho - 1) c_s^2$, so no shock metric runs.
- **The OpenFOAM candidate's density is exactly 1**, the constant an incompressible solver assumes
  and the realisation's spatial mean, so on density it *is* the anchor; it is scored on velocity
  and vorticity only. It is not converged: by a lower estimate, about 25% of its velocity
  distance and 41% of its vorticity distance at frame 150 are OpenFOAM's own grid error
  ([below](#an-independent-solver-openfoam-re-25-times-104-only)).
- **The flow decays**, so the frames of the window are samples of a changing flow, not of one
  statistically steady state; the condensate after frame 600 is not evaluated.
- **Not every realisation is readable.** 18 of 31 exist on $1024^2$; the other 13 were not rebuilt,
  and their files were deleted ([The converted subset](#the-converted-subset)).

## How it was generated

It is simulated with the NeurDE lattice-Boltzmann solver, at commit `e67a1136e` of its
`origin/main`: D2Q9 lattice, entropic BGK collision with NeurDE's entropic stabiliser (the
Newton solve for the entropic step) and entropic equilibrium, in dimensionless units, at Mach
number 0.1 and Reynolds numbers $1.25 \times 10^4$, $2.5 \times 10^4$ and $5 \times 10^4$.
NeurDE ([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named
kinet; the configuration names, the reader `kinet_raw` and the data paths keep the old name. The
degraded reruns below were made on the same commit; the `openfoam` candidate at
$\mathrm{Re} = 2.5 \times 10^4$ is not a NeurDE run but OpenFOAM v2406 (`pisoFoam`, from the
image `docker:opencfd/openfoam-default:2406`), reduced to $256^2$ by NeurDE's coarse graining on
that commit ([below](#an-independent-solver-openfoam-re-25-times-104-only)). A lattice-Boltzmann
solver evolves the distribution of particles over a few discrete velocities, nine in two dimensions for D2Q9, whose
moments are the density and the momentum; the BGK collision relaxes that distribution toward a
local equilibrium, and the stabiliser adjusts the relaxation cell by cell. Every run is 40 000
steps on $1024^2$ cells, stored coarse-grained by four in space
and in time by NeurDE's coarse graining (a block mean over $4 \times 4$ cells, the state at every
fourth step), so it is read on $256^2$ cells, as 1001 frames, one every 10 coarse steps, ending at
dimensionless time 2.2553. $1024^2$ is Kareem's choice ("run at 1024", 2026-11-28), after $512^2$
had passed this family's own test but not the stricter one used for the shear layer. Against
$2048^2$, on the stored grid, the $1024^2$ run changes energy, enstrophy and vorticity flatness by
at most 0.1%, every band of shells up to $|k| = 128$ by at most 2.4%, and its velocity and vorticity
by 0.05% and 0.37% on the $128^2$ analysis grid at the first evaluated frame; the measurement and
both tests are in section 10 of the log, the earlier $256^2$ and $512^2$ comparisons in section 8.
Later frames differ point for point by more (2% in velocity at frame 550) while their statistics
still agree; on 2026-11-29 Kareem ruled that this is the expected divergence of a chaotic flow and
that $1024^2$ is the finest grid these sets are simulated on.
The pressure is not used: this solver stores it as the gauge $(\rho - 1) c_s^2$, which carries no
information beyond the density.

Each realisation is the rerun, on $1024^2$, of a realisation of NeurDE's archive
(`dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, Sect. 4.1: 100 runs per
Reynolds number, each from its own seed, plus one run ten times longer), started from that run's
stored step-0 density and velocity, put on $1024^2$ by Fourier interpolation, which adds nothing
above the stored grid's highest wavenumber. So a realisation keeps its archive key and its initial
field. The archived runs themselves (simulated on $256^2$ at the two lower Reynolds numbers), as
converted on 2026-11-26 into `sys_Re-<Re>_Ma-1en1/`, stay on CFS for the 18 rebuilt keys and
`004ae2` (the other twelve were deleted on 2026-12-01), but no configuration reads them.
They were made by NeurDE `main` at commit `6ccfafc73` with case files not yet committed, which were
committed afterwards on its branch `changes_while_running_hit` (tip `37861b9fc`), the code that
reproduces them (`docs/datasets/logs/kinet_runs/README.md`, "Decaying isotropic turbulence").

The key variables of the realisations, as set in the composed solver configurations of the jobs
that made them (for example
[`Re-25k_grid1024_config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/isotropic_1024/job_62240653/Re-25k_grid1024_config.yaml)
and its job's command and provenance,
[`RUN.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/isotropic_1024/job_62240653/RUN.txt)),
and in the dataset configurations:

| Variable | Value | Where it is set |
|---|---|---|
| Code | NeurDE, `origin/main` at commit `e67a1136e8a0312d21070b6ccd48c2de195afa1c`, with no uncommitted changes, for the realisations and every NeurDE rerun | `RUN.txt` of each job in `kinet_runs/isotropic_1024/` |
| Simulated grid | $1024^2$, doubly periodic | `case.discretization.spatial.grid` of the solver configuration; `boundary_conditions.Periodic` |
| Stored grid | $256^2$, the block mean over $4 \times 4$ cells, the state at every fourth step | NeurDE's coarse graining, `targets_spatial: [256, 256]`, `filter: box`, `time_method: last` (`kinet_runs/isotropic_1024/coarse_grain/job_<id>_<key>/resolved_config.yaml`) |
| Lattice and collision | D2Q9, `entropic_BGK`, `entropic` stabiliser (`max_iterations: 50`), entropic equilibrium | `collision` and `simulate_equilibrium_closure` of the solver configuration |
| Mach and Reynolds numbers | 0.1; $1.25 \times 10^4$, $2.5 \times 10^4$ or $5 \times 10^4$ | `physics.parameters` of the solver configuration; `complexity.params` of each dataset configuration |
| Initial condition | The archive run's step-0 density and velocity (NeurDE's random modes, `k0: 4`, the run's own seed), Fourier-interpolated to $1024^2$, populations at equilibrium | `fourier_interpolate` and `initial_state` in `kinet_runs/isotropic_candidates/candidates_driver.py`; `initialization_policy: equilibrium` |
| Precision | float64 | `precision.dtype` |
| Record | 40 000 steps of $1024^2$, which are 10 000 steps of the $256^2$ clock, to $t = 2.2553$ | `case.discretization.temporal.grid` |
| Stored frames | the initial condition and every 10th coarse step, 1001 frames | `io.save_every_n=4` on the command, then `thin_every10.py` and `fmeval.data.convert_kinet` |
| Evaluated | frames 150 to 550, every 50th, of the first five realisations drawn at each Reynolds number, on a $128^2$ analysis grid | `time` and `analysis_resolution` in `configs/dataset/_decaying_isotropic_2d.yaml`; the sweep line in each option |
| Candidates evaluated | frames 3 to 11 of 21 (the realisation's 150 to 550), read in cells and solver steps of the $256^2$ grid | `reader` and `time` in `configs/dataset/_isotropic_candidates.yaml` |
| Fields | density, velocity, vorticity; pressure is not converted | `fields` in `configs/dataset/_decaying_isotropic_2d.yaml` |

NeurDE writes these runs in a grouped layout that no reader here opens. Each coarse-grained tier is
rewritten into the flat layout of `kinet_re5e4` by

```bash
python -m fmeval.data.convert_kinet <tier>/rollout_coarse-256-256.h5 <data>/<key>.h5
```

which restores the initial condition as frame 0, keeps the saved coarse steps 10, 20, ..., 10000
and takes the clock from NeurDE's `time_convection`; it reads every converted file back with the
`kinet_raw` reader before keeping it. The whole chain (simulate, coarse-grain, thin, convert, check,
delete the $1024^2$ output) is one job script,
`docs/datasets/logs/kinet_runs/isotropic_candidates/run_realisations_job.sh`.

### Variations of this problem in the repository

The three realisation configurations share the fragment
[`_decaying_isotropic_2d.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/_decaying_isotropic_2d.yaml),
and the three candidates configurations add
[`_isotropic_candidates.yaml`](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/_isotropic_candidates.yaml).
Every job's composed solver configuration, command and checks are in
[`kinet_runs/isotropic_1024/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/isotropic_1024)
(`job_<id>/Re-<Re>_<kind>_config.yaml` and `RUN.txt`), the scripts in
[`kinet_runs/isotropic_candidates/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/isotropic_candidates),
and the OpenFOAM cases in
[`kinet_runs/openfoam_isotropic/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/openfoam_isotropic).

| Configuration | What it is |
|---|---|
| `kinet_hit_re12p5k` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_hit_re12p5k.yaml); [solver configuration](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/isotropic_1024/job_62240650/Re-12p5k_grid1024_config.yaml)) | One realisation at $\mathrm{Re} = 1.25 \times 10^4$, by default the first drawn below |
| `kinet_hit_re25k` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_hit_re25k.yaml); [solver configuration](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/isotropic_1024/job_62240653/Re-25k_grid1024_config.yaml)) | One realisation at $\mathrm{Re} = 2.5 \times 10^4$, by default the first drawn below |
| `kinet_hit_re50k` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_hit_re50k.yaml); [solver configuration](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/isotropic_1024/job_62240655/Re-50k_grid1024_config.yaml)) | One realisation at $\mathrm{Re} = 5 \times 10^4$, by default the first drawn below |
| `kinet_hit_re12p5k_candidates` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_hit_re12p5k_candidates.yaml); solver configurations in [`isotropic_1024/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/isotropic_1024), for example [`bgk`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/isotropic_1024/job_62195586/Re-50k_bgk_config.yaml)) | A NeurDE rerun of one realisation at $\mathrm{Re} = 1.25 \times 10^4$, degraded on purpose, scored against it (below) |
| `kinet_hit_re25k_candidates` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_hit_re25k_candidates.yaml); solver configurations in [`isotropic_1024/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/isotropic_1024); OpenFOAM's [`case_template/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/openfoam_isotropic/case_template) and [runs](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/openfoam_isotropic/runs/grid512)) | The same at $\mathrm{Re} = 2.5 \times 10^4$ |
| `kinet_hit_re50k_candidates` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_hit_re50k_candidates.yaml); solver configurations in [`isotropic_1024/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/isotropic_1024)) | The same at $\mathrm{Re} = 5 \times 10^4$ |

Each realisation is one file of 1001 frames, 2.10 GB. Another realisation of the same Reynolds
number that exists on $1024^2$ (the table below) is read by naming its identity key, for example

```bash
python evaluate.py 'metrics=[mse]' dataset=kinet_hit_re25k dataset.trajectory=49a8ad
```

and `-m dataset.trajectory=<key>,<key>,...` runs several in one sweep. The evaluated part is
the first five drawn at each Reynolds number, frames 150 to 550 every 50th, on a $128^2$
analysis grid that the configurations state. Their run folders are gathered into one, which the
analysis reads as one sample of 45 frames with the realisations independent and the frames
within each dependent:

```python
from fmeval import io as fio
folder = fio.combine_runs(["results/comparison_<a>", ..., "results/comparison_<e>"],
                          fio.claim_stamp("results"), across="trajectory")
```

The reasoning and costs are in its log, `docs/datasets/logs/decaying_isotropic_2d.md`.

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_hit_re12p5k_dynamics.webm"></video>

*A realisation at the lowest Reynolds number: the vorticity of `kinet_hit_re12p5k`'s default
realisation, `c5ccb2`, over its evaluated window, every 4th stored frame (a stride of 4) from frame
150 to frame 550, $t = 0.338$ to $1.240$, 101 frames shown at 10 per second (10 seconds), on one
colour range, $[-0.0200, 0.0164]$, shared by every frame, on the $128^2$ analysis grid the metrics
are tested on, the stored $256^2$ grid block-averaged by 2 with the vorticity recomputed from the
coarse velocity; made by `python -m fmeval.cards dynamics kinet_hit_re12p5k --video vorticity`,
with the frames, the grids and the colour range in
`docs/datasets/_generated/kinet_hit_re12p5k_dynamics.json`.* Testing uses every 50th of these
frames, 150, 200, ..., 550, nine per realisation; the video shows the motion between them.
Consecutive frames of the video are 40 steps of the $256^2$ clock, 0.009 time units, apart,
against a turnover time of 170 to 300 frames, so the motion is continuous. If the video does not play (Safari before version 16, or
Safari on iOS before 17.4), [download it](_generated/kinet_hit_re12p5k_dynamics.webm).

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_hit_re50k_dynamics.webm"></video>

*A realisation at the highest Reynolds number: the vorticity of `kinet_hit_re50k`'s default
realisation, `cf7333`, over the same frames, every 4th stored frame from frame 150 to frame 550,
$t = 0.338$ to $1.240$, 101 frames at 10 per second, on one colour range, $[-0.0176, 0.0239]$, on
the same $128^2$ analysis grid, of which testing uses the same nine frames; made by
`python -m fmeval.cards dynamics kinet_hit_re50k --video vorticity`, with its JSON beside it.* Against the video above, the filaments are thinner and more
numerous: the effect of a four times higher Reynolds number (what the two videos show, not a
measurement). The two realisations start from
unrelated fields, so their vortices are not the same vortices.
[Download it](_generated/kinet_hit_re50k_dynamics.webm).

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_hit_re12p5k_candidates_dynamics.webm"></video>

*A candidate, not a realisation: the vorticity of the `grid64` rerun of `c5ccb2`, the realisation
of the first video, run on $64^2$ cells from that realisation's initial field; all 9 evaluated
frames of the candidate file, frames 3 to 11 (a stride of 1; the realisation's frames 150 to 550,
every 50th), solver steps 1500 to 5500 of the $256^2$ grid (the same times as the first video),
shown at one frame per second (9 seconds), on one colour range, $[-0.0220, 0.0188]$, on the
rerun's own $64^2$ grid, which is the analysis grid this candidate is tested on, with the
vorticity recomputed from its velocity as the evaluation does; made by
`python -m fmeval.cards dynamics kinet_hit_re12p5k_candidates --video
vorticity --override 'dataset.path=<data>/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-12p5k_Ma-1en1_sim1024_candidates/c5ccb2/grid64.h5'
--override dataset.reader.cell=4.0 --override dataset.analysis_resolution=64`, with `<data>` the configuration's data folder, `paths.data`, which reads the rerun's file in place of the configuration's
`reference.h5`, puts it in the units and on the clock of the $256^2$ grid, and sets the $64^2$
analysis grid its evaluation uses, with the overrides recorded in its JSON.* The candidate files hold every 50th frame of the realisation, about a
sixth to a third of a turnover time apart, so this is a slideshow, not continuous motion. Read
against the first video, it shows a candidate going wrong: at frame 150 it is the same flow with
blurred filaments, and by frame 550 some of its vortices are no longer where the realisation's
are. [Download it](_generated/kinet_hit_re12p5k_candidates_dynamics.webm).

There are three videos. A video of `kinet_hit_re25k` would look like the first two, and the
video command draws one configuration's fields only, so it cannot draw a candidate beside its
realisation. The other kinds of rerun (`bgk`, the wrong viscosities, the finer grids, `openfoam`)
are nearer their realisation than `grid64` at the first and last evaluated frames, in the median
distances of the table below,
so `grid64` shows most plainly what a candidate is, and a video of another would be the same kind
of slideshow.

![Vorticity at five times over the evaluated period, Re = 5e4](_generated/kinet_hit_re50k_vorticity.png)

*Drawn by `python -m fmeval.cards dynamics kinet_hit_re50k` from five of the nine tested frames
of the default realisation, 150, 250, 350, 450 and 550, on the $128^2$ analysis grid the metrics
are tested on (the stored $256^2$ grid block-averaged by 2); density and the two velocity
components, and the two other Reynolds numbers (`kinet_hit_re12p5k`, `kinet_hit_re25k`), are drawn
the same way, and the numbers behind each are in `docs/datasets/_generated/kinet_hit_re*_*.json`.*

The three stills below show what a candidate configuration scores: the realisation beside one
rerun at the last tested frame, on the grid the metrics are tested on, on one colour range, with
the rerun's difference from the realisation below it on one signed range. The drawing tool draws
one rerun beside its realisation per configuration, so each Reynolds number shows a different
kind: `grid64`, the furthest from its realisation in the table under [Degraded solver runs scored
against their realisations](#degraded-solver-runs-scored-against-their-realisations), at
$1.25 \times 10^4$; `openfoam`, which exists only at $2.5 \times 10^4$; and `bgk`, a different
collision model on the realisation's own grid, at $5 \times 10^4$. The other kinds (`control`, the
wrong viscosities and the finer grids) are drawn the same way with another
`dataset.reader.candidate`. Each title calls the rerun the "candidate", the tool's name for
whatever is scored against the reference. In each, the relative distance is the rms of the
difference over the rms of the realisation, our arithmetic from the numbers in the JSON.

![The realisation beside its 64 x 64 rerun, Re = 1.25e4](_generated/kinet_hit_re12p5k_candidates_scored.png)

*`kinet_hit_re12p5k_candidates` at frame 11, the last tested frame (the realisation's frame 550,
step 5500 of the $256^2$ grid), on the $64^2$ grid this kind is tested on: the default realisation
`c5ccb2`, stored on $256^2$ and block-averaged by 4, beside its `grid64` rerun on its own $64^2$
cells, both with the vorticity recomputed from the velocity, the difference reaching 0.0182
against a realisation range of $[-0.0157, 0.0148]$, a relative distance of 1.21; drawn by
`python -m fmeval.cards dynamics kinet_hit_re12p5k_candidates --scored vorticity --override dataset.reader.candidate=grid64.h5 --override dataset.analysis_resolution=64`,
with the numbers in `docs/datasets/_generated/kinet_hit_re12p5k_candidates_scored.json`.* Some of
the rerun's vortices are no longer where the realisation's are, and where the realisation has
filaments the rerun is grainy (our reading of the figure).

![The realisation beside the OpenFOAM run, Re = 2.5e4](_generated/kinet_hit_re25k_candidates_scored.png)

*`kinet_hit_re25k_candidates` at frame 11 (the realisation's frame 550, step 5500 of the $256^2$
grid), on the $128^2$ analysis grid: the default realisation `c95586` beside the `openfoam` run
started from the same $512^2$ step-0 velocity as `grid512` ([An independent solver](#an-independent-solver-openfoam-re-25-times-104-only)),
both stored on $256^2$ and block-averaged by 2, the difference reaching 0.0198 against a realisation range of $[-0.0191, 0.0246]$, a relative distance of 1.11;
drawn by
`python -m fmeval.cards dynamics kinet_hit_re25k_candidates --scored vorticity --override dataset.reader.candidate=openfoam.h5`,
with the numbers in `docs/datasets/_generated/kinet_hit_re25k_candidates_scored.json`.* The
strongest vortices are still in the same places and the error lies along the filaments and the
vortex edges (our reading of the figure).

![The realisation beside the plain BGK rerun, Re = 5e4](_generated/kinet_hit_re50k_candidates_scored.png)

*`kinet_hit_re50k_candidates` at frame 11 (the realisation's frame 550, step 5500 of the $256^2$
grid), on the $128^2$ analysis grid: the default realisation `cf7333`, stored on $256^2$ and
block-averaged by 2, beside its `bgk` rerun, stored on $1024^2$ and block-averaged by 8, the
difference reaching 0.0241 against a realisation range of $[-0.0170, 0.0227]$, a relative
distance of 1.05; drawn by
`python -m fmeval.cards dynamics kinet_hit_re50k_candidates --scored vorticity --override dataset.reader.candidate=bgk.h5`,
with the numbers in `docs/datasets/_generated/kinet_hit_re50k_candidates_scored.json`.* The large
vortices sit in nearly the same places, slightly displaced, which the difference shows as paired
patches of opposite sign beside them (our reading of the figure).

## The converted subset

All 100 complete archive runs per Reynolds number could be rerun and scored; ten of each were
converted first to keep the first pass cheap (spec 05, Sect. 4.1). The complete runs were
identified by `kinet_rollout_status == "complete"`, `discretization.temporal.grid == 10000` and
1001 saved steps; the long 100 000-step runs (`6f5a2b`, `bd2304`, `bea170`) and the folders
`visualization` and, at $5 \times 10^4$, `256_simulation` were left out. The ten were drawn from
each Reynolds number's alphabetically sorted keys as the first ten entries of
`numpy.random.default_rng(0).permutation(100)` (NumPy 2.5.1), so the same ten positions are drawn
at each Reynolds number; the runs at different Reynolds numbers are unrelated, so that correlates
nothing.

**Which keys exist on $1024^2$.** The five evaluated realisations of every Reynolds number, and
three more at $1.25 \times 10^4$, 18 of the 31, were rerun on $1024^2$ and are the only ones the
configurations read. The other 13 (the twelve in the last column and `004ae2`) were not rebuilt:
Kareem decided on 2026-11-29 that they are not rerun on $1024^2$, which he judged too expensive
(log, section 10). Their $512^2$ files and $512^2$ step-0 fields, and the converted copies of the
twelve, were deleted on 2026-12-01 as unused (log, entry of that date); the original runs remain in
NeurDE's archive `Data/neurde/hit_scaling/`. In drawn order:

| Re | Folder under `kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/` | On $1024^2$ (readable) | Not rebuilt (files deleted) |
|---|---|---|---|
| $1.25 \times 10^4$ | `sys_Re-12p5k_Ma-1en1_sim1024` | `c5ccb2`, `6f3450`, `3c2c65`, `10383c`, `f151b4`, `3519ce`, `f3e96c`, `8a91f8` | `ad4dde`, `e81d9c` |
| $2.5 \times 10^4$ | `sys_Re-25k_Ma-1en1_sim1024` | `c95586`, `49a8ad`, `2bf18d`, `0789a4`, `e72a16` | `264498`, `eec89d`, `6dd7f2`, `a9446b`, `d89acb` |
| $5 \times 10^4$ | `sys_Re-50k_Ma-1en1_sim1024` | `cf7333`, `6729a8`, `3cf779`, `137164`, `f19e41` | `32651c`, `f2f9a7`, `85bd60`, `b73884`, `e47e04` |

The realisation `004ae2` at $2.5 \times 10^4$ was converted first, to test the converter, and
was not drawn. It was rerun on $512^2$ with the others but not on $1024^2$, so it is one of the 13
not rebuilt; its converted copy in `sys_Re-25k_Ma-1en1/` stays, because a data test reads it; it is
not part of the subset. Each realisation's step-0 density and velocity on $1024^2$, the field its run
started from, is kept in `<folder>_step0/<key>.h5` (the rollout's `initial_conditions` group and
root attributes, 25 180 184 bytes each), for the reruns below and for an independent solver started from the
same field (build-order step 25); the same field on $512^2$, from the superseded $512^2$ runs, stays
for the 18 rebuilt keys in `sys_Re-<Re>_Ma-1en1_sim512_step0/`; at Re $2.5 \times 10^4$ the OpenFOAM candidate below started
from it.

## Degraded solver runs scored against their realisations

Each of the five evaluated realisations of each Reynolds number was rerun by NeurDE from its own
initial field, changed in one stated way, and the rerun is scored against the realisation as its
prediction. These are solver runs degraded on purpose, the project's own protocol (`CLAUDE.md`,
"Evaluation protocol", steps 1 and 2); no machine-learning model is involved. They are Options B
and C of `dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, step 20 of
`dataset_specs/BUILD_ORDER.md`. A rerun is chosen with `dataset.reader.candidate=<kind>.h5`:

| Kind | What changed | Grid |
|---|---|---|
| `control` | Nothing: the realisation's own settings and initial field. It reproduces the realisation to the bit | $1024^2$ |
| `re0.9`, `re0.75`, `re0.5` | The Reynolds number times 0.9, 0.75 or 0.5, so the viscosity is too large by 1/0.9, 1/0.75 or 2 | $1024^2$ |
| `bgk` | Plain BGK collision with the polynomial equilibrium, instead of entropic BGK with the entropic equilibrium | $1024^2$ |
| `grid512` | One grid coarser than the realisation, started from the same initial field carried to $512^2$ the way the realisation's was carried to $1024^2$ | $512^2$ |
| `grid256`, `grid128`, `grid64` | A coarser grid, started from the realisation's stored step-0 fields averaged over $1 \times 1$, $2 \times 2$ or $4 \times 4$ blocks; `grid64` needs `dataset.analysis_resolution=64` | $256^2$, $128^2$, $64^2$ |
| `openfoam` | Another solver: OpenFOAM's incompressible finite-volume `pisoFoam`, from the same $512^2$ velocity as `grid512`; **Re $2.5 \times 10^4$ only**, density exactly 1, scored on velocity and vorticity (below) | $512^2$, stored on $256^2$ |

Every realisation and every NeurDE rerun but `bgk` uses the full entropic collision; `bgk` is
plain BGK on purpose, as a worse solver for a metric to detect.

The first five run on the realisation's own $1024^2$ grid, so each differs from it in one way only.
They and `grid512` are stored on their own grids, and the harness block-averages them to the
analysis grid, as NeurDE's coarse graining reduced the realisation. NeurDE keeps the lattice velocity
of a run fixed on every grid (acoustic scaling), so a $64^2$ run takes 2500 steps where the
$1024^2$ run takes 40 000, and the same Reynolds number is the same physical viscosity. The runs are
read in cells and solver steps of the $256^2$ grid (`cell: 1` on the `kinet_raw` reader, which gives
a candidate on $N^2$ cells of $256/N$), so frame $k$ is step $500k$ of the $256^2$ grid for every
kind.

```bash
python evaluate.py -m 'metrics=[mse]' dataset=kinet_hit_re25k_candidates \
    dataset.trajectory=c95586,49a8ad,2bf18d,0789a4,e72a16 \
    dataset.reader.candidate=control.h5,re0.9.h5,re0.75.h5,re0.5.h5,bgk.h5,grid256.h5,grid128.h5
python evaluate.py -m 'metrics=[mse]' dataset=kinet_hit_re25k_candidates \
    dataset.trajectory=c95586,49a8ad,2bf18d,0789a4,e72a16 \
    dataset.reader.candidate=grid64.h5 dataset.analysis_resolution=64
```

The five realisations of one kind are gathered with
`fmeval.io.combine_runs(<folders>, stamp, across="trajectory")`, as for the realisations alone.
A candidate replaces the degradation ladder: each frame is scored on three levels, the clean
reference, the anchor (the reference's spatial mean) and the rerun.

**What the jobs measured** (`docs/datasets/logs/kinet_runs/isotropic_1024/candidates_checks.txt`):
the relative $L^2$ distance between rerun and realisation, $\lVert a_c - a_r \rVert / \lVert a_r \rVert$
for velocity $u$ and vorticity $\omega$, on the rerun's grid for the coarser kinds and on the
realisation's $256^2$ grid for the $1024^2$ and $512^2$ ones, median over the five realisations, at
the first and last evaluated frames.

| Re | Field | Frame | control | grid512 | grid256 | grid128 | grid64 | re0.9 | re0.75 | re0.5 | bgk |
|---|---|---|---|---|---|---|---|---|---|---|---|
| $1.25 \times 10^4$ | $u$ | 150 | 0 | 0.00146 | 0.00889 | 0.0376 | 0.149 | 0.00512 | 0.0151 | 0.0435 | 0.0496 |
|  |  | 550 | 0 | 0.0175 | 0.114 | 0.399 | 0.775 | 0.0556 | 0.151 | 0.348 | 0.493 |
|  | $\omega$ | 150 | 0 | 0.00957 | 0.0555 | 0.176 | 0.429 | 0.018 | 0.0511 | 0.133 | 0.129 |
|  |  | 550 | 0 | 0.078 | 0.365 | 0.783 | 1.14 | 0.192 | 0.414 | 0.659 | 0.931 |
| $2.5 \times 10^4$ | $u$ | 150 | 0 | 0.00209 | 0.0121 | 0.0496 | 0.161 | 0.00279 | 0.00825 | 0.0238 | 0.0551 |
|  |  | 550 | 0 | 0.0315 | 0.151 | 0.414 | 0.804 | 0.0455 | 0.117 | 0.277 | 0.729 |
|  | $\omega$ | 150 | 0 | 0.0198 | 0.0974 | 0.248 | 0.505 | 0.0127 | 0.0362 | 0.0958 | 0.185 |
|  |  | 550 | 0 | 0.147 | 0.514 | 0.965 | 1.24 | 0.196 | 0.44 | 0.698 | 1.12 |
| $5 \times 10^4$ | $u$ | 150 | 0 | 0.00236 | 0.0129 | 0.0469 | 0.153 | 0.00143 | 0.00425 | 0.0124 | 0.0475 |
|  |  | 550 | 0 | 0.0453 | 0.175 | 0.377 | 0.828 | 0.0226 | 0.0619 | 0.153 | 0.552 |
|  | $\omega$ | 150 | 0 | 0.0293 | 0.132 | 0.281 | 0.487 | 0.00803 | 0.0232 | 0.0626 | 0.17 |
|  |  | 550 | 0 | 0.25 | 0.594 | 0.93 | 1.28 | 0.129 | 0.302 | 0.524 | 1.01 |

Two uncorrelated fields of equal norm are $\sqrt{2} \approx 1.41$ apart in this distance. At every
Reynolds number five orderings hold for all five realisations at every evaluated frame, in velocity
and in vorticity: the control below every degraded rerun (the control is zero at every frame), $64^2$
above $128^2$ above $256^2$ above $512^2$, and the distance growing as the Reynolds number falls.
The $512^2$ rerun is the grid error that the realisations of the first rebuild carried (log,
sections 8 and 10).

**Files.** `kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-<Re>_Ma-1en1_sim1024_candidates/<key>/`
holds `reference.h5` and one `<kind>.h5` per kind: 150 files, 57.0 GB. Each holds 21 frames,
the realisation's frames 0, 50, ..., 1000, written by
`docs/datasets/logs/kinet_runs/isotropic_candidates/convert_candidates.py`. `reference.h5` is the
realisation itself at that stride, equal to its full file there; it sits beside the reruns so
that one candidate file name serves every realisation. The evaluated part is frames 3 to 11
(the realisation's 150 to 550), on the $128^2$ grid ($64^2$ for `grid64`). The runs'
configurations, commands and checks are in `docs/datasets/logs/kinet_runs/isotropic_1024/`;
the reasoning and costs in the log, sections 7, 8 and 10.

### An independent solver: `openfoam` (Re $2.5 \times 10^4$ only)

The five evaluated realisations at Re $2.5 \times 10^4$ were also run by a different code,
OpenFOAM v2406 `pisoFoam` (laminar, incompressible, second-order finite volume, `cyclic` patches),
on $512^2$ cells from the same $512^2$ step-0 velocity as `grid512`, at NeurDE's viscosity in the same
units and on the same clock (build-order step 25). Its error is a solver-to-solver discrepancy that no
degradation operator imitates: an incompressible solution against a weakly compressible one, from a
different discretisation. Kareem chose to use the $512^2$ runs (2026-11-29); they are not converged
by the criterion the realisations met, and that is part of what they measure (log, sections 9 and
11). Each run was written in NeurDE's layout, reduced to $256^2$ by NeurDE's coarse graining (block
mean) and converted like the reruns, so `openfoam.h5` is read with `cell: 1` on the realisation's
clock and frames.

- **Density is exactly 1**, the constant an incompressible solver assumes, which is also the
  realisation's spatial mean: on density the candidate *is* the anchor, so every density score equals
  the anchor's, and `increment_flatness` and `tail_index`, which divide by the predicted field's own
  spread, are undefined (NaN). Score it on velocity and vorticity, `fields=[velocity,vorticity]`.
- **How far it is** (median of the five, frame 150 / 550, the realisation's $256^2$ grid): $u$ 0.0653 /
  0.746, $\omega$ 0.213 / 1.12; energy 0.998 / 0.996 and enstrophy 0.991 / 0.976 of the realisation's. At
  frame 150 that is beside `bgk` (0.0551, 0.185) and farther than every grid rerun in velocity. At
  step 0 it is 1.1e-4 away, as `grid512` is: both start from the $512^2$ field.
- **How much of that is OpenFOAM's own error**: comparing its $512^2$ run of `c95586` with an
  OpenFOAM run on $1024^2$, about 25% in velocity and 41% in vorticity at frame 150 on the $128^2$
  analysis grid (a lower estimate; log, section 11). The rest is the difference between the two
  solvers; the realisation's compressible (dilatational) velocity, 0.29 to 0.45% of its norm, is a
  part of it no incompressible run can reproduce.

```bash
python evaluate.py -m 'metrics=[mse]' dataset=kinet_hit_re25k_candidates \
    dataset.trajectory=c95586,49a8ad,2bf18d,0789a4,e72a16 \
    dataset.reader.candidate=openfoam.h5 'fields=[velocity,vorticity]'
```

The five files are `sys_Re-25k_Ma-1en1_sim1024_candidates/<key>/openfoam.h5` (44 069 384 bytes each);
the runs, scripts and checks are in `docs/datasets/logs/kinet_runs/openfoam_isotropic/`.

## References

- Kochkov, D., Smith, J. A., Alieva, A., Wang, Q., Brenner, M. P. and Hoyer, S. (2021). Machine
  learning accelerated computational fluid dynamics. *Proc. Natl. Acad. Sci. USA* 118(21),
  e2101784118. [arXiv:2102.01010](https://arxiv.org/abs/2102.01010). Read via ar5iv on 2026-11-30
  (Sects. III.A.1 and III.A.3); the journal reference is as given on
  [the forced-turbulence page](forced_turbulence_2d.md), not checked against the journal here.
- McWilliams, J. C. (1984). The emergence of isolated coherent vortices in turbulent flow. *J.
  Fluid Mech.* 146, 21–43. doi:[10.1017/S0022112084001750](https://doi.org/10.1017/S0022112084001750).
  Only the abstract was opened, on the publisher's page, on 2026-11-30.
- San, O. and Staples, A. E. (2012). High-order methods for decaying two-dimensional homogeneous
  isotropic turbulence. *Comput. Fluids* 63, 105–127. doi:10.1016/j.compfluid.2012.04.006;
  [arXiv:1212.0920](https://arxiv.org/abs/1212.0920). Read via ar5iv on 2026-11-30 (Sect. 6);
  the volume and pages are as given in `dataset_specs/01_physical_ensemble.md`, Sect. 8.
