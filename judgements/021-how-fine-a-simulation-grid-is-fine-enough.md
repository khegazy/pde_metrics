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
| Decaying isotropic turbulence, chaotic, same initial field on both grids | The three-point test: (1) the difference falls about fourfold per halving; (2) energy, enstrophy and vorticity flatness within 1%, skewness within 0.05, every shell band within 5% up to the analysis grid's Nyquist wavenumber and 10% up to the stored grid's; (3) at frame 150 the velocity difference is at most a fifth of the mildest *structural* ladder level and the vorticity difference is below it, later frames exempt since chaotic growth and not the grid sets the difference there. 512² passed it; Kareem then chose 1024² on 2026-11-28 ("run at 1024") so that the shear-layer test also holds where the flow allows, and 1024² was checked against 2048²; on 2026-11-29 he made 1024² the finest grid of these sets, the late-frame divergence being that of a chaotic flow | 1024² stored on 256² (256² fails; 512² passes the three-point test but not the shear-layer one) | `docs/datasets/logs/decaying_isotropic_2d.md`, sections 8 and 10 |
| Forced stationary turbulence, chaotic, a different realisation on each grid | Time-mean statistics and the spectrum shell by shell agree within the spread between two realisations on one grid (about 3% per shell), at every shell up to the analysis grid's Nyquist wavenumber | 2048² stored on 1024² | `docs/datasets/logs/forced_turbulence_2d.md`, section 3 |
| Double Mach reflection, shocks | Each test read against what the exact solution reads on the same cells, so a perfect field reads zero (decision 9, superseding decision 6's thresholds of 1 %, 0.5 and 1.5 cells and "negligible", which had no measured basis; the 1.5 failed the exact shock on half the rows): no value below the unshocked state beyond round-off; the incident shock's lag and its width, each less the exact shock's reading at the same position, zero within two standard errors over the rows 0.6 to 0.9; no non-physical feature the shock detector flags (other metrics: open); the error estimated by Richardson extrapolation from three grids below the mildest level of each non-noise degradation axis, as for the shear layer | 1920 × 480 stored on 480 × 120, Kareem's choice; finer reruns he does not want. It passes the positivity test and the feature test for the shock-set metrics, and fails the others: net lag 0.40 to 0.56 cells, width excess 0.09 to 0.10 cells (± 0.02), estimated error 2.1 to 3.4 %, above the mildest level of 7 of 18 axes (issue 151) | `docs/datasets/logs/double_mach_reflection.md`, decisions 6 to 9 |

**Left out of the rule:** runs scored as predictions against an exact solution (Taylor–Green, the
isentropic vortex, the Sod and oblique Riemann sequences) and the deliberately degraded reruns,
whose numerical error is the thing being measured; and the supersonic cylinder, whose grid is set
by what the shock detector must see rather than by this rule: Kareem first kept it on 500 × 300
with the `piecewise` stabiliser, then on 2026-12-01 chose a 2000 × 1200 run at Re 1200 with no
stabiliser, started from a settled 1000 × 600 run and stored on 500 × 300, so that the bow shock is
thin enough to be flagged (`docs/datasets/logs/supersonic_cylinder.md`).

## Evidence and sources

- **A clean spectrum is not evidence of convergence.** The old 256² shear-layer reference had a
  spectral tail at 1e-11 of its peak and an estimated 28% median error in vorticity on its own
  grid; the old 1024² forced run had a tail at 2e-10 and up to fifteen times too little energy
  above shell 300. Both logs give the measurements. Every test above therefore rests on a second
  grid, never on one run's spectrum.
- **The solver is second order in practice.** The difference between successive grids fell by 4.0
  to 4.3 per halving on the shear layer at every time, and by 4.0 to 5.7 in velocity on the
  isotropic sets until chaotic growth takes over (4.1 and 4.3 in velocity and vorticity at frame 150
  from 512²-1024² to 1024²-2048², 3.4 and 3.2 at frame 550).
- **The mildest ladder levels** were read from recorded runs: on the shear layer, 1.5e-3 to 1e-2
  in velocity and 1e-2 to 3.3e-2 in vorticity; on the isotropic sets, 0.011 in velocity and 0.017
  to 0.038 in vorticity for the structural axes, 0.01 for bias and gain, and 0.0016 to 0.0031 in
  density (`coarsen_bandlimited`, `band_attenuate`).

## What it changes, and what is uneven

- The reference grids are 2048² (shear layer, forced turbulence) and 1024² (isotropic sets).
- **On the isotropic sets the shear-layer test holds early and not late.** Measured between
  1024² and 2048² for one Re 5e4 realisation on the 128² analysis grid, the Richardson estimate of
  1024²'s error (four thirds of the difference) is below the mildest non-noise level of every field
  at frames 150 and 200: at most 0.07, 0.50 and 0.25 of it in velocity, vorticity and density at
  frame 150 (the 1% bias and gain levels for the first two, `coarsen_bandlimited` for density). From
  frame 250 on it reaches those levels (vorticity 1.02 of the gain level at 250, density 0.99 at
  300); at frame 550 it is 3.0, 8.9 and 18 times them. The difference there still falls with the
  grid, by 3.4 in velocity and 3.2 in vorticity per halving (512²-1024² against 1024²-2048²). What
  does hold at every evaluated frame, 550 included, is the single-time statistics: between 1024²
  and 2048², energy, enstrophy and vorticity flatness agree within 0.01%, 0.04% and 0.10%, skewness
  within 0.001, and the energy of every shell band within 0.6% up to the analysis grid's
  wavenumber 64 and 2.4% up to the stored grid's 128. The late 1024² fields are therefore a
  statistically faithful realisation of the flow; the pointwise difference says which trajectory
  it is, and that trajectory drifts from the finer grid's as the flow amplifies small differences
  (a 4e-4 change of the initial field alone grows to 2.2e-2 in velocity by frame 550). The
  three-point test, which exempts the late frames for that reason, passes at 1024² with margins of
  25 in velocity and 4.5 in vorticity at frame 150. Kareem settled the late frames on 2026-11-29:
  "Because this is a chaotic system there will be a divergence unless the resolution becomes very
  fine. Simulating at 1024 is too expensive. Do not simulate above Re=50000, if you want other
  Reynolds numbers the pick smaller ones". The late-frame point-for-point difference is the
  expected divergence of a chaotic flow; no finer isotropic grid will be run to chase it, and
  1024² is the finest grid of these sets.
- **No reference passes against the noise axes.** Their mildest levels (1e-3 additive, 1e-4
  multiplicative) are below every grid's vorticity error, so a metric's reading at those levels
  is not separated from solver error by this judgement.
- **Withdrawn, not rebuilt:** `kinet_re1e6`, whose 1024² grid differs from 2048² by up to 39%
  in vorticity on the stored grid (Kareem, 2026-11-28; `dataset_specs/BUILD_ORDER.md`,
  decision 19).
