# Double Mach reflection

!!! note "Simulated, with no exact answer"
    `kinet_double_mach_reflection` is one run of NeurDE's finite-volume solver at a large
    viscosity. It is a two-dimensional pattern of several interacting shocks from that solver,
    useful to the metrics that detect and compare shocks; it is not the inviscid benchmark
    picture, and no closed form exists to score it against. The degradation ladder is applied to
    it as to any simulated reference. It says nothing about turbulence.

## The problem

A strong planar shock, at Mach number 10 in a gas with $\gamma = 1.4$, meets a wall at an angle
of 60 degrees. Too strong and too steep to reflect regularly, it forms a pattern of three shocks
meeting at a point, the triple point: the incident shock, the reflected shock curving back over
the shocked gas, and a short Mach stem standing on the wall, with a second, weaker triple point
and a jet of gas along the wall behind it. From each triple point a *slip line* runs back into
the shocked gas (Kemm 2014, Sect. 1 and Fig. 1): a contact surface across which the density and
the tangential velocity jump while the pressure does not. Woodward and Colella (1984)
introduced the configuration to compare schemes, and it remains a standard test of a
shock-capturing method (Kemm 2014).

**Set-up** (Woodward & Colella 1984, Sect. IV, not opened here; as printed by Kemm 2014,
arXiv:1404.6510, Sect. 2, read for `dataset_specs/03_two_dimensional_shocks.md`, Sect. 4.2, and
again for this page). The domain is
$[0, 4] \times [0, 1]$, the wall is the bottom face from $x_0 = 1/6$, and the shock's foot is at
$x_0$ at $t = 0$, so it crosses the row $y$ at

$$
x_s(y, t) = \frac16 + \frac{y + 20t}{\sqrt3}, \tag{1}
$$

a shock moving at speed 10 along its normal (the spec's derivation, which NeurDE's top boundary
uses, `front0` $= 1/6 + 1/\sqrt3$). Kemm does not print this position; Vedral, Rupp and Kuzmin
(2024, Sect. 7.3.3) print both of its standard uses, the initial front $x = 1/6 + y/\sqrt3$ and the
top face's post-shock state for $x < 1/6 + (1 + 20t)/\sqrt3$, which "describe the exact motion of
the initial Mach 10 shock"; these are Eq. (1) at $t = 0$ and at $y = 1$. Ahead of it the gas is
$(\rho, u, v, p) = (1.4, 0, 0, 1)$;
behind it $(8, 7.1447, -4.125, 116.5)$, Kemm's conserved post-shock state
$\rho = 8$, $\rho u = 57.1597$, $\rho v = -33.0012$, $E = 563.544$ in primitive variables (spec 03's
arithmetic; Vedral et al. 2024, Sect. 7.3.3, give the same velocity as $8.25$ at 30 degrees below
the wall). The left face lets in the post-shock gas, the right face is an outflow, the bottom
face holds the post-shock state for $x < 1/6$ and is a reflecting wall beyond, and the top face
holds the exact position of the moving shock, Eq. (1) at $y = 1$, with each state on its side.
Kemm's default grid is $\Delta x = 1/480$ (Kemm 2014, Sect. 3), and the standard final time is
$t = 0.2$.

## What it tests

It is the repository's one reference with several shocks that meet in one field: a straight
incident shock that moves along the wall, a curved reflected shock, a short Mach stem, the triple
points where they meet and the slip lines behind them, of very different strengths
(`docs/datasets/logs/double_mach_reflection.md`, "What it is for"; spec 03, Sect. 4.2). The
supersonic cylinder, by contrast, holds one steady front ([its page](supersonic_cylinder.md)).
Every front here moves, and the pattern grows as it moves (["The dynamics"](#the-dynamics)).

The six shock metrics of the repository read one stored pressure field, flag a cell as shocked
when the pressures of its two neighbours along any grid axis differ by at least the ratio across
a normal shock of Mach 1.3, and compare the flagged set of a damaged field with that of the
reference (`metrics/shock_set_distance/card.md`, Definition, Eq. 1; spec 03, Sect. 1). Spec 03
names what a two-dimensional shock field must give them, and this one gives two of those needs
(spec 03, Sects. 2 and 4.2):

- **Fronts curved and oblique to the grid, which interact** (need (a)): one straight front at 60
  degrees to the wall, a curved reflected shock and a short stem normal to the wall, three fronts
  of different strength meeting at a point.
- **Errors of position and resolution** (need (c), through the ladder's translation and
  resolution levels): every front moves, so a shifted or coarsened field misplaces several fronts
  at once.

It also exposes one of the detector's two untested choices: the detector pools every flagged cell
of several shocks into one set without matching the shocks as objects (spec 03, Sect. 1; the
card's Definition and Limitations), and here the set holds the incident, reflected and stem shocks
together.

| Configuration | What metrics are tested on with it |
|---|---|
| `kinet_double_mach_reflection` | The shock-set metrics and `persistence_distance` on a pattern of several moving, interacting shocks from a solver, with a closed-form position for the incident shock; every other metric that runs on a non-periodic grid, on the same pattern and on the uniform regions between its shocks |

Spec 03 names the six metrics that share the detector (`shock_mask_overlap`,
`shock_set_distance`, `shock_set_hausdorff`, `shock_set_hausdorff95`, `shock_set_masd`,
`shock_set_baddeley_delta`) and `persistence_distance`, which wants a pressure field with
topology (spec 03, header). The list of every metric run on it is generated at the end of this
page.

## Why this is the right test

- **It is a standard test of shock-capturing schemes.** Woodward and Colella (1984) compared
  numerical methods for flows with strong shocks on three test problems (their abstract, read on
  the University of Minnesota's record of the paper; the paper itself was not opened). The double
  Mach reflection is one of them: Kemm (2014, Sect. 1) calls it "a famous test for the quality of
  a Riemann solver", suggested by Woodward and Colella "as a benchmark for Euler codes", and
  Vedral, Rupp and Kuzmin (2024, Sect. 7.3.3) still run it as "the double Mach reflection problem
  of Woodward and Colella" to compare two schemes. So the pattern a metric is tested on is one the
  field already uses to judge how well a method resolves interacting shocks.
- **Part of it is known exactly.** The incident shock above the triple point is the straight front
  of Eq. (1), whose position is known in closed form at every time; its two sides are uniform
  states whose pressure ratio, 116.5, is the Mach-10 normal-shock ratio (spec 03, Sect. 4.2); and
  the gas beyond $x = 3.2$ is the undisturbed pre-shock state at every kept frame. Those parts let
  the run's own error be measured (below).
- **The pattern grows without changing shape.** In the inviscid problem the structure is
  self-similar (Kemm 2014, Sect. 1), and in this run the Mach stem's foot moves along the wall at
  a steady rate (["The dynamics"](#the-dynamics)), so the three evaluated frames hold one pattern
  at three sizes on the grid (the log, "What part is evaluated"). Whether the viscosity changes
  that shape at small scales was not measured.

**Its limits.** At $\mu = 0.01$ this is a viscous flow, and the stored field is the
finest of three runs, not a clean one. The grid of the run, $1920 \times 480$, is the owner's
choice, and he has decided that no finer run of this problem will be made (issue 151; the log,
decision 8); his rule of 2026-11-29 is also that nothing in this repository is simulated above
Reynolds number 5e4 (judgement 021, where he gave it for the turbulence runs). The repository's
test of whether a simulated reference is fine enough (the log, decision 6; judgement 021) has five
parts, and this field passes one of them. At the
stored resolution, at the three evaluated times, with the $960 \times 240$ and the native run in
brackets (the dataset's log, decision 8):

- **No value below the unshocked state: passes.** The field stays above the unshocked state
  (density 1.4, pressure 1) at every one of the run's 3022 saved frames (12 of 2997 frames
  dipped below it on $960 \times 240$, to 1.23).
- **The incident shock within half a stored cell of Eq. (1): fails narrowly.** The incident shock
  trails the exact straight shock of Eq. (1) by 0.28 to 0.65 cells on the rows $y = 0.6$ to $0.9$
  (0.75 to 1.16; 1.4 to 2.2), about half as far with each halving of the cell. A metric that
  locates shocks against the exact front therefore reads up to two thirds of a cell of solver
  error.
- **The incident shock at most 1.5 cells wide: fails, against a threshold set too low.** Its
  density rises from 10 % to 90 % over 1.4 to 1.6 cells (1.4 to 1.8; 1.7 to 2.8), against 0.9 to
  1.6 cells for an exact shock averaged onto these cells: the estimator cannot show a thinner
  shock, so the threshold of 1.5 cells was set below what it can measure (decision 8). The
  field's widest reading, 1.63 cells, is 0.03 cells above the widest an exact shock reads, 1.60,
  so its width is close to, but not within, what an exact shock on this grid would give (our
  reading).
- **No feature absent from the exact solution above 1 %: fails.** Two bands of excess density lie
  in gas the exact solution holds uniform at the post-shock state: one left where the initial
  shock stood, whose top end is the thin feature above the reflected shock near $x = 1.3$,
  $y = 0.5$ to $0.7$ at $t = 0.2$ (1.8 % above the post-shock density 8; 3.3 %; 5.6 %), and one
  trailing the incident shock (2.3 %; 4.8 %; 8.5 %). A detector of features, or a comparison of
  the uniform regions, may respond to the two bands, which are the solver's and not the flow's.
- **A negligible difference from the next coarser run: fails.** The stored field differs from the
  $960 \times 240$ run by 1.5 to 2.6 % (relative L2 in the window, over density, pressure and
  velocity; 2.5 to 4.8 % between the two coarser runs), so its own error is probably of that size.

Bands like these are a known effect of the set-up. Kemm (2014, Sects. 2, 4 and 5) shows that the
standard set-up leaves two numerical artifacts in the shocked gas, one from the shock imposed on
the top face and one from the initial shock, which does not lie along grid lines and so is
under-resolved; smoothing the initial shock does not remove the second (Sect. 5), and he found it
"essentially impossible to get rid of" (Sect. 6). On a grid of $1/120$ his artifacts cannot be
told from the secondary slip line, the weaker of the two (Sect. 2, Fig. 2). The
bands here start at the initial discontinuity and at the imposed top shock (the log, from the
native run's frames, and issue 151), so they are probably the same two artifacts; that is our
reading, from a scheme other than NeurDE's, and was not checked.

The other limits:

- **No exact answer for the whole field.** Only the incident shock and the uniform states are
  known; the reflected shock, the stem, the triple points and the slip lines have no closed form
  here, and the run is viscous where the benchmark is inviscid.
- **Far from the repository's other shocks.** At Mach 10 the pressure spans 1 to several hundred,
  which stresses the detector's positivity, not its threshold (spec 03, Sect. 4.2).
- **One run, three frames.** The frames are three samples of one deterministic pattern, not
  independent samples (the log, "What part is evaluated").
- **Not the whole domain, and no periodic metric.** The window leaves out still gas only, but
  every face is declared `neumann` where none is a zero-gradient face everywhere ("The window, and
  what the faces are" below), and every metric that needs a periodic domain is not run.

## How it was generated

NeurDE's case `double_mach_reflection/default`, run by its finite-volume PonD solver (16 discrete
velocities, NeurDE's DUGKS transport with MP5 reconstruction, Courant number 0.2, an adaptive time
step) to $t = 0.2$, at commit `e67a1136e` of NeurDE's `origin/main`. NeurDE
([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named kinet; the
configuration names, the reader `kinet_raw` and the data paths keep the old name. Its boundaries
are the set-up's: a fixed post-shock state on the left face, zero gradient on the right, on the bottom the fixed state for $x \le 1/6$ and a reflecting wall
beyond, and on the top the moving shock blended over two cells. The case's viscosity is
$\mu = 0.01$ (Prandtl number 0.71); the inviscid benchmark has none.

**The stored field is a $1920 \times 480$ run reduced to $480 \times 120$** (since 2026-11-30, at
Kareem's request). The run took 12 043 steps on cells of $1/480$; NeurDE's coarse graining reduced it
to cells of $1/120$ by a mean over each block of $4 \times 4$ cells, with no averaging in time, and
the frames saved nearest the three evaluated times were kept ($t = 0.0708$, 0.1367 and 0.2). The
block mean is part of the dataset's definition. Two coarser runs of the same problem are kept
beside it, the native $480 \times 120$ run and a $960 \times 240$ run reduced the same way, so the
field has a three-grid sequence. The runs, their commands and checks are archived under
`docs/datasets/logs/kinet_runs/shocks_2d/`.

The key variables, where each is set (the run's are in its saved configuration,
[`config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/dmr_N480_t0p2/config.yaml),
and its record with the exact command of each segment,
[`RUN.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/dmr_N480_t0p2/RUN.txt)):

| Variable | Value | Where it is set |
|---|---|---|
| Code | NeurDE, `origin/main` at commit `e67a1136e8a0312d21070b6ccd48c2de195afa1c`, with no uncommitted changes | `RUN.txt` of the run |
| Domain and grid | $[0, 4] \times [0, 1]$ on $1920 \times 480$ cells of $1/480$ | `case.discretization.spatial` of the case; the grid by `case.discretization.spatial.grid=[1920,480]` on the command |
| Solver | PonD, D2Q16, DUGKS transport, MP5 reconstruction, Courant number 0.2, adaptive time step | `case.solver` and `case.lattice` of the case |
| Gas | $\gamma = 1.4$, dynamic viscosity $\mu = 0.01$, Prandtl number 0.71 | `case.physics.parameters` of the case |
| States and the shock | pre-shock $(1.4, 0, 0, 1)$, post-shock $(8, 7.1447, -4.125, 116.5)$, a 60-degree shock at normal speed 10 | `case.boundary_conditions` of the case |
| Boundaries of the run | left a fixed post-shock state; right zero gradient; bottom the post-shock state for $x \le 1/6$, a reflecting wall beyond; top the moving shock of Eq. (1), blended over two cells | `case.boundary_conditions` of the case |
| Record | $t = 0$ to 0.2, 12 043 steps, every fourth saved (3022 frames) | `case.discretization.temporal` of the case; `io.save_every_n=4` on the command |
| Reduction | a $4 \times 4$ block mean to $480 \times 120$, no averaging in time | NeurDE's `coarse_grain` app, `'++task.targets_spatial=[480,120]' task.temporal_factor=1` |
| Stored frames | the initial condition and steps 4150, 8165, 12043 ($t = 0.070828$, 0.136748, 0.2) | `python -m fmeval.data.convert_kinet ... --times 0.07080358 0.13676752 0.2` |
| Fields | density, velocity, absolute pressure | `fields` and `reader.include_redundant: true` in the configuration |
| Window | cells $x$ 0 to 383 ($x < 3.2$), every $y$: $384 \times 120$ | `reader.window` in the configuration |
| Boundaries declared | `neumann` on both axes | `reader.boundary` in the configuration |
| Evaluated frames | 1 to 3 ($t = 0.071$, 0.137, 0.2) | `time.start: 1` in the configuration |

### Variations of this problem in the repository

| Configuration | What it is | Readable here |
|---|---|---|
| `kinet_double_mach_reflection` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_double_mach_reflection.yaml); [solver configuration](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/shocks_2d/dmr_N480_t0p2/config.yaml)) | The run above, read in the window $x < 3.2$, at $t = 0.071$, 0.137 and 0.2 | Yes, converted (7.4 MB) |

The file is `/global/cfs/cdirs/m4790/Data/kinet/double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2/N480_coarse-480-120.h5`:
the initial condition and steps 4150, 8165 and 12043, density, velocity and the absolute pressure
the solver writes. Beside it, `N240_coarse-480-120.h5` holds the $960 \times 240$ run reduced the
same way (steps 2050, 4054, 5992) and `N120.h5` the native run (steps 1000, 2000, 2967), at the
same three times to within $3.2 \times 10^{-5}$; no configuration reads them. The $960 \times 240$
run was made on the stored run's commit, the native run on NeurDE's branch `perf/cleanup` at commit
`d1cd353b8`, both with no uncommitted changes. Their solver
configurations are archived beside the stored run's, in
[`dmr_N240_t0p2/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/shocks_2d/dmr_N240_t0p2)
and
[`dmr_N120_t0p2/`](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/shocks_2d/dmr_N120_t0p2).

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_double_mach_reflection_dynamics.webm"></video>

*The density of the native $480 \times 120$ run, not of the stored field, in the window that
`kinet_double_mach_reflection` reads: every one of that run's 31 saved frames (a stride of 1),
frames 0 to 30, $t = 0$ to 0.2, 100 steps apart (0.0065 to 0.0094 in time; the last 67 steps,
0.0044), shown at three per second on one colour range shared by every frame (0.455 to 22.2),
drawn from those frames converted to a scratch file under the overrides
`dataset.path=<that file>` and `dataset.time.start=0` by
`python -m fmeval.cards dynamics kinet_double_mach_reflection --video density --override dataset.path=/pscratch/sd/k/khegazy/tmp_dataset_pages/dmr_work/native/N120_every1.h5 --override dataset.time.start=0`,
with the frames, the overrides and the colour range in
`docs/datasets/_generated/kinet_double_mach_reflection_dynamics.json`.* The frame titles name the
configuration because the drawing command does; the field is the coarser run's. It is the same
case, viscosity and boundaries as the stored field, run directly on cells of $1/120$ rather than
on cells of $1/480$ and block-averaged, and its numerical errors are larger: the incident shock
trails Eq. (1) by 1.39 to 2.21 cells instead of 0.28 to 0.65, the two bands of excess density are
about three to four times stronger (5.6 % and 8.5 % against 1.8 % and 2.3 %), and in 5 of its 31
frames a cell falls below the unshocked state (the log, decisions 7 and 8 and the entry of
2026-11-28), each one at the incident shock, within 1.4 cells of Eq. (1) (measured for this page);
the lowest, at $t = 0.130$, sets the bottom of the colour range, 0.455.
The faint lines parallel to the incident shock in the post-shock gas are those bands (our reading
of the frames). At
$t = 0.071$, 0.137 and 0.2 its frames are exactly the file `N120.h5`. If the video does not play
(Safari before version 16, or Safari on iOS before 17.4),
[download it](_generated/kinet_double_mach_reflection_dynamics.webm).

**Why there is no video of the stored field.** The stored file holds three frames, $t = 0.071$,
0.137 and 0.2, and the video command draws only those: three frames at one per second, the
three stills below shown in turn, which does not read as motion (drawn and checked for this page,
not committed). The $1920 \times 480$ run saved 3022 frames, but they were deleted from scratch
once the run was reduced and checked, by the owner's rule for fine-grid output, and so were the
$960 \times 240$ run's; only the native run's saved frames remain, on scratch until it is purged.
A video of the stored field would need the $1920 \times 480$ run made again from its archived
configuration, about 20 node-hours (the log, entry of 2026-11-30), and reduced the same way.

![Density at three times](_generated/kinet_double_mach_reflection_density.png)

![Pressure at three times](_generated/kinet_double_mach_reflection_pressure.png)

*Density and pressure at the three evaluated times, on shared colour limits, in the window read.
Drawn by `python -m fmeval.cards dynamics kinet_double_mach_reflection`; the two velocity
components are drawn beside them, and the numbers behind each figure are in the JSON beside it
under `docs/datasets/_generated/`.* The curved reflected shock, the incident shock entering from
the top, the Mach stem at the right end of the pattern and the jet along the wall grow together.
The foot of the Mach stem moves along the wall at a steady rate, from $x = 0.169$ at $t = 0$ to
1.083 at $t = 0.071$ and 2.766 at $t = 0.2$, so the pattern grows about linearly in time.

## The window, and what the faces are

The dataset reads cells $x$ 0 to 383 ($x < 3.2$) and every $y$, by the `kinet_raw` option `window`.
Beyond $x = 3.2$ the gas is the undisturbed pre-shock state at every kept frame (to
$2 \times 10^{-16}$), so the 96 columns left out would add only a
constant region to every statistic. The window's mirror extension, $768 \times 240$, divides by
16, so every level of the default ladder's coarsening runs.

No face of the run is a zero-gradient face everywhere, but `neumann`, the mirror extension, is the
declaration that adds the least that is false, face by face:

- *Left*, the fixed post-shock inflow: the first three columns hold that state to
  $3 \times 10^{-14}$ in density and velocity and $6 \times 10^{-13}$ in pressure at every kept
  frame, so the mirror is the flow itself.
- *Right*, the cut at $x = 3.2$: inside the still pre-shock gas, so the mirror is exact.
- *Bottom*: for $x > 1/6$ a reflecting wall, where the mirror is exact for density, pressure and
  the tangential velocity, and extends the normal velocity with the wrong sign (a reflecting
  wall makes it odd). A degradation reads that only within its kernel width of the wall; in the
  row of cells next to the wall the normal velocity is at most 0.73, about a sixth of its largest
  value in the window (4.5). For $x < 1/6$, NeurDE holds the post-shock state there; the reflected shock meets the
  bottom near $x = 0.15$, so a few cells near that corner are not the uniform state the mirror
  copies.
- *Top*, the imposed moving incident shock: the mirror reflects the straight shock about $y = 1$,
  a kink at the face that a degradation sees within its kernel width.

`periodic` would join the post-shock inflow to the pre-shock gas, and the wall to the imposed top,
with jumps the degradations would smear into false shocks. A new boundary type is not added: the
two departures above are confined to a kernel width of a face, and a reflecting wall's odd
normal velocity is the open question 1 of `dataset_specs/BUILD_ORDER.md`, whose default is
`neumann`. Every metric that needs a periodic domain is not run (12 of the deterministic panel).

## What the evaluation sees

Measured on the native $480 \times 120$ run, the stored field until 2026-11-28, and not yet
remeasured on the present one: the shock detector of `shock_set_distance` flags 644, 785 and 941 cells of the
reference at the three times, the incident, reflected and stem shocks together, growing with the
pattern; the default ladder resolves its smoothing widths on characteristic scales of 210 to 240
cells (density 240, velocity 210, pressure 214; `data/calibration.csv` of the run below), and the
mildest level of `highpass_ideal` leaves every field unchanged and is excluded. The metric cards'
runs on this dataset were made on that file too, and describe it until they are rerun.
The window is not square, so the spectral degradations' cutoffs are anisotropic (issue 046).

```bash
python evaluate.py dataset=kinet_double_mach_reflection 'metrics=[rmse,shock_set_distance]' \
    paths.results=<results root>
```

The costs measured on a login node, and what part is evaluated and why, are in the dataset's log.

## References

- Woodward, P. & Colella, P. (1984). The numerical simulation of two-dimensional fluid flow with
  strong shocks. *Journal of Computational Physics* 54(1), 115–173.
  <https://doi.org/10.1016/0021-9991(84)90142-6> (metadata only, as recorded in spec 03; the
  set-up is as Kemm prints it). **Not opened**: the publisher's page refused the request
  (2026-11-30). Its abstract was read on the University of Minnesota's record,
  <https://experts.umn.edu/en/publications/the-numerical-simulation-of-two-dimensional-fluid-flow-with-stron/>
  (2026-11-30).
- Kemm, F. (2014). On the proper setup of the double Mach reflection as a test case for the
  resolution of gas dynamics codes. arXiv:1404.6510 (read for `dataset_specs/03`, Sect. 4.2).
  [arXiv:1404.6510](https://arxiv.org/abs/1404.6510), version 2; read in full again on 2026-11-30
  (Sects. 1 to 6, Figs. 1 to 5).
- Vedral, J., Rupp, A. & Kuzmin, D. (2024). Strongly consistent low-dissipation WENO schemes for
  finite elements. arXiv preprint, [arXiv:2407.04646](https://arxiv.org/abs/2407.04646), version 1.
  Read on 2026-11-30 (Sect. 7.3.3, the double Mach reflection's initial and boundary data).
