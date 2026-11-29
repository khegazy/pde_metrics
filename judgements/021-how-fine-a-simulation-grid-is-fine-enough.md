# 021 — A simulated reference is "fine enough" when its solver error on the stored grid is below the mildest degradation, and the test differed by kind of flow

**Date:** 2026-11-28. **Made by:** the dataset orchestrator and the four dataset agents that reran
the references, on the branch `build_datasets`. **Reverse with:** choose another test below, rerun
the affected reference on the grid that test calls for (every run's configuration is under
`docs/datasets/logs/kinet_runs/`), update its config, page and log, and edit or delete this file
and its row.

## The question that would have been asked

Kareem's rule of 2026-11-27 is: "I want you to rerun simulations using a finer grid unless you are
sure that the current simulation is sufficiently free from artifacts. If artifacts exist then a
metric might pick up on that artifact rather than the physics and thus our measurement of the
metric's response will be tainted." The rule does not say how free is sufficient, and a second-order
solver never reaches zero error. What test decides that a grid is fine enough?

## The choice

**One comparison, four tests.** In every case the same physical problem was run on N and on 2N
cells per side with kinet's full entropic solver (judgement 020), both were reduced to the stored
grid by kinet's coarse graining (a block mean), and the two were compared on the stored grid. What
"close enough" means was set by the kind of flow, because the flows do not allow the same
comparison:

| Flow | Test applied | Grid chosen | Where the numbers are |
|---|---|---|---|
| Re 5e4 shear layer, a deterministic roll-up | The estimated solver error of every stored field, at every evaluated frame, is below the change the mildest level of each degradation axis makes to that field at that frame. The two noise axes are left out. The error is a Richardson estimate, which assumes the measured factor of about four per halving continues | 2048² (512² and 1024² fail) | `docs/datasets/logs/reynolds_ladder_2d.md`, "The reference rebuilt on a fine grid" |
| Decaying isotropic turbulence, chaotic, same initial field on both grids | (1) the difference falls about fourfold per halving; (2) energy, enstrophy and vorticity flatness within 1%, skewness within 0.05, every shell band within 5% up to the analysis grid's Nyquist wavenumber and 10% up to the stored grid's; (3) at frame 150 the velocity difference is at most a fifth of the mildest *structural* ladder level and the vorticity difference is below it. Later frames are exempt from (3), since chaotic growth and not the grid sets the difference there | 512² (256² fails) | `docs/datasets/logs/decaying_isotropic_2d.md`, section 8 |
| Forced stationary turbulence, chaotic, a different realisation on each grid | Time-mean statistics and the spectrum shell by shell agree within the spread between two realisations on one grid (about 3% per shell), at every shell up to the analysis grid's Nyquist wavenumber | 2048² stored on 1024² | `docs/datasets/logs/forced_turbulence_2d.md`, section 3 |
| Double Mach reflection, shocks | No value more than 1% below the unshocked state; the shock within 0.5 stored cells of its exact position and at most 1.5 cells wide; no non-physical feature above 1%; a negligible difference from the next coarser run | none passes; 960 × 240 stored on 480 × 120 is used as the better of two (issue 151) | `docs/datasets/logs/double_mach_reflection.md`, decisions 6 and 7 |

**Left out of the rule:** runs scored as predictions against an exact solution (Taylor–Green, the
isentropic vortex, the Sod and oblique Riemann sequences) and the deliberately degraded reruns,
whose numerical error is the thing being measured; and the supersonic cylinder, which Kareem
decided stays on 500 × 300 with the `piecewise` stabiliser (`docs/datasets/logs/supersonic_cylinder.md`).

## Evidence and sources

- **A clean spectrum is not evidence of convergence.** The old 256² shear-layer reference had a
  spectral tail at 1e-11 of its peak and an estimated 28% median error in vorticity on its own
  grid; the old 1024² forced run had a tail at 2e-10 and up to fifteen times too little energy
  above shell 300. Both logs give the measurements. Every test above therefore rests on a second
  grid, never on one run's spectrum.
- **The solver is second order in practice.** The difference between successive grids fell by 4.0
  to 4.3 per halving on the shear layer at every time, and by 4.0 to 5.7 in velocity on the
  isotropic sets until chaotic growth takes over.
- **The mildest ladder levels** were read from recorded runs: on the shear layer, 1.5e-3 to 1e-2
  in velocity and 1e-2 to 3.3e-2 in vorticity; on the isotropic sets, 0.011 in velocity and 0.017
  to 0.038 in vorticity for the structural axes.

## What it changes, and what is uneven

- The reference grids are 2048² (shear layer, forced turbulence) and 512² (isotropic sets).
- **The isotropic test is looser than the shear-layer test.** It compares vorticity with the
  mildest structural level only, not with the 1% gain and bias levels. Measured between 512² and
  1024² at frame 150, the isotropic vorticity difference is 0.7%, 1.4% and 1.5% at Re 1.25e4,
  2.5e4 and 5e4, so by the shear-layer test 512² would fail on vorticity at the two higher
  Reynolds numbers and 1024² would be needed. The isotropic agent estimated that at about 36
  GPU-hours, not run. This is the first thing to revisit if a metric's response on the isotropic
  sets looks like it is reading the solver.
- **No reference passes against the noise axes.** Their mildest levels (1e-3 additive, 1e-4
  multiplicative) are below every grid's vorticity error, so a metric's reading at those levels
  is not separated from solver error by this judgement.
- **Withdrawn, not rebuilt:** `kinet_re1e6`, whose 1024² grid differs from 2048² by up to 39%
  in vorticity on the stored grid (Kareem, 2026-11-28; `dataset_specs/BUILD_ORDER.md`,
  decision 19).
