# Decaying two-dimensional isotropic turbulence

!!! note "Simulated; registered as evidence, not yet cited by any metric's page"
    Thirty-one realisations are readable, at three Reynolds numbers, each simulated on $512^2$
    cells and stored on $256^2$, and kinet reruns of fifteen of them, degraded on purpose, are
    scored against them. The six configurations are registered as evidence (`evidence_datasets`
    in `configs/cards/default.yaml`); no metric has been run on them for its page yet.

## The problem

A two-dimensional, weakly compressible, isothermal flow on a doubly periodic square, started
from kinet's random-mode initial condition (`k0: 4`) and left to decay. It is simulated with the
kinet lattice-Boltzmann solver: D2Q9 lattice, entropic BGK collision with kinet's entropic
stabiliser (the Newton solve for the entropic step), in dimensionless units, at Mach number 0.1
and Reynolds numbers $1.25 \times 10^4$, $2.5 \times 10^4$ and $5 \times 10^4$. Every run is
20 000 steps on $512^2$ cells, stored coarse-grained by two in space and in time by kinet's
coarse graining (a block mean over $2 \times 2$ cells, the state at every second step), so it is
read on $256^2$ cells, as 1001 frames, one every 10 coarse steps, ending at dimensionless time
2.2553. $512^2$ was chosen by measuring each Reynolds number against $1024^2$: on the stored grid
energy, enstrophy and vorticity flatness change by at most 0.5%, and every band of shells up to
$|k| = 64$ (the $128^2$ analysis grid) by at most 2.3%, while $256^2$ over-damps the scales near
its grid (it holds 10 to 38% of the energy in the shells 97 to 128). The measurement, the criterion
and where it was marginal are in section 8 of the log. The pressure is not used: this solver stores
it as the gauge $(\rho - 1) c_s^2$, which carries no information beyond the density.

Each realisation is the rerun, on $512^2$, of a realisation of kinet's archive
(`dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, Sect. 4.1: 100 runs per
Reynolds number, each from its own seed, plus one run ten times longer), started from that run's
stored step-0 density and velocity, put on $512^2$ by Fourier interpolation, which adds nothing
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
delete the $512^2$ output) is one job script,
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

Each realisation is one file of 1001 frames, 2.10 GB. Any other converted realisation of the
same Reynolds number is read by naming its identity key, for example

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
converted first to keep the first pass cheap (spec 05, Sect. 4.1), and those ten, with `004ae2`,
are the 31 rerun on $512^2$. The complete runs were identified by
`kinet_rollout_status == "complete"`, `discretization.temporal.grid == 10000` and 1001 saved
steps; the long 100 000-step runs (`6f5a2b`, `bd2304`, `bea170`) and the folders
`visualization` and, at $5 \times 10^4$, `256_simulation` were left out. The ten were drawn
from each Reynolds number's alphabetically sorted keys as the first ten entries of
`numpy.random.default_rng(0).permutation(100)` (NumPy 2.5.1), so the same ten positions are
drawn at each Reynolds number; the runs at different Reynolds numbers are unrelated, so that
correlates nothing. In drawn order:

| Re | Folder under `kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/` | Identity keys |
|---|---|---|
| $1.25 \times 10^4$ | `sys_Re-12p5k_Ma-1en1_sim512` | `c5ccb2`, `6f3450`, `3c2c65`, `10383c`, `f151b4`, `3519ce`, `f3e96c`, `8a91f8`, `ad4dde`, `e81d9c` |
| $2.5 \times 10^4$ | `sys_Re-25k_Ma-1en1_sim512` | `c95586`, `49a8ad`, `2bf18d`, `0789a4`, `e72a16`, `264498`, `eec89d`, `6dd7f2`, `a9446b`, `d89acb` |
| $5 \times 10^4$ | `sys_Re-50k_Ma-1en1_sim512` | `cf7333`, `6729a8`, `3cf779`, `137164`, `f19e41`, `32651c`, `f2f9a7`, `85bd60`, `b73884`, `e47e04` |

The realisation `004ae2` at $2.5 \times 10^4$ was converted first, to test the converter, and
was not drawn. It was rerun with the others and reads as `dataset.trajectory=004ae2`; it is not
part of the subset. Each realisation's step-0 density and velocity on $512^2$, the field its run
started from, is kept in `<folder>_step0/<key>.h5` (the rollout's `initial_conditions` group and
root attributes, 8.4 MB), for the reruns below and for an independent solver started from the same
field (build-order step 25). OpenFOAM was run from these fields on 2026-11-28 but is not a candidate:
its solution did not converge to the criterion the realisations met within the step's budget, and
whether to use it anyway is open (section 9 of the log).

## Degraded solver runs scored against their realisations

Each of the five evaluated realisations of each Reynolds number was rerun by kinet from its own
initial field, changed in one stated way, and the rerun is scored against the realisation as its
prediction. These are solver runs degraded on purpose, the project's own protocol (`CLAUDE.md`,
"Evaluation protocol", steps 1 and 2); no machine-learning model is involved. They are Options B
and C of `dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`, step 20 of
`dataset_specs/BUILD_ORDER.md`. A rerun is chosen with `dataset.reader.candidate=<kind>.h5`:

| Kind | What changed | Grid |
|---|---|---|
| `control` | Nothing: the realisation's own settings and initial field. It reproduces the realisation to the bit | $512^2$ |
| `re0.9`, `re0.75`, `re0.5` | The Reynolds number times 0.9, 0.75 or 0.5, so the viscosity is too large by 1/0.9, 1/0.75 or 2 | $512^2$ |
| `bgk` | Plain BGK collision with the polynomial equilibrium, instead of entropic BGK with the entropic equilibrium | $512^2$ |
| `grid256`, `grid128`, `grid64` | A coarser grid, started from the realisation's stored step-0 fields averaged over $1 \times 1$, $2 \times 2$ or $4 \times 4$ blocks; `grid64` needs `dataset.analysis_resolution=64` | $256^2$, $128^2$, $64^2$ |

The first five run on the realisation's own $512^2$ grid, so each differs from it in one way only;
they are stored on $512^2$ and the harness block-averages them to the analysis grid, as kinet's
coarse graining reduced the realisation. kinet keeps the lattice velocity of a run fixed on every
grid (acoustic scaling), so a $64^2$ run takes 2500 steps where the $512^2$ run takes 20 000, and
the same Reynolds number is the same physical viscosity. The runs are read in cells and solver steps
of the $256^2$ grid (`cell: 1` on the `kinet_raw` reader, which gives a candidate on $N^2$ cells of
$256/N$), so frame $k$ is step $500k$ of the $256^2$ grid for every kind.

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

**What the jobs measured** (`docs/datasets/logs/kinet_runs/isotropic_fine/candidates_checks.txt`):
the relative $L^2$ distance between rerun and realisation, $\lVert a_c - a_r \rVert / \lVert a_r \rVert$
for velocity $u$ and vorticity $\omega$, on the rerun's grid for the coarser kinds and on the
realisation's $256^2$ grid for the $512^2$ ones, median over the five realisations, at the first and
last evaluated frames.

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

Two uncorrelated fields of equal norm are $\sqrt{2} \approx 1.41$ apart in this distance. At every
Reynolds number four orderings hold for all five realisations at every evaluated frame, in velocity
and in vorticity: the control below every degraded rerun, $64^2$ above $128^2$ above $256^2$, and the
distance growing as the Reynolds number falls. The $256^2$ rerun is the grid error that the
realisations of 2026-11-26 carried at Re 1.25e4 and 2.5e4 (section 8 of the log).

**Files.** `kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-<Re>_Ma-1en1_sim512_candidates/<key>/`
holds `reference.h5` and one `<kind>.h5` per kind: 135 files, 14.7 GB. Each holds 21 frames,
the realisation's frames 0, 50, ..., 1000, written by
`docs/datasets/logs/kinet_runs/isotropic_candidates/convert_candidates.py`. `reference.h5` is the
realisation itself at that stride, equal to its full file there; it sits beside the reruns so
that one candidate file name serves every realisation. The evaluated part is frames 3 to 11
(the realisation's 150 to 550), on the $128^2$ grid ($64^2$ for `grid64`). The runs'
configurations, commands and checks are in `docs/datasets/logs/kinet_runs/isotropic_fine/`;
the reasoning and costs in the log, sections 7 and 8.

## The dynamics

![Vorticity at five times over the evaluated period, Re = 5e4](_generated/kinet_hit_re50k_vorticity.png)

*Drawn by `python -m fmeval.cards dynamics kinet_hit_re50k` from five frames spread over the
evaluated period of the default realisation, on the stored grid; density and the two velocity
components, and the two other Reynolds numbers (`kinet_hit_re12p5k`, `kinet_hit_re25k`), are drawn
the same way, and the numbers behind each are in `docs/datasets/_generated/kinet_hit_re*_*.json`.*
