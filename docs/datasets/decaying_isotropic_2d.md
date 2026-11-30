# Decaying two-dimensional isotropic turbulence

!!! note "Simulated; registered as evidence, not yet cited by any metric's page"
    Eighteen realisations are readable, at three Reynolds numbers, each simulated on $1024^2$
    cells and stored on $256^2$, and kinet reruns of fifteen of them, degraded on purpose, are
    scored against them. The six configurations are registered as evidence (`evidence_datasets`
    in `configs/cards/default.yaml`); no metric has been run on them for its page yet.

## The problem

A two-dimensional, weakly compressible, isothermal flow on a doubly periodic square, started
from kinet's random-mode initial condition (`k0: 4`) and left to decay. It is simulated with the
kinet lattice-Boltzmann solver: D2Q9 lattice, entropic BGK collision with kinet's entropic
stabiliser (the Newton solve for the entropic step) and entropic equilibrium, in dimensionless
units, at Mach number 0.1 and Reynolds numbers $1.25 \times 10^4$, $2.5 \times 10^4$ and
$5 \times 10^4$. Every run is 40 000 steps on $1024^2$ cells, stored coarse-grained by four in space
and in time by kinet's coarse graining (a block mean over $4 \times 4$ cells, the state at every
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

Each realisation is the rerun, on $1024^2$, of a realisation of kinet's archive
(`dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, Sect. 4.1: 100 runs per
Reynolds number, each from its own seed, plus one run ten times longer), started from that run's
stored step-0 density and velocity, put on $1024^2$ by Fourier interpolation, which adds nothing
above the stored grid's highest wavenumber. So a realisation keeps its archive key and its initial
field. The archived runs themselves (simulated on $256^2$ at the two lower Reynolds numbers), as
converted on 2026-11-26 into `sys_Re-<Re>_Ma-1en1/`, stay on CFS but no configuration reads them.

kinet writes these runs in a grouped layout that no reader here opens. Each coarse-grained tier is
rewritten into the flat layout of `kinet_re5e4` by

```bash
python -m fmeval.data.convert_kinet <tier>/rollout_coarse-256-256.h5 <data>/<key>.h5
```

which restores the initial condition as frame 0, keeps the saved coarse steps 10, 20, ..., 10000
and takes the clock from kinet's `time_convection`; it reads every converted file back with the
`kinet_raw` reader before keeping it. The whole chain (simulate, coarse-grain, thin, convert, check,
delete the $1024^2$ output) is one job script,
`docs/datasets/logs/kinet_runs/isotropic_candidates/run_realisations_job.sh`.

## Variations of this problem in the repository

| Configuration | What it is |
|---|---|
| `kinet_hit_re12p5k` | One realisation at $\mathrm{Re} = 1.25 \times 10^4$, by default the first drawn below |
| `kinet_hit_re25k` | One realisation at $\mathrm{Re} = 2.5 \times 10^4$, by default the first drawn below |
| `kinet_hit_re50k` | One realisation at $\mathrm{Re} = 5 \times 10^4$, by default the first drawn below |
| `kinet_hit_re12p5k_candidates` | A kinet rerun of one realisation at $\mathrm{Re} = 1.25 \times 10^4$, degraded on purpose, scored against it (below) |
| `kinet_hit_re25k_candidates` | The same at $\mathrm{Re} = 2.5 \times 10^4$ |
| `kinet_hit_re50k_candidates` | The same at $\mathrm{Re} = 5 \times 10^4$ |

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
configurations read. The other 13 (the twelve in the last column and `004ae2`) exist only as the
$512^2$ files in `sys_Re-<Re>_Ma-1en1_sim512/`, which no configuration reads. Kareem decided on
2026-11-29 that they are not rerun on $1024^2$, which he judged too expensive (log, section 10).
In drawn order:

| Re | Folder under `kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/` | On $1024^2$ (readable) | Only on $512^2$ |
|---|---|---|---|
| $1.25 \times 10^4$ | `sys_Re-12p5k_Ma-1en1_sim1024` | `c5ccb2`, `6f3450`, `3c2c65`, `10383c`, `f151b4`, `3519ce`, `f3e96c`, `8a91f8` | `ad4dde`, `e81d9c` |
| $2.5 \times 10^4$ | `sys_Re-25k_Ma-1en1_sim1024` | `c95586`, `49a8ad`, `2bf18d`, `0789a4`, `e72a16` | `264498`, `eec89d`, `6dd7f2`, `a9446b`, `d89acb` |
| $5 \times 10^4$ | `sys_Re-50k_Ma-1en1_sim1024` | `cf7333`, `6729a8`, `3cf779`, `137164`, `f19e41` | `32651c`, `f2f9a7`, `85bd60`, `b73884`, `e47e04` |

The realisation `004ae2` at $2.5 \times 10^4$ was converted first, to test the converter, and
was not drawn. It was rerun on $512^2$ with the others but not on $1024^2$, so it is one of the 13
that exist only in the $512^2$ folders; it is not part of the subset. Each realisation's step-0 density and velocity on $1024^2$, the field its run
started from, is kept in `<folder>_step0/<key>.h5` (the rollout's `initial_conditions` group and
root attributes, 25 180 184 bytes each), for the reruns below and for an independent solver started from the
same field (build-order step 25); the same field on $512^2$, from the superseded $512^2$ runs, stays
in `sys_Re-<Re>_Ma-1en1_sim512_step0/`; at Re $2.5 \times 10^4$ the OpenFOAM candidate below started
from it.

## Degraded solver runs scored against their realisations

Each of the five evaluated realisations of each Reynolds number was rerun by kinet from its own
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

The first five run on the realisation's own $1024^2$ grid, so each differs from it in one way only.
They and `grid512` are stored on their own grids, and the harness block-averages them to the
analysis grid, as kinet's coarse graining reduced the realisation. kinet keeps the lattice velocity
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
on $512^2$ cells from the same $512^2$ step-0 velocity as `grid512`, at kinet's viscosity in the same
units and on the same clock (build-order step 25). Its error is a solver-to-solver discrepancy that no
degradation operator imitates: an incompressible solution against a weakly compressible one, from a
different discretisation. Kareem chose to use the $512^2$ runs (2026-11-29); they are not converged
by the criterion the realisations met, and that is part of what they measure (log, sections 9 and
11). Each run was written in kinet's layout, reduced to $256^2$ by kinet's coarse graining (block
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

## The dynamics

![Vorticity at five times over the evaluated period, Re = 5e4](_generated/kinet_hit_re50k_vorticity.png)

*Drawn by `python -m fmeval.cards dynamics kinet_hit_re50k` from five frames spread over the
evaluated period of the default realisation, on the stored grid; density and the two velocity
components, and the two other Reynolds numbers (`kinet_hit_re12p5k`, `kinet_hit_re25k`), are drawn
the same way, and the numbers behind each are in `docs/datasets/_generated/kinet_hit_re*_*.json`.*
