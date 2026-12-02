# Supersonic flow past a cylinder

!!! note "Simulated: the bow shock, in a window upstream of the body"
    `kinet_supersonic_cylinder` reads a complete NeurDE run of this flow in a window that holds the
    bow shock and leaves out the cylinder and its wake. The wake is not evaluated.

## The problem

A uniform stream at Mach number 1.8 meets a fixed circular cylinder, and a curved bow shock
stands ahead of it. The shock is normal to the stream at the nose, with a pressure ratio of
3.61 there, and weakens into an oblique front along its arc
(`dataset_specs/03_two_dimensional_shocks.md`, Sect. 4.7).

A supersonic stream cannot turn around a blunt body through a shock attached to it, so the
shock stands detached, a short distance ahead of the body. That gap on the centre line, from
the shock to the body's nose, is the *stand-off distance* $\Delta$. On the centre line the
shock is a normal shock: the flow behind it is subsonic and slows to rest at the *stagnation
point* on the nose. Away from the centre line the shock bends back and crosses the stream at
an angle, as an *oblique* shock, which is weaker the further it leans. Every number on this
page is in the solver's units: lengths in cells of the stored $500 \times 300$ grid unless a
sentence names the run's own $2000 \times 1200$ grid, times in steps of the run, and the inflow
has density $\rho_1 = 1$, temperature $T_1 = 0.2$ and pressure $p_1 = \rho_1 T_1 = 0.2$, moving
at $1.8\sqrt{1.4 \times 0.2} = 0.95$ of the run's cells per step
(`docs/datasets/logs/supersonic_cylinder.md`).

## What it tests

It is the repository's test of a shock detector on a real curved front whose strength changes
along its length. Unlike the shocks of the double Mach reflection,
which move ([its page](double_mach_reflection.md)), this front stands still.

The six shock metrics of the repository read one stored pressure field, flag a cell as shocked
when the pressures of its two neighbours along any grid axis differ by at least the ratio
across a normal shock of Mach 1.3, $R = 1.805$ at $\gamma = 1.4$, and compare the flagged set
of a damaged field with that of the reference (`metrics/shock_set_distance/card.md`,
Definition, Eq. 1; spec 03, Sects. 1 and 2). Here they meet a shock made by a solver rather
than written down, with three properties a closed-form step does not have (spec 03, Sect. 2,
constraints 2 and 3; Sect. 4.7):

- **A front of finite width.** The solver's front is about three cells of its own grid wide and
  1.7 to 1.8 cells of the stored grid, so the two-cell pressure ratio the detector reads on the
  centre line, 3.49 to 3.51, is a little below the full jump across the shock, 3.61 (Eq. 1 below).
- **A strength that changes along the front.** The normal part at the nose and the weaker
  oblique arc beside it lie in one field: the two-cell ratio falls from 3.5 on the centre line to
  2.35 to 2.37 near where the front leaves the window.
- **A front that is not aligned with the grid** away from the centre line: it bends back by 33
  cells over the 107 rows from the centre line to where it leaves the window.

| Configuration | What metrics are tested on with it |
|---|---|
| `kinet_supersonic_cylinder` | The shock-set metrics and `persistence_distance` on the steady bow shock of a solver, a curved front whose two-cell pressure ratio exceeds the detector's threshold by 30 to 94% along its whole length in the window; every other metric that runs on a non-periodic grid, on the same front and the smooth subsonic layer behind it |

Spec 03 names the six metrics that share the detector (`shock_mask_overlap`,
`shock_set_distance`, `shock_set_hausdorff`, `shock_set_hausdorff95`, `shock_set_masd`,
`shock_set_baddeley_delta`) and `persistence_distance`, which wants a pressure field with
topology (spec 03, header). The list of every metric run on it is generated at the end of this
page.

## Why this is the right test

- **Its answers at the nose are known.** Across a stationary normal shock in a perfect gas,
  conserving mass, momentum and energy fixes the jump in every quantity from the upstream Mach
  number $M_1$ alone (Ames Research Staff 1953, NACA Report 1135, Eqs. 93, 94, 96 and 100):

  $$\frac{p_2}{p_1} = \frac{2\gamma M_1^2 - (\gamma-1)}{\gamma+1}, \qquad
  \frac{\rho_2}{\rho_1} = \frac{(\gamma+1)M_1^2}{(\gamma-1)M_1^2 + 2}, \qquad
  M_2^2 = \frac{(\gamma-1)M_1^2 + 2}{2\gamma M_1^2 - (\gamma-1)} \tag{1}$$

  $$\frac{p_{t_2}}{p_1} = \left[\frac{(\gamma+1)M_1^2}{2}\right]^{\gamma/(\gamma-1)}
  \left[\frac{\gamma+1}{2\gamma M_1^2 - (\gamma-1)}\right]^{1/(\gamma-1)} \tag{2}$$

  with $p$ the pressure, $\rho$ the density, $M_2$ the Mach number just behind the shock and
  $p_{t_2}$ the stagnation pressure behind it, the pressure the flow reaches when brought to
  rest at the nose (Eq. 2 is the Rayleigh pitot formula). At $M_1 = 1.8$ and $\gamma = 1.4$
  they give $p_2/p_1 = 3.613$, $\rho_2/\rho_1 = 2.3592$, $M_2 = 0.617$ and
  $p_{t_2} = 4.670\,p_1 = 0.934$ (our arithmetic). The run reads $\rho_2/\rho_1$ of 2.351 at
  frames 120, 160 and 200, 0.34 to 0.36% low, and a pressure of 0.9297 at the last fluid node
  ahead of the nose over the same frames, 0.45% below Eq. 2 (the log, 2026-12-01 entry; the earlier
  500 × 300 run at Reynolds number 300 read 1.1 to 1.3% and 0.8 to 0.9% low).
- **Its stand-off distance and shape have a published correlation.** Billig's correlation of
  measured shock shapes gives, for a cylinder of radius $R$ (Billig 1967, as stated by Roohi
  2026, Sect. 5.10.3, Eq. 8),

  $$\frac{\Delta}{R} = 0.386\,\exp\!\left(\frac{4.67}{M_1^2}\right), \qquad
  \frac{R_c}{R} = 1.386\,\exp\!\left[\frac{1.8}{(M_1-1)^{0.75}}\right] \tag{3}$$

  with $R_c$ the shock's radius of curvature at its vertex. At $M_1 = 1.8$, $\Delta = 1.63R$,
  32.6 cells for $R = 20$, and $R_c = 11.6R$, 233 cells (our arithmetic). The run's stand-off,
  36.1 to 36.2 cells from the point of half the pressure jump to the body's first solid node, is
  11% larger; every run of the same problem on grids from 500 × 300 to 2000 × 1200, at Reynolds
  numbers 300 to 1200, gives 36.1 to 38.0 cells (the log), so the difference is neither the grid
  nor the front's width. On an inviscid Euler solution at Mach 2.7, Roohi's shock detectors also
  place the stand-off 8 to 12% above Billig's (Roohi 2026, Sect. 5.10.3). What accounts for the
  11% here has not been established. The vertex is nearly flat on the scale of the window: a
  circle of radius 233 cells departs from its tangent by 1.3 cells 25 rows off the axis (our
  arithmetic), and the measured front is 1.3 to 1.4 cells behind its vertex 20 rows off the axis.
- **It is how the field checks a solver and a shock detector.** The stand-off distance against
  Mach number is the test Bhadauria and Karlin (2023, Sect. V.C, Fig. 7) use to validate a
  kinetic solver of high-speed flow on supersonic flow past a two-dimensional cylinder, and
  Roohi (2026, Sect. 5.10.3) compares the shocks his detectors trace on a cylinder's bow shock
  with Billig's stand-off and shape, a reference that "checks the Euler solution and the
  detector together" and needs no learned mask.
- **The front is isolated and steady.** The window holds one front and none of the body ("The
  window upstream of the body" below), and over the evaluated frames the stand-off moves by 0.04
  cells, so any displacement of the flagged set comes from the damage applied to it, not from the
  reference moving (our reasoning).

**Its limits.** What it does **not** show, measured on the stored file:

- **Where the flagged set ends is set by the window, not by the shock's strength.** The normal
  Mach number of the front, from its local angle, falls from 1.80 on the centre line to 1.59
  where the front leaves the window and stays above 1.5 across the whole domain, well above the
  detector's Mach 1.3; every row of the window that the front crosses is flagged, and the flagged
  set ends at the window's downstream cut (the log, 2026-12-01 entry). So the test of where a
  weakening oblique front drops below the threshold (spec 03, constraint 3; Sect. 4.7) is not
  made here.
- **The front's width is still mostly numerical.** On the solver's own grid the front is about
  3.1 cells wide, roughly four times the Navier–Stokes shock thickness at this viscosity (0.70 to
  0.87 of those cells; the log, 2026-12-01 entry), so the reference is a solver's front, not the
  physical shock structure. On the stored grid it is 1.7 to 1.8 cells wide, which is about as
  thin as a 4 × 4 block mean leaves a front that does not sit on a block edge (our reasoning).
- **It starts from another run.** The run starts from a settled frame of a coarser run at
  Reynolds number 300 and relaxes toward its own state. Over the evaluated frames the window
  still drifts: frame 120 differs from frame 200 by 0.66% of the pressure's spatial standard
  deviation, frame 160 by 0.18% (the log).
- **One state.** The evaluated frames are one state with a slow drift ("The window upstream of
  the body" below); there is one Mach number, one Reynolds number and one run.
- **Not the whole flow.** The wake, the body and the shock's outer arc beyond the window are not
  evaluated, three faces of the window are cuts, and every metric that needs a periodic domain
  is not run.

## How it was generated

It was simulated with NeurDE's compressible lattice-Boltzmann solver, on its branch
`datasets/cylinder-from-frame` at commit `a3b672ba8`, with no uncommitted changes: D2Q9 with two
populations, plain BGK collision (the stabiliser's scales all 2, so it never acts), Levermore's
equilibrium for the energy population, and a lattice shifted by 0.4 along x, NeurDE's moving frame
for the lattice (the log; the configuration's header). NeurDE
([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named kinet; the
configuration names, the reader `kinet_raw` and the data paths keep the old name. That commit
adds the case `flow_around_objects/cylinder_from_frame`, which starts a run from a stored frame of
a coarser run instead of from the uniform stream, because on grids this fine the impulsive start
leaves a near-vacuum behind the body that the solver cannot hold (the log, 2026-11-30 entry).

The run has three stages:

1. **The coarse source.** 4000 steps of the case `flow_around_objects/cylinder` on 1000 × 600
   nodes at Reynolds number 300, plain BGK, from the uniform stream (identity key `0f87a141`,
   NeurDE `e67a1136e`, job 62314809), settled by its last step.
2. **The fine run.** Its step 4000 painted onto 2000 × 1200 nodes (bilinear interpolation, the
   body's cells at rest), then 8000 steps at Reynolds number 1200, saved every 40th step
   (identity key `eb9af790`). The 8000 steps took 579 s on one A100 GPU (job 62348087).
3. **The stored grid.** NeurDE's `coarse_grain` averaged each block of 4 × 4 nodes into one cell
   of a 500 × 300 grid and kept one frame per 40 steps, in 152 s; `python -m
   fmeval.data.convert_kinet` wrote the file this dataset reads.

The owner chose this run, in his words: "Run the cylinder production run under your
recommended: 2000×1200, Re 1200, no stabiliser, started from a settled run" (2026-12-01). It
replaced a 500 × 300 run at Reynolds number 300 with the `piecewise` stabiliser, which he had kept
earlier, and whose bow shock, four cells wide, the shock detector flagged only near the centre
line (the log, 2026-11-30 and 2026-12-01 entries).

The key variables, where each is set (the run's are in its saved configuration,
[`config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_shock/prod_n2000_re1200_bgk/config.yaml),
and its record with the exact command,
[`RUN.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_shock/prod_n2000_re1200_bgk/RUN.txt)):

| Variable | Value | Where it is set |
|---|---|---|
| Code | NeurDE, branch `datasets/cylinder-from-frame` at commit `a3b672ba81911700f7b37c390cbc1e1cd66e392c`, no uncommitted changes | `RUN.txt` of the run |
| Grid of the run | 2000 × 1200 nodes, one cell per unit length | `case.discretization.spatial.grid` on the command |
| Lattice and collision | D2Q9, plain BGK (stabiliser scales 2, 2, 2, last tolerance $10^{30}$), Levermore equilibrium for the energy population, lattice shift 0.4 along x | `case.lattice.shifts` and `case.collision.stabilizer.*` on the command; the case `flow_around_objects/cylinder_from_frame` |
| Gas and flow | $\gamma = 1.4$, Prandtl number 0.71, Mach number 1.8, Reynolds number 1200 on the diameter | `case.physics.parameters` of the case and on the command |
| Inflow state | $\rho = 1$, $T = 0.2$ | `case.physics.parameters.reference` of the case |
| Body | a cylinder of radius 80 nodes centred at (666, 602) on the run's grid, radius 20 centred at (166.5, 150.5) on the stored grid; a no-slip isothermal wall at $T = 0.2$ | `case.obstacles` on the command |
| Boundaries of the run | inlet on the low-x face, Neumann on the other three | `case.boundary_conditions` of the case |
| Start | step 4000 of the 1000 × 600 run `0f87a141` at Reynolds number 300 | `case.initial_conditions.source` and `.step` on the command |
| Record | 8000 steps, saved every 40th | `case.discretization.temporal.grid` and `io.save_every_n` on the command |
| Stored grid | 500 × 300 cells, the mean of each block of 4 × 4 nodes | `task.targets_spatial` of `coarse_grain` |
| Stored frames | the painted start and one frame per 40 steps (the last of each window), 201 frames, the clock NeurDE's convective time, 0.019 per frame | `task.temporal_factor` of `coarse_grain`; `python -m fmeval.data.convert_kinet` |
| Fields | density, velocity, absolute pressure $p = \rho T$ | `fields` and `reader.include_redundant: true` in the configuration |
| Window | x 0 to 143, y 6 to 293, $144 \times 288$ | `reader.window` in the configuration |
| Boundaries declared | `neumann` on both axes | `reader.boundary` in the configuration |
| Evaluated frames | 120, 160 and 200 (steps 4800, 6400 and 8000 of the run) | `time.start: 120`, `time.reduction: 40` in the configuration |

### Configurations

| Configuration | What it is |
|---|---|
| `kinet_supersonic_cylinder` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_supersonic_cylinder.yaml); [solver configuration](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_shock/prod_n2000_re1200_bgk/config.yaml)) | The 2000 × 1200 run (identity key `eb9af790`) stored on 500 × 300 and read in the $144 \times 288$ window upstream of the body, frames 120, 160 and 200, on its stored grid |

The run's record, with the `coarse_grain` step in its subfolder, is in
[`supersonic_cylinder_shock/prod_n2000_re1200_bgk/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_shock/prod_n2000_re1200_bgk);
the coarse source's is in
[`supersonic_cylinder_shock/n1000_re300_bgk/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_shock/n1000_re300_bgk),
beside the exploration's runs that led to this one. The earlier 500 × 300 run's record is in
[`supersonic_cylinder_rerun/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_rerun), with a 1000-step run it
superseded and two 200-step tests of the lattice shift; the configuration of the first,
unfinished run is in
[`supersonic_cylinder/a92b16/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/supersonic_cylinder/a92b16).

### What is on disk

| Run | What it is | Readable here |
|---|---|---|
| `kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-12e2/D2Q9_shape-2000-1200_T-8000_H-eb9af790_cg-500-300.h5` | The run above: NeurDE's compressible lattice-Boltzmann solver (D2Q9, plain BGK), $\gamma = 1.4$, Prandtl number 0.71, Reynolds number 1200, on 2000 × 1200 nodes started from a settled 1000 × 600 run, block-averaged to 500 × 300 (1201 cells wholly inside the cylinder, x 147 to 185, y 131 to 169); the painted start and one frame per 40 steps to step 8000: 201 frames, 965 MB | Yes: `kinet_supersonic_cylinder`, the window below |
| `kinet/.../Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-2000_H-33f78849.h5` | The earlier run, 500 × 300 at Reynolds number 300 with the `piecewise` stabiliser, by NeurDE `perf/cleanup` at `d1cd353b8`: 2000 steps from the uniform stream, saved every 10th, 201 frames, 965 MB | No: read until 2026-12-01, then deleted that day as unused; its record regenerates it |
| `.../Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-1000_H-a92b16.h5` | The first run of the same flow, by an older NeurDE whose commit is not recorded | No: stopped at step 155 of 1000 |

The run was made on 2026-12-01 and converted by `python -m fmeval.data.convert_kinet`: density,
velocity and the absolute pressure, with the painted start as frame 0; the clock is NeurDE's
convective time, which starts at 0 at the painted frame. The stand-off on the centre line is 36.2
cells from frame 100 on and moves by 0.04 cells between frames 120 and 200.

```bash
python evaluate.py dataset=kinet_supersonic_cylinder 'metrics=[shock_set_distance,mse]'
```

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_supersonic_cylinder_dynamics.webm"></video>

*The pressure of `kinet_supersonic_cylinder` in its window, on the $144 \times 288$ cells of the
stored grid that the metrics are tested on: every stored frame (a stride of 1) from frame 120 to
frame 200, steps 4800 to 8000 of the run, 81 frames 40 steps apart shown at eight per second, on
one colour range shared by every frame (0.2 to 0.924); testing uses frames 120, 160 and 200. Made
by `python -m fmeval.cards dynamics kinet_supersonic_cylinder --video pressure`, with the frames
and the colour range in `docs/datasets/_generated/kinet_supersonic_cylinder_dynamics.json`. The
axes count the window's cells, so a row's y in the run is six more. The flow is steady over
these frames, so the video barely changes: the stand-off moves by 0.04 cells.* If the video does
not play (Safari before version 16, or Safari on iOS before 17.4),
[download it](_generated/kinet_supersonic_cylinder_dynamics.webm).

![Pressure at the three evaluated frames](_generated/kinet_supersonic_cylinder_pressure.png)

![Density at the three evaluated frames](_generated/kinet_supersonic_cylinder_density.png)

*Pressure and density at exactly the three frames the metrics score, frames 120, 160 and 200
($t = 2.29$, 3.05 and 3.81 on NeurDE's convective clock, which starts at the painted frame), on
shared colour limits (pressure 0.2 to 0.924, density 1 to 2.87), on the $144 \times 288$ cells of
the window, the grid the metrics are tested on (the configuration sets no coarser analysis grid).
Drawn by `python -m fmeval.cards dynamics kinet_supersonic_cylinder`; the two velocity components
are drawn beside them, and the numbers behind each figure are in the JSON beside it under
`docs/datasets/_generated/`.*

Pressure is shown because it is the field the shock detector reads and its jump across the
shock is larger than the density's (3.6 against 2.4, Eq. 1). The frames before 120, in which the
run relaxes from the coarse run's frame it started from, are not drawn: the video command draws
only a configuration's evaluated frames.

## The window upstream of the body

The cylinder cannot be left in. The solver holds the nodes inside it at $\rho = 1$, $p = 0.2$ and
rest, against a stagnation pressure of about 0.93 just ahead of the nose, so on the whole domain
the shock detector of `shock_set_distance` flags 698 to 699 nodes in each of frames 120, 160 and
200, of which 131 lie within two nodes of the body (74 inside it). The shock-set metrics would
score the body's outline as a shock, and the degradations would blur the wall's jump as if it were
flow. (On the earlier 500 × 300 run, whose detector saw only about 50 cells of the bow shock, 178
of about 230 flagged nodes lay on the body.)

So the dataset reads only a window, by the `kinet_raw` option `window` (cells `[start, stop)` on
each axis; the grid is the window's, its origin the window's first cell): x from 0 to 143 and y
from 6 to 293, a $144 \times 288$ grid ending two nodes ahead of the body. In it the detector
flags the whole bow shock the window holds, 424 to 428 cells from x 109 on the centre line to the
cut at x 143, which the front crosses 108 rows off the axis (rows 42 to 258), every one at least
36 nodes from the body (a `data` test pins this). The window's size makes every axis
of its mirror extension divisible by 16, so the default ladder's coarsening by 8 and 16 runs; on a
$146 \times 300$ window those four levels were dropped.

**What the faces are.** Every face is declared `neumann`, the mirror extension:

- *low x*, the inlet: uniform over its first 60 columns to $5 \times 10^{-7}$, so the mirror is
  the stream itself;
- *both y faces*: six cells inside NeurDE's own Neumann faces, where the flow equals the inflow to
  $3 \times 10^{-6}$, so the mirror is the flow there too;
- *high x*, a cut: two nodes ahead of the body's front face for y 130 to 170, and through the
  shock layer elsewhere. **It is not a boundary of the flow.** A smoothing or shifting degradation
  reads the field reflected about column 143 there instead of the flow beyond it, so within a
  kernel width of the cut a degraded field is not what the same degradation of the whole domain
  would give. `neumann` is chosen because it leaves no jump at the seam; `periodic` would join the
  shock layer ($p$ up to 0.93) to the inflow ($p = 0.2$), a jump the degradations would smear into
  a false shock.

The detector itself pads a field by repeating its edge value and never wraps, so the cut adds no
flagged cell; where the front meets the cut it flags two cells fewer than it does in the same
cells of the whole domain (424 to 428 against 426 to 430). Every metric that needs a periodic domain is not run (12 of the deterministic
panel).

**What part is evaluated.** Frames 120, 160 and 200 (steps 4800 to 8000 of the run). The run
starts from a coarser run's settled frame and relaxes toward its own state, so the window drifts
by a decaying amount: against frame 200, the rms difference over the pressure's spatial standard
deviation is 12% at frame 0, 1.1% at frame 100, 0.66% at frame 120 and 0.18% at frame 160,
falling 0.7- to 0.8-fold every 10 frames (density alike, velocity a quarter of that). The flagged
set holds 420 to 436 cells at every tenth frame from frame 10 on. The evaluated frames are one state with a small
drift, which three frames sample. On the earlier 500 × 300 run, with the same window and frame
count, every metric that runs here took 31 s wall for the three frames on the default ladder and
`persistence_distance` 41 s (login node, 2026-11-27); this run has not been timed.

## Spectral metrics

On its non-square, non-periodic window, every metric that needs a periodic domain is not run;
issue 046 concerns the wavenumber magnitude on non-square grids.

## References

- Ames Research Staff (1953). Equations, tables, and charts for compressible flow. NACA Report
  1135. [NTRS 19930091059](https://ntrs.nasa.gov/citations/19930091059). Read on 2026-11-30 from
  the scanned report: Eqs. 93, 94, 96 and 100 (pp. 618–619).
- Bhadauria, A. and Karlin, I. (2023). High speed flows with Particles on Demand: boundary
  conditions. arXiv preprint, [arXiv:2306.03821](https://arxiv.org/abs/2306.03821). Read via
  ar5iv on 2026-11-30 (Sect. V.C, Fig. 7).
- Billig, F. S. (1967). Shock-wave shapes around spherical- and cylindrical-nosed bodies.
  *J. Spacecraft Rockets* 4(6), 822–823. doi:10.2514/3.28969. **Not opened** (behind a
  paywall): Eq. (3) is cited as Roohi (2026) states it. Its value $\Delta/R = 1.241$ at Mach 2,
  listed as Billig's by Cengizci and Uğur (2026, Table 1), agrees with Eq. (3).
- Cengizci, S. and Uğur, Ö. (2026). A physics-informed SUPG-stabilized finite element framework
  with shock-capturing for simulating inviscid high-speed flows around a cylinder. arXiv
  preprint, [arXiv:2608.14883](https://arxiv.org/abs/2608.14883). Read on 2026-11-30 (Sect. 7.1,
  Table 1).
- Roohi, E. (2026). Task-preserving neural segmentation of overlapping shocks and vortex cores in
  compressible flows. arXiv preprint, [arXiv:2609.17593](https://arxiv.org/abs/2609.17593). Read
  on 2026-11-30 (Sect. 5.10.3, Eq. 8).
