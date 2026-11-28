# Doubly periodic weakly compressible flow

!!! note "Simulated: the evidence on the metric pages"
    This is the simulation every measured number on a metric's page comes from, through the
    `kinet_re5e4` configuration below. The file was replaced on 2026-11-28 by the same flow
    simulated on $2048^2$ cells and stored on $256^2$ ([below](#the-grid)); the numbers recorded
    on the metric pages were measured on the archived $256^2$ run until the evidence is produced
    again.

## The problem

A two-dimensional, weakly compressible, isothermal flow on a doubly periodic square. It was
simulated with the kinet lattice-Boltzmann solver: D2Q9 lattice, entropic BGK collision with
kinet's entropic stabiliser and entropic equilibrium, on $2048^2$ cells, and stored as the mean
over blocks of $8 \times 8$ cells, on $256^2$ cells, in dimensionless units. The Reynolds number
is $5 \times 10^4$ and the Mach number 0.1.

The flow starts as two thin, opposite shear layers, visible as the two lines of vorticity in
the first frame. They roll up into a pair of counter-rotating vortices, wrapped in thin
filaments of vorticity that keep winding around them. The density varies by a few percent
and is lowest in the vortex cores. The pressure is not used, because for this isothermal
solver it is exactly the density divided by 3 and so carries no further information.

The figures show each field at five times spread over the whole trajectory, on colour limits
shared across the row. They were drawn by `python -m fmeval.cards dynamics kinet_re5e4`, and
the numbers behind each are in the JSON beside it under `docs/datasets/_generated/`.

![Density at five times](_generated/kinet_re5e4_density.png)

![x-velocity at five times](_generated/kinet_re5e4_velocity_x.png)

![y-velocity at five times](_generated/kinet_re5e4_velocity_y.png)

![Vorticity at five times](_generated/kinet_re5e4_vorticity.png)

## Variations of this problem in the repository

| Configuration | What it is |
|---|---|
| `kinet_re5e4` | The production trajectory: a $2048^2$ simulation stored on $256^2$ cells, every step of the $256^2$ clock, 10001 frames, 21 GB. Evaluated by default on every 50th frame. A run that a metric's page cites starts at frame 2000, where the flow is developed |
| `kinet_re5e4_dev` | The first 101 frames of the same run, 0.2 GB, for checking that code runs. **Not physically representative**: the shear layers have not yet rolled up (figure below) |
| `well_re5e4` | The same simulation in the PolymathicAI Well format, in float32, density, velocity and vorticity only. A data-marked test reads it beside `kinet_re5e4` and requires identical values, so it is not drawn separately |
| `forecast_re5e4` | Real predictions of this flow paired with their targets, at ten prediction steps from two starting times, in three runs at $256^2$, $128^2$ and $64^2$. The targets are frames of the archived $256^2$ run, not of the current `kinet_re5e4`. Who produced the predictions is not recorded. Described under [Forecast pairs](#forecast-pairs) below |
| `kinet_re1e6` | The same flow at $\mathrm{Re} = 10^6$, on $1024^2$ cells: 40001 frames, 11.4 TB. Read every fourth stored frame, so its frame $i$ is the same physical time as frame $i$ of `kinet_re5e4` (below). Made by the older kinet and not yet rebuilt: on this grid its vorticity carries a solver error of the order of a tenth of its rms late in the run ([below](#the-grid)) |
| `kinet_re5e4_512` | The same $2048^2$ simulation as `kinet_re5e4`, stored on $512^2$ cells: 10001 frames on the same clock, 84 GB, so `kinet_re5e4` is exactly its block mean by two. Evaluated on 21 frames, every 400th of frames 2000 to 10000, on the $256^2$ analysis grid its configuration states (`docs/datasets/logs/reynolds_ladder_2d.md`) |
| `kinet_shear_layer_refinement` | The same shear layer rerun on $128^2$, $256^2$ and $512^2$ cells to $t = 0.451$ with nested cells; the $128^2$ or $256^2$ run (`dataset.trajectory=128` or `256`) scored against the $512^2$ run block-averaged onto its cells, on 10 frames. Described [below](#the-shear-layer-on-three-nested-grids) |
| `kinet_shear_layer_ensemble` | A physical ensemble: from each of three start states of `kinet_re5e4` (solver steps 2000, 5000, 8000, by `dataset.trajectory`), 17 runs of 5000 steps from independent small velocity perturbations, one fixed as the truth and 16 as the members, evaluated at 10 lead times per start. Described [below](#a-physical-ensemble-from-three-start-states) |

![Vorticity at Re = 10^6 at five times](_generated/kinet_re1e6_vorticity.png)

*The $\mathrm{Re} = 10^6$ run at the same five times as `kinet_re5e4` above. The other fields
of `kinet_re1e6` are drawn beside these figures under `docs/datasets/_generated/`.*

![Vorticity of the development dataset at five times](_generated/kinet_re5e4_dev_vorticity.png)

*The development dataset covers only the first 100 solver steps: the shear layers are still
straight.* The other fields of `kinet_re5e4_dev` are drawn beside these figures under
`docs/datasets/_generated/`.

## The Reynolds ladder

`kinet_re5e4` and `kinet_re1e6` have the same two shear layers ($\lambda = 80$,
$\epsilon = 0.05$, density 1), the same Mach number and the same dimensionless end time, 2.2553.
They differ in Reynolds number and grid, and since 2026-11-28 also in the solver that made them:
`kinet_re5e4` is the current kinet on $2048^2$ cells with cell-centred nodes, `kinet_re1e6` the
older kinet on $1024^2$ with nodes at $i/(N-1)$ ([below](#the-grid)). They are run together, as one sweep, with

```bash
python evaluate.py -m dataset_family=reynolds_ladder_2d 'metrics=[mse]' dataset.time.start=2000
```

which remaps both onto one $128^2$ analysis grid, evaluates the same 161 physical times on each
(frames 2000 to 10000, every 50th, on `kinet_re5e4`'s clock), and gathers them into one
`reynolds_ladder_2d_<time>` folder. Its report draws section 12, which sets each member's rank
correlation, Gaussian-impostor damage and sensitivity level against its rank; raw values are not
compared across members. Four more members planned at $\mathrm{Re} = 6.25 \times 10^4$ to
$10^5$ exist on disk but cannot be read ([issue 011](https://github.com/khegazy/pde_metrics/blob/main/issues/011-cross-dataset-comparison.md));
`judgements/009` records why the ladder runs on these two meanwhile.

At the $128^2$ grid (run `reynolds_ladder_2d_1793783563`) the characteristic scale is 69 and 68
cells for density, 95 and 92 for velocity, and 18 and 11 for vorticity, at
$\mathrm{Re} = 5 \times 10^4$ and $10^6$. On vorticity the mildest strength of the box and median
kernels therefore rounds to no smoothing and is excluded on both members, as are those of the
disk and Epanechnikov kernels at $\mathrm{Re} = 10^6$, where the box and median kernels' third
strength also repeats their second. That is a property of a field with an 11-to-18-cell scale on
a 128-cell grid. It leaves the median blur on vorticity at $\mathrm{Re} = 10^6$ with one usable
level of three, so no rank correlation there; every other axis keeps at least two on every field
of both members (issue 011 says what would change it).

## What the evaluation sees

These limits come from the data itself, recorded in `CLAUDE.md` from earlier runs.

- **Density concentrates its energy in a few modes.** Its fluctuation keeps 69% of its energy
  in the four diagonal modes at $|k| = \sqrt{2}$ (median over frames 2000 to 10000, on the
  archived run and on the current one alike), and almost none in the axis modes at $|k| = 1$:
  2 to $3 \times 10^{-5}$ on the archived run, round-off on the current one, whose initial condition
  is exactly symmetric. A sharp spectral filter therefore has few distinct cutoffs available,
  and cannot produce four distinct severity levels on density.
- **The high-pass axis is squeezed** between doing nothing below those diagonal modes and
  near-total damage above them.
- **The flow decays.** The variance falls over the trajectory, which is why the damage scale
  is anchored on the same frame's own spatial mean (`judgements/001`) and never on a distant
  frame.

Every axis is periodic, so every metric and degradation runs on this dataset without boundary
handling.

## The grid

`kinet_re5e4` is simulated on $2048^2$ cells, eight times finer than it is stored, because a
coarser run's own error would be larger than the mildest changes the degradation ladder asks a
metric to see. The same initial condition was run on $256^2$, $512^2$, $1024^2$ and $2048^2$
cells to the end of the trajectory, and every run reduced to the stored grid by the block mean
(`docs/datasets/logs/reynolds_ladder_2d.md`, "The reference rebuilt on a fine grid"; the runs and
scripts are in `docs/datasets/logs/kinet_runs/shear_layer_fine/`).

- **The difference between grids is a second-order grid error throughout.** Halving the cell
  divides the difference between successive grids by 4.0 to 4.3 at every time, although the
  roll-up amplifies the difference about fiftyfold between the start and step 6000. The
  amplification acts on the grid error linearly: no part of the late difference is
  independent of the grid.
- **Estimated error of each grid** on $256^2$, as a fraction of each field's rms fluctuation,
  median and largest over frames 2000 to 10000:

  | Simulated on | Density | Velocity | Vorticity |
  |---|---|---|---|
  | $256^2$ (the archived run's grid) | 0.015 / 0.030 | 0.028 / 0.047 | 0.28 / 0.42 |
  | $512^2$ | 0.0034 / 0.0067 | 0.0064 / 0.011 | 0.072 / 0.13 |
  | $1024^2$ | 0.0008 / 0.0016 | 0.0016 / 0.0026 | 0.018 / 0.031 |
  | $2048^2$ (`kinet_re5e4`) | 0.0002 / 0.0004 | 0.0004 / 0.0007 | 0.0044 / 0.0078 |

- **Why $2048^2$.** The criterion is that the estimated error of every stored field, at every
  evaluated frame, lies below the change the mildest level of each degradation axis makes to
  that field, the two noise axes excepted (their mildest levels, $10^{-3}$ and $10^{-4}$ of the
  rms, are below what any affordable grid reaches on vorticity). $1024^2$ fails it on vorticity
  against a 1% gain or bias at 73% of the frames; $2048^2$ meets it on velocity and vorticity at
  every frame, with vorticity at 0.44 to 0.78 of the 1% gain, and on density at 94% of the
  frames.
- **What the archived run was.** The $256^2$ run that `kinet_re5e4` read until 2026-11-28 was made
  by an older kinet with nodes at $i/(N-1)$. It is the same vortex pair, its cores within 0.3 to
  2.7 cells of the new run's and its circulation within 6%, but its filaments differ by as much
  as its own grid error: up to 6% of the rms velocity and half the rms vorticity. A $256^2$ run's
  spectral tail is clean, with no pile-up at the grid scale, yet the current solver's $256^2$ run
  departs from the converged flow's velocity energy in the shell $|k| = 128$ by 88% at the median
  frame, mostly by holding too little.
- **At $\mathrm{Re} = 10^6$** the same comparison of $1024^2$ (the grid of `kinet_re1e6`) with
  $2048^2$ gives a vorticity difference up to 0.16 of its rms on the $128^2$ analysis grid and 0.39
  on $1024^2$. Bringing `kinet_re1e6` under the same criterion would need about $4096^2$ to
  $8192^2$; it has not been rebuilt (the log gives the costs).

## The shear layer on three nested grids

`kinet_shear_layer_refinement` reads three kinet runs of this flow made on 2026-11-27
(`dataset_specs/02_grid_refinement_known_solution.md`, Sect. 5.1): the case of `kinet_re5e4`
($\mathrm{Re} = 5 \times 10^4$, Ma 0.1, $\lambda = 80$, $\epsilon = 0.05$) on $128^2$, $256^2$
and $512^2$ cells for 1000, 2000 and 4000 steps, to $t = 0.451$, saved so that each has 101
frames at the same times (the clocks are bitwise equal). The current kinet puts cell centres at
$(i + \tfrac12)/N$, so a cell of a coarser grid is exactly the union of $2 \times 2$ or
$4 \times 4$ cells of the finer.

There is no exact solution, so the $512^2$ run is the reference. The candidate, the $128^2$ or
the $256^2$ run, is scored against it on the candidate's own grid, where the pipeline's
conservative remap averages the reference over each candidate cell: the `kinet_raw` reader option
`candidate` opens the coarser run as the prediction, and the analysis grid is the candidate's.
Both are read with `box: 1` (cell $1/N$, velocity in units of the lattice reference speed), so
the remapped reference and the candidate are on one grid exactly.

```bash
python evaluate.py -m dataset=kinet_shear_layer_refinement dataset.trajectory=256,128 \
    'metrics=[rmse,max_error,spectrum_l2]'
```

**What it measures, and what it does not.** At $256^2$ the departure from the $512^2$ run is the
discretisation error of the grid `kinet_re5e4` itself runs on: $5 \times 10^{-4}$ to
$2 \times 10^{-3}$ of the rms velocity over the run. At $128^2$ it is a coarse solver's error,
six to thirteen times larger over the evaluated times. It is **not** an observed order of accuracy. The three-grid
order of successive differences, $\log_2 \lVert u_{128} - B u_{256} \rVert / \lVert u_{256} - B
u_{512}\rVert$ with $B$ the block average, is 2.00 at $t = 0$ (the initial condition sampled at
cell centres) and rises to 3.7 by $t = 0.45$, so the grids are not in the asymptotic range where
that ratio estimates the order (`dataset_specs/02_grid_refinement_known_solution.md`, Sect. 5.1). And with the finest run as the reference,
`observed_order` on the two candidates gives $\log_2(E_{128}/E_{256})$, which for an error
$C h^p$ is $\log_2(2^p + 1)$, not $p$ (the job's algebra,
`docs/datasets/logs/kinet_runs/_scripts_batch2/compare_shear_layer_refinement.py`).

**The older pair was not nested.** The archived files of `kinet_re5e4` ($256^2$, `dc804f`) and
`kinet_re5e4_512` (`56d32e`), which the configurations read until 2026-11-28, were initialised
by an earlier kinet with nodes at $i/(N-1)$: their initial velocities match that placement to
$10^{-14}$ of the stream speed and miss the cell-centre one by 8% and 4% at the sharpest
point. Block-averaged, the $512^2$ initial field differs from the $256^2$ one by
$2.9 \times 10^{-4}$ rms in velocity, $7 \times 10^{-3}$ of the rms velocity, fourteen times the
$2.0 \times 10^{-5}$ of the new pair. So the old pair is two runs of slightly different initial
conditions, not a refinement; the new runs are the refinement.

## A physical ensemble from three start states

`kinet_shear_layer_ensemble` is the first ensemble of real flow in the repository
(`dataset_specs/01_physical_ensemble.md`, Option B; build-order step 21). From each of three
states of `kinet_re5e4`, steps 2000, 5000 and 8000, kinet continued 17 runs for 5000 steps on the
reference's own $2048^2$ grid, each from the reference's populations plus its own solenoidal
velocity perturbation of rms $10^{-3} u_\mathrm{rms}$ on the modes $1 \le |k| \le 16$, entered as
$F + F^\mathrm{eq}(\rho, u + \delta u) - F^\mathrm{eq}(\rho, u)$, and stored coarse-grained to
$256^2$. No run is unperturbed, so the 17 are exchangeable. Saved every 10th step, a run has 501
frames, frame $k$ at lead $10k$ steps, and its clock starts at zero at the start state. The runs,
their driver and the checks on them are in `docs/datasets/logs/kinet_runs/shear_layer_fine/`; the
first ensemble, run on $256^2$ from the archived reference, is recorded in
`docs/datasets/logs/kinet_runs/shear_layer_ensemble/`.

**One truth, sixteen members.** The `kinet_raw` option `members` opens the other run files of a
start beside the file it reads, which is the truth, as `Frame.members`. The truth is `member_00`,
the run of the lowest seed index, fixed before anything was scored. On every frame the ensemble
metrics score the 16 members against it; the deterministic metrics score the member mean; and
the ensemble ladder (`spread_inflate`, `spread_deflate`, `bias`, `flow_dependence`,
`member_shape`) and the default ladder degrade the members, never the truth (`fmeval/ladder.py`).
Each row records its lead time (`lead_time`).

```bash
python evaluate.py -m dataset=kinet_shear_layer_ensemble \
    dataset.trajectory=start_02000,start_05000,start_08000 \
    degradation=ensemble_miscalibration 'metrics=[crps,spread_skill,rank_histogram]'
```

and the three folders are pooled with `fmeval.io.combine_runs(<folders>, stamp,
across="trajectory")`.

**Why not every run as the truth in turn.** Pooled over all 17 choices of truth, the ratio of the
ensemble mean's squared error to the members' variance is $17/16$ identically, for any data, and
the pooled rank histogram is exactly flat: both are algebraic identities, not measurements
(`dataset_specs/01_physical_ensemble.md`, Section 3, correction). With one fixed truth the ratio
is a measurement, but one case of a wide scatter: over the 51 runs taken as truth one at a time,
the velocity ratio spans 1.03 to 1.11 at short leads and 0.64 to 2.00 at lead 5000. The fixed
truth's own velocity ratio at leads 500 to 5000 is 1.00, 0.85, 0.69, 0.66, 0.68, 0.65 (start 2000,
leads 500, 1000, 2000, 3000, 4000, 5000), 0.85 to 1.16 (start 5000) and 0.84 to 1.06 (start
8000). **Three starts are three cases.** A spread-to-skill ratio or rank histogram read here is
one case of that scatter, not a test of whether the ensemble is calibrated, and the binned
spread-error diagram cannot be drawn from three cases.

**What the dataset does show.** A spread that grows with lead time as a real flow's does: from
start 2000 the velocity spread doubles about every 480 steps and reaches 16 times its start by
lead 4000; from 5000 and 8000 it grows 3.1 and 2.1 times by lead 5000; no ensemble saturates. The
small scales decorrelate long before the vortex pair: at start 2000 and lead 5000 the member
variance over the mean energy is 0.34 at $64 < |k| \le 182$ and $4.5 \times 10^{-5}$ at
$|k| \le 4$, and the vorticity spread sits on the filaments between the vortices, as the
first ensemble's `spread_map_start_02000.png` in its run archive shows (the new ensemble's map,
drawn by the same script, shows the same pattern). And the ensemble ladder acts on physical
members, so each ensemble metric's response to a too-wide, too-narrow or biased ensemble is
measured on real flow, within each frame.

**What part is evaluated.** Leads 500 to 5000 steps, every 500th (frames 50 to 500), 10 leads per
start and 30 frames over the three starts, on the native $256^2$ grid; `variogram_score`, whose
cost grows with the square of the cell count, on a $64^2$ grid (`slow_metrics`). Lead 0 is left
out: the perturbation leaves the density untouched, so the density members are identical there.
The costs measured are in the log (`docs/datasets/logs/reynolds_ladder_2d.md`).

## Forecast pairs

`forecast_re5e4` holds real predictions of this flow, each paired with the target it should
have reproduced. It is the only dataset here on which a metric scores a real prediction rather
than a damaged copy of the reference.

**What is on disk.** Three runs under `results/entropic_D2Q9/`, each with two files
`forecast_t0-<start>.h5`, one per starting solver step. Every file holds the density, the
velocity and the vorticity of the prediction and of the target at ten prediction steps, with the
physical time and the absolute solver step of each.

| Run | Grid | Prediction steps (solver steps since the start) | Starts |
|---|---|---|---|
| `F-906861_64` | $256^2$ | 500 to 5000, every 500 | 0 and 5000 |
| `F-906861_64_Re_50k_from_256_to128` | $128^2$ | 250 to 2500, every 250 | 0 and 2500 |
| `F-906861_64_Re_50k_from_256_to_64` | $64^2$ | 125 to 1250, every 125 | 0 and 1250 |

A coarser run takes half as many steps of twice the length, so the same ten physical lead times,
0.1128 to 1.1276, appear in all three, and the two starts are at physical time 0 and 1.1276,
to within the clock offsets below.

**Who produced the predictions is not recorded.** The files carry no attributes, and the run
names do not say whether a trained model or a solver on the coarser grid made them. Every page
that cites a run on this dataset says so.

**What the targets are.** Measured from the files on 2026-11-04:

- The targets of the $256^2$ run are frames of the archived `kinet_re5e4` file (`dc804f`,
  which the configuration read until 2026-11-28), at the same solver step: the
  largest difference over all 20 is $1.9 \times 10^{-9}$ in density and $1.4 \times 10^{-8}$ in
  velocity.
- The targets of the coarser runs are close to, but not exactly, the block average of the
  $256^2$ targets. At the first prediction step the largest density difference is
  $5.7 \times 10^{-6}$ at $128^2$ and $1.7 \times 10^{-5}$ at $64^2$, against a density
  standard deviation of $6.4 \times 10^{-4}$.
- The two clocks of a pair disagree on the coarser runs' first forecast. Both sides name the
  same solver step, but the target's time lags the prediction's by $1.13 \times 10^{-4}$ at
  $128^2$ and $3.38 \times 10^{-4}$ at $64^2$: half a $256^2$ step and one and a half. Their
  second forecasts agree with their targets, but start that much earlier than the $256^2$ run's.
  The reader puts both sides on the prediction's clock and records the largest disagreement.
- The stored vorticity of the two sides of a coarse run is computed on different grid spacings.
  At the first prediction step of the $128^2$ run, the target's matches a spectral curl of its
  velocity at the physical spacing (2, for a domain 256 wide) to 2.1% rms, and the prediction's
  matches one at spacing 1 to 5.3%, so the stored prediction vorticity is about 1.9 times the
  target's for the same velocity. The evaluation never reads it: vorticity is recomputed from
  velocity on the analysis grid, as on every dataset, and the reader refuses a run that asks for
  vorticity without velocity, since only then would the stored field be used (issue 099).

**How it is evaluated.** The prediction takes the place of the degradation ladder. Each frame
is one prediction step of one forecast; the prediction is scored against its target under the
row label `forecast`, and the only ladder entry run is the anchor, the target's spatial mean, so
the damage reads as the forecast's error over the error of that mean. Ensemble metrics are not
run, since each frame holds one prediction. Each result row records the forecast file it came
from (`trajectory`), its run's grid (`param_resolution`), and its prediction step (`lead_step`,
and `lead_time` in physical time). The ordering statistics of the ladder are not computed on a
forecast, because its prediction step is not a strength chosen in advance; the error against
lead time is drawn instead. Machine-learning benchmarks score a rollout step by step:
PDEBench computes its errors at every time step (Takamoto et al. 2022, *NeurIPS Datasets and
Benchmarks*, Sect. 3.3, and its code, as read in `metrics/max_error/research_notes.md`).

```bash
python evaluate.py metrics=[mse,vrmse,enstrophy] dataset=forecast_re5e4 analysis_grid.resolution=64
python evaluate.py metrics=[mse] dataset=forecast_re5e4 \
    'dataset.reader.files=[F-906861_64/forecast_t0-0,F-906861_64/forecast_t0-5000]'
```

The first compares the three runs on one $64^2$ grid, block-averaging the finer ones; a run
that pools frames from different grids without a common analysis grid stops and says so. The
second scores one run at its own resolution.

No dynamics figure is drawn for this configuration: `python -m fmeval.cards dynamics` draws one
grid per figure, and these runs are on three. The $256^2$ targets are frames of the archived
$256^2$ run; the current `kinet_re5e4`, drawn at the top of this page, is the same flow on a finer
grid, and the archived run differs from it by up to 6% of the rms velocity and half the rms
vorticity over frames 2000 to 10000 ([below](#the-grid)).

### Can the three runs be read as a grid-refinement sequence?

Not as they stand, for three reasons. This is the agent's reading of the measurements below,
not a published analysis of these files.

The standard procedure takes the discretisation error $E_h$ of one quantity on grids of
spacing $h$ and $rh$ and reads the observed order of accuracy from their ratio,

$$
\hat{p} = \frac{\ln \left( \lVert E_{rh} \rVert / \lVert E_{h} \rVert \right)}{\ln r}, \tag{1}
$$

where the error is measured against the exact solution (Roy 2005, *Journal of Computational
Physics* 205(1), 131–156, <https://doi.org/10.1016/j.jcp.2004.10.036>, Sect. 2.5, Eq. 8, as
read in `metrics/max_error/research_notes.md`). The runs have the right shape for it: one flow,
a refinement ratio $r = 2$, and a common $64^2$ grid on which to compare them.

1. **The finest run is not a third grid.** Its target is the $256^2$ reference itself, and its
   prediction matches it to $4 \times 10^{-8}$ rms in density at the first step, so its error is
   not a discretisation error. Equation (1) on the $128^2$ and $256^2$ runs gives
   $\hat{p} = 7$ to $8$ at the first step on every field, which is not an order of accuracy.
2. **Only a discretisation has an order.** Equation (1) assumes the predictions come from a
   numerical method converging with $h$. That is unknown here, and a trained model evaluated at
   three resolutions is not refining anything (`docs/ideas/infrastructure/grid_convergence.md`,
   Pitfalls).
3. **The asymptotic range does not last.** On the two coarse runs, each scored against its own
   target, $\hat{p}$ is 1.3 to 2.0 at the first prediction step and falls along the forecast,
   to 0.1 to 1.2 at the last, as the errors saturate. The flow is chaotic, so the instantaneous
   fields decorrelate. (On the $64^2$ grid the coarse targets lie within $8 \times 10^{-6}$ rms
   of the $256^2$ reference in density, measured at the first, fifth and last steps: a third of
   the smallest error and far below the rest, so scoring against the reference changes little.)

What remains legitimate is the pair of coarse runs scored against the $256^2$ reference at short
lead, if their predictions are found to come from a solver. [Issue 126](https://github.com/khegazy/pde_metrics/blob/main/issues/126-forecast-runs-as-a-refinement-sequence.md)
records the numbers and what would settle it; the order is not computed here.
