# The OpenFOAM candidate of the isotropic realisations is not made: its runs do not converge to the criterion

**Category:** data generation
**Priority:** low. The `_candidates` datasets already hold seven kinds of kinet rerun, `bgk` among
them (an error from a different numerical scheme); the OpenFOAM candidate would add the only error
from an independent, incompressible solver (`dataset_specs/05_initial_conditions_and_degraded_solver_runs.md`,
Sect. 4.2, Option C; build-order step 25).
**Status:** open (2026-11-28). The runs exist on scratch; whether to use them is with the owner.

## Evidence

OpenFOAM v2406 `pisoFoam` was run from the $512^2$ step-0 velocity of the five evaluated Re 2.5e4
realisations at kinet's viscosity, on $512^2$, with a grid and time-step study on `c95586`
(`docs/datasets/logs/decaying_isotropic_2d.md`, section 9; the outputs in
`docs/datasets/logs/kinet_runs/openfoam_isotropic/checks/`). At frame 150, on the $128^2$ analysis
grid, against the criterion of section 8 of that log (at most 0.0024 in velocity and below 0.024 in
vorticity at Re 2.5e4):

- $512^2$ differs from $1024^2$ by 0.0161 in velocity and 0.0760 in vorticity, and by 0.0105 and
  0.0652 at equal time steps; the difference falls about threefold per halving of the grid;
- halving the time step moves the $512^2$ field by 0.0085 and 0.026, and on $256^2$ the field
  differences fall only 1.55 times per halving of the step (1.13 with `pimpleFoam`'s outer
  correctors);
- energy, enstrophy and vorticity flatness agree with $1024^2$ within 0.7%, skewness within 0.010,
  and every band of shells up to $|k| = 64$ within 1%, but the band 97 to 128 of the stored grid is
  up to 12% high and $512^2$ piles energy up below its own Nyquist wavenumber (1.36 to 1.67 times
  $1024^2$'s in the shells 193 to 256);
- the $512^2$ runs are 0.065 in velocity and 0.21 in vorticity from their realisations (median of
  five), so their own error is roughly a quarter to a third of the candidate's distance (an
  inference from the $1024^2$ comparison).

## Options

1. Accept the five $512^2$ runs as they are and convert them (no compute; `run_job.sh` with
   `CONVERT=1` in `kinet_runs/openfoam_isotropic/`), documenting their own error.
2. Drop the candidate and delete this issue.
3. Run $1024^2$ for the five realisations, about 25 GPU-node hours (measured step cost); projected
   still above the velocity limit at frame 150 (about 0.0035 from the grid part alone), which only a
   $2048^2$ run could show.

The $512^2$ rollouts are on scratch, `/pscratch/sd/k/khegazy/kinet_datasets/openfoam_isotropic/Re-25k/grid512/`,
and are purged with it after about eight weeks; every run is regenerated from the scripts in
`kinet_runs/openfoam_isotropic/`.
