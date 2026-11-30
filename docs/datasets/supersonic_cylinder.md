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
page is in the solver's units: lengths in grid cells (nodes), times in solver steps, and the
inflow has density $\rho_1 = 1$, temperature $T_1 = 0.2$ and pressure $p_1 = \rho_1 T_1 = 0.2$,
moving at $1.8\sqrt{1.4 \times 0.2} = 0.95$ cells per step
(`docs/datasets/logs/supersonic_cylinder.md`).

## What it tests

It is the repository's planned test of a shock detector on a real curved front whose flagged
length depends on the detector's threshold. Unlike the shocks of the double Mach reflection,
which move ([its page](double_mach_reflection.md)), this front stands still.

The six shock metrics of the repository read one stored pressure field, flag a cell as shocked
when the pressures of its two neighbours along any grid axis differ by at least the ratio
across a normal shock of Mach 1.3, $R = 1.805$ at $\gamma = 1.4$, and compare the flagged set
of a damaged field with that of the reference (`metrics/shock_set_distance/card.md`,
Definition, Eq. 1; spec 03, Sects. 1 and 2). Here they meet a shock made by a solver rather
than written down, with three properties a closed-form step does not have (spec 03, Sect. 2,
constraints 2 and 3; Sect. 4.7):

- **A front several cells thick.** A lattice-Boltzmann front at Reynolds number 300 is spread
  over three to four cells (the log, "How far the 500 × 300 run is from a finer one"), so the
  two-cell pressure ratio the detector reads is much smaller than the shock's full jump.
- **A strength that changes along the front.** The normal part at the nose and the weaker
  oblique arc beside it lie in one field, so the flagged set ends somewhere along the arc and
  where it ends depends on the threshold.
- **A front that is not aligned with the grid** away from the centre line.

| Configuration | What metrics are tested on with it |
|---|---|
| `kinet_supersonic_cylinder` | The shock-set metrics and `persistence_distance` on the steady bow shock of a solver, a thick front whose two-cell pressure ratio at the nose barely exceeds the detector's threshold; every other metric that runs on a non-periodic grid, on the same front and the smooth subsonic layer behind it |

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
  $p_{t_2} = 4.670\,p_1 = 0.934$ (our arithmetic). The run reads $\rho_2/\rho_1$ of 2.334,
  2.332 and 2.328 at frames 120, 160 and 200, 1.1 to 1.3% low (the log), and a pressure of 0.925
  to 0.927 at the last fluid node ahead of the nose over the same frames, 0.8 to 0.9% below
  Eq. 2 (measured for this page; the log, 2026-11-30 entry).
- **Its stand-off distance and shape have a published correlation.** Billig's correlation of
  measured shock shapes gives, for a cylinder of radius $R$ (Billig 1967, as stated by Roohi
  2026, Sect. 5.10.3, Eq. 8),

  $$\frac{\Delta}{R} = 0.386\,\exp\!\left(\frac{4.67}{M_1^2}\right), \qquad
  \frac{R_c}{R} = 1.386\,\exp\!\left[\frac{1.8}{(M_1-1)^{0.75}}\right] \tag{3}$$

  with $R_c$ the shock's radius of curvature at its vertex. At $M_1 = 1.8$, $\Delta = 1.63R$,
  32.6 cells for $R = 20$, and $R_c = 11.6R$, 233 cells (our arithmetic). The run's stand-off,
  37 cells from the point of half the pressure jump to the body's first solid node, is 13%
  larger; the 1000 × 600 run of the same problem gives 36 to 37 cells (the log), so the
  difference is not the grid. On an inviscid Euler solution at Mach 2.7, Roohi's shock
  detectors also place the stand-off 8 to 12% above Billig's (Roohi 2026, Sect. 5.10.3).
  Which of the viscosity at Reynolds number 300, the thick front or the wall model accounts for
  the 13% here has not been established. The vertex is nearly flat on the scale of the window:
  a circle of radius 233 cells departs from its tangent by 1.3 cells 25 rows off the axis (our
  arithmetic), which is why the flagged cells span only x 107 to 111 over 50 rows (our
  reasoning).
- **It is how the field checks a solver and a shock detector.** The stand-off distance against
  Mach number is the test Bhadauria and Karlin (2023, Sect. V.C, Fig. 7) use to validate a
  kinetic solver of high-speed flow on supersonic flow past a two-dimensional cylinder, and
  Roohi (2026, Sect. 5.10.3) compares the shocks his detectors trace on a cylinder's bow shock
  with Billig's stand-off and shape, a reference that "checks the Euler solution and the
  detector together" and needs no learned mask.
- **The front is isolated and steady.** The window holds one front and none of the body ("The
  window upstream of the body" below), and from step 1200 the stand-off stays at 37 cells, so
  any displacement of the flagged set comes from the damage applied to it, not from the
  reference moving (our reasoning).

**Its limits.** What it does **not** show, measured on the stored file:

- **The flagged set is only the near-normal part, and its end is set by the front's thickness.**
  The largest two-cell pressure ratio in a row is 1.83 to 1.88 on the centre line, 1.78 to 1.79
  30 rows off it and 1.71 40 rows off it, at frames 120 and 200, against the threshold 1.805;
  40 rows off the axis the pressure six cells behind the front is still 3.39 to 3.40 times the
  inflow, and 100 rows off it 2.70 to 2.74 times (measured for this page). So the shock is cut
  off by the detector where the front is still strong, because it is spread over several cells
  (spec 03, constraint 2), rather than where its normal Mach number falls to 1.3 (constraint 3);
  the flagged set is a short, nearly straight segment across the stream, not the curved oblique
  front spec 03's need (a) asks for (our reading of these numbers; the pressure behind an
  oblique front is only a rough measure of its strength).
- **The reference set has almost no margin.** On the centre line the two-cell ratio exceeds
  the threshold by 1.4 to 4.3%, so a damaged field whose front is even slightly smoother may flag
  nothing, and its score then depends on the empty-set conventions of issues 102 and 120 (our
  reasoning; not measured on the ladder).
- **The front's width is mostly numerical.** It narrows by a factor of 0.68 when the cell is
  halved (the log, an inference there), so the reference is a solver's front, not the physical
  shock structure.
- **One state.** The evaluated frames are one state with a slow drift ("The window upstream of
  the body" below); there is one Mach number, one Reynolds number and one run.
- **Not the whole flow.** The wake, the body and the shock's outer arc beyond the window are not
  evaluated, three faces of the window are cuts, and every metric that needs a periodic domain
  is not run.

## How it was generated

It was simulated with NeurDE's compressible lattice-Boltzmann solver, on its branch
`perf/cleanup` at commit `d1cd353b8`: D2Q9 with two populations, entropic BGK collision with the
`piecewise` stabiliser, and a lattice shifted by 0.4 along x, NeurDE's moving frame for the
lattice (the log; the configuration's header). NeurDE
([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named kinet; the
configuration names, the reader `kinet_raw` and the data paths keep the old name. The 2000-step
run took 183 s on one A100 GPU (job 62103249). The owner decided the grid and the solver for this
case, in his words: "For the supersonic cylinder, use the config that
currently exists. You can use the piecewise stabiliser here." and "For the supersonic cylinder,
the 500×300 grid is sufficient" (the log). The full entropic stabiliser does not run this case,
and a 1000 × 600 run of the same problem is compared with this one in the log.

The key variables, where each is set (the run's are in its saved configuration,
[`config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_rerun/cyl_m1p8_re300_T2000/config.yaml),
and its record with the exact command,
[`RUN.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_rerun/cyl_m1p8_re300_T2000/RUN.txt)):

| Variable | Value | Where it is set |
|---|---|---|
| Code | NeurDE, branch `perf/cleanup` at commit `d1cd353b83e994376d2c4476c968e82bca823f5f`; whether its tree had uncommitted changes is not recorded | `RUN.txt` of the run |
| Grid | 500 × 300 nodes, one cell per unit length | `case.discretization.spatial` of the case `flow_around_objects/cylinder` |
| Lattice and collision | D2Q9, entropic BGK, `piecewise` stabiliser (scales 2.0, 1.905, 1.481; tolerances 0.01, 0.1, 1.0), lattice shift 0.4 along x | `case.lattice.shifts` and `case.collision.stabilizer.*` on the command |
| Gas and flow | $\gamma = 1.4$, Prandtl number 0.71, Mach number 1.8, Reynolds number 300 on the diameter | `case.physics.parameters` of the case |
| Inflow state | $\rho = 1$, $T = 0.2$ | `case.physics.parameters.reference` of the case |
| Body | a cylinder of radius 20 centred at (166.5, 150.5), a no-slip isothermal wall at $T = 0.2$ | `case.obstacles` of the case |
| Boundaries of the run | inlet on the low-x face, Neumann on the other three | `case.boundary_conditions` of the case |
| Record | 2000 steps from the uniform stream, saved every 10th | `case.discretization.temporal.grid` and `io.save_every_n` on the command |
| Stored frames | the initial condition and every 10th step, 201 frames | `python -m fmeval.data.convert_kinet` ("What is on disk" below) |
| Fields | density, velocity, absolute pressure $p = \rho T$ | `fields` and `reader.include_redundant: true` in the configuration |
| Window | x 0 to 143, y 6 to 293, $144 \times 288$ | `reader.window` in the configuration |
| Boundaries declared | `neumann` on both axes | `reader.boundary` in the configuration |
| Evaluated frames | 120, 160 and 200 | `time.start: 120`, `time.reduction: 40` in the configuration |

### Configurations

| Configuration | What it is |
|---|---|
| `kinet_supersonic_cylinder` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_supersonic_cylinder.yaml); [solver configuration](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_rerun/cyl_m1p8_re300_T2000/config.yaml)) | The 500 × 300 run (identity key `33f78849`) read in the $144 \times 288$ window upstream of the body, frames 120, 160 and 200, on its native grid |

The folder of the run's record,
[`supersonic_cylinder_rerun/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/supersonic_cylinder_rerun),
also holds a 1000-step run that the 2000-step one supersedes and two 200-step tests of the
lattice shift, none of them converted; the configuration of the first, unfinished run is in
[`supersonic_cylinder/a92b16/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/supersonic_cylinder/a92b16).

### What is on disk

| Run | What it is | Readable here |
|---|---|---|
| `kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-2000_H-33f78849.h5` | NeurDE's compressible lattice-Boltzmann solver (D2Q9, entropic BGK), $\gamma = 1.4$, Prandtl number 0.71, Reynolds number 300, on 500 × 300 nodes; a cylinder of radius 20 nodes centred at (166.5, 150.5) (1257 solid nodes, centre node (166, 150)); inlet on the low-x face, Neumann on the other three; 2000 steps from the uniform stream $\rho = 1$, $T = 0.2$, saved every 10th step: 201 frames, 965 MB | Yes: `kinet_supersonic_cylinder`, the window below |
| `.../D2Q9_shape-500-300_T-1000_H-a92b16.h5` | The first run of the same flow, by an older NeurDE whose commit is not recorded | No: stopped at step 155 of 1000 |

The complete run was made on 2026-11-27 (`docs/datasets/logs/kinet_runs/supersonic_cylinder_rerun/cyl_m1p8_re300_T2000/`)
and converted by `python -m fmeval.data.convert_kinet`: density, velocity and the absolute
pressure, with the initial condition as frame 0; the clock is NeurDE's convective time,
0.0019 per step. The bow shock's stand-off on the centre line is 37 cells and steady from about
step 1200, so frames 120 to 200 (81 frames) are the settled flow.

```bash
python evaluate.py dataset=kinet_supersonic_cylinder 'metrics=[shock_set_distance,mse]'
```

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_supersonic_cylinder_dynamics.webm"></video>

*The pressure of `kinet_supersonic_cylinder` in its window over the settled flow: every stored
frame (a stride of 1) from frame 120 to frame 200, steps 1200 to 2000, 81 frames 10 steps apart
shown at eight per second, on one colour range shared by every frame (0.2 to 0.916); made by
`python -m fmeval.cards dynamics kinet_supersonic_cylinder --video pressure`, with the frames and
the colour range in `docs/datasets/_generated/kinet_supersonic_cylinder_dynamics.json`. The axes
count the window's cells, so a row's y in the run is six more. The flow is steady over these
frames, so the video barely changes: the bow shock creeps upstream by about one cell over the 81
frames.* If the video does not play (Safari before version 16, or Safari on iOS before 17.4),
[download it](_generated/kinet_supersonic_cylinder_dynamics.webm).

Pressure is shown because it is the field the shock detector reads and its jump across the
shock is larger than the density's (3.6 against 2.4, Eq. 1). The start-up before frame 120,
in which the shock forms and moves out to its stand-off, is not drawn: the video command draws
only a configuration's evaluated frames.

## The window upstream of the body

The cylinder cannot be left in. The solver holds the nodes inside it at $\rho = 1$, $p = 0.2$ and
rest, against a stagnation pressure of about 0.93 just ahead of the nose, so on the whole domain
the shock detector of `shock_set_distance` flags 227 to 234 nodes in each of frames 120, 160 and
200, of which 178 lie within two nodes of the body (90 inside it), against about 50 on the bow
shock. The shock-set metrics would mostly score the body's outline, and the degradations would
blur the wall's jump as if it were flow.

So the dataset reads only a window, by the `kinet_raw` option `window` (cells `[start, stop)` on
each axis; the grid is the window's, its origin the window's first cell): x from 0 to 143 and y
from 6 to 293, a $144 \times 288$ grid ending two nodes ahead of the body. In it the detector
flags only the normal part of the bow shock, 45 to 56 cells at x 107 to 111 and y 125 to 175, every
one at least 38 nodes from the body (a `data` test pins this). The window's size makes every axis
of its mirror extension divisible by 16, so the default ladder's coarsening by 8 and 16 runs; on a
$146 \times 300$ window those four levels were dropped.

**What the faces are.** Every face is declared `neumann`, the mirror extension:

- *low x*, the inlet: uniform over its first 60 columns to $2 \times 10^{-13}$, so the mirror is
  the stream itself;
- *both y faces*: six cells inside NeurDE's own Neumann faces, where the flow equals the inflow to
  $3 \times 10^{-5}$, so the mirror is the flow there too;
- *high x*, a cut: two nodes ahead of the body's front face for y 130 to 170, and through the
  shock layer elsewhere. **It is not a boundary of the flow.** A smoothing or shifting degradation
  reads the field reflected about column 143 there instead of the flow beyond it, so within a
  kernel width of the cut a degraded field is not what the same degradation of the whole domain
  would give. `neumann` is chosen because it leaves no jump at the seam; `periodic` would join the
  shock layer ($p$ up to 0.93) to the inflow ($p = 0.2$), a jump the degradations would smear into
  a false shock.

The detector itself pads a field by repeating its edge value and never wraps, so the cut adds no
flagged cell. Every metric that needs a periodic domain is not run (12 of the deterministic
panel).

**What part is evaluated.** Frames 120, 160 and 200 (steps 1200 to 2000). The flow is settled
from step 1200, but not frozen: the bow shock creeps upstream by about one cell over the 81
settled frames, and frame 120 differs from frame 200 by 9% of the pressure's spatial standard
deviation (frame 160 by 2.5%). The settled frames are one state with a slow drift, which three
frames sample. Every metric that runs here takes 31 s wall for the three frames on the default
ladder, `persistence_distance` 41 s (login node, 2026-11-27).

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
