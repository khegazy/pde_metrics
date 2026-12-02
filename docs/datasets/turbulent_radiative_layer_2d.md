# Turbulent radiative mixing layer

!!! note "Simulated; not yet cited by any metric's page"
    One published run is readable. It is not registered as evidence, and its developed-flow
    window is a proposal awaiting a person's decision.

## The problem

Dense cold gas lies below hot dilute gas, and the two slide past each other at a subsonic
speed. The shear rolls the interface up (the Kelvin–Helmholtz instability), the two phases mix,
and the mixed gas at intermediate temperature cools radiatively, so the layer is a turbulent,
compressible, two-phase flow with a stored pressure that is not a function of density. The
problem is that of Fielding et al. (2020), and the data are the 2D set of The Well
(Ohana et al. 2024), simulated with Athena++. The Well's page for the set gives the equations:
the compressible Euler equations with an energy sink,

$$
\partial_t E + \nabla \cdot \big((E + P)\,\mathbf{v}\big) = -\frac{E}{t_\mathrm{cool}},
\qquad E = \frac{P}{\gamma - 1},\quad \gamma = \frac{5}{3},
$$

where $E$ is the energy density, $P$ the pressure, $\mathbf{v}$ the velocity and
$t_\mathrm{cool}$ the cooling time, the one parameter of the set. Nine values are published,
from 0.03 to 3.16; a shorter cooling time removes the mixed gas faster. Every quantity is
dimensionless.

The cooling is not uniform. The Well's paper says the sink "removes thermal energy at a rate
$t_\mathrm{cool}$ which is fastest for intermediate temperatures between the hot and cold phase"
(Ohana et al. 2024, appendix "Dataset Details"), and its dataset card adds that the hot and the
cold gas are each in thermal equilibrium, heating balancing cooling, while the mixed gas is not.
In Fielding et al. (2020, Sect. 3) the cooling curve is a log-normal in temperature peaked at
the mixed temperature $T_\mathrm{mix} = \sqrt{T_\mathrm{hot} T_\mathrm{cold}}$ and about 100
times weaker at $T_\mathrm{hot}$ and $T_\mathrm{cold}$, and $t_\mathrm{cool}$ names the cooling
time of gas at $T_\mathrm{mix}$. The Well does not restate that definition or give the cooling
curve of its 2D runs; that its parameter means the same is our reading.

## What it tests

**No metric is tested on it today.** It is deliberately not registered as evidence: no test of
an existing metric needs it (`dataset_specs/BUILD_ORDER.md`, decision 16; `docs/decisions.md`),
so the list generated at the end of this page says it is not a registered experiment.

It was built as a by-product of step 27 of the build order, the regime data of
`dataset_specs/11_regime_data.md`: the change to the Well reader that maps wall and open
boundaries to `neumann` also made this set readable (the log, "What it is for"). The notes name
what it would bring that the repository's own data lack, all of which are doubly periodic,
weakly compressible and single-fluid (spec 11, Sect. 1):

| Configuration | What it would test, according to the notes |
|---|---|
| `well_radiative_layer_tcool0p32` | Whether a metric survives a non-periodic axis (spec 11, Sect. 1); a strong density contrast, 100 to 1, with mixing driven by shear and drained by cooling; a solver's own pressure, not a function of density, which no run outside the Sod runs had stored when spec 11 was written (Sect. 7); and a two-dimensional pressure field with no shock, on which the shock metrics' false flags and their score for two empty shock sets could be measured (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 2, need (d), and Sect. 4) |

Before a metric could be cited on it, three things would have to exist. A person has to
confirm the window ("The proposed window" below). The configuration has to be registered in
`evidence_datasets` with a claim label (`docs/recipes/add-a-dataset.md`, step 4), which reverses
decision 16. And a metric that reads what the layer is about has to be built: The Well's card
suggests judging a simulator by the mass flux from the hot to the cold phase, the turbulent
velocities and the mass in each temperature bin, and none of these is a metric here. The
variable-density mixing ideas (`docs/ideas/regime_specific/variable_density_mixing.md`) are
written for accelerated (Rayleigh–Taylor and Richtmyer–Meshkov) layers and read volume
fractions, which this set does not store. The no-shock case of need (d) is also available
elsewhere, for example as the frame at $t = 0$ of the Noh problem, which [its page](noh.md)
reads under an override.

## Why this is the right test

- **Its two phases are sharply separated and stay so.** At $t = 0$ the density drops from 100 to
  1 across two rows (read from the file). In Fielding et al.'s rapidly cooling runs the cooling
  keeps the temperature and density profiles steep while the shear velocity profile broadens
  (Sect. 4, Fig. 2). A metric that blurs or displaces the interface is then tested against a
  front that the physics, not only the initial condition, keeps sharp (our reasoning).
- **The mixing has a measurable direction.** The Well's card states a net mass flux from the hot
  to the cold phase. Read from the file for this page, the fraction of cells denser than 50
  grows from 0.333 at $t = 0$ to 0.359 at frame 50 and 0.378 at frame 100 (a count of cells, not
  a mass budget, since gas can cross the open faces).
- **It has no shocks.** Over all 101 frames the largest ratio of the pressures of a cell's two
  neighbours along either axis is 1.25 (read for this page), below the shock detector's 1.805
  (spec 03, Sect. 2), as spec 03 (Sect. 4) expected from the stored pressure's spread.
- **Its developed part is statistically flat.** After frame 50 the fraction of mixed cells and
  the rms vertical velocity fluctuate with no trend ("The proposed window" below).

**Its limits.**

- **One cooling time and one seed.** The source collection holds nine cooling times with ten
  seeds each; the test split on disk holds one run per cooling time, and this configuration reads
  the middle one.
- **The non-periodic axis excludes a large part of the panel.** Thirteen metrics need a periodic
  domain and produce nothing here, the spectral ones among them (the log, "What part is
  evaluated"); on $y$ the degradations act on the field extended evenly across each open face
  ("Grid, boundaries and fields" below).
- **Someone else's solver, whose error this project has not measured.** No finer or coarser run
  of this set exists here to compare with. In Fielding et al.'s three-dimensional runs the total
  cooling converges for cells of $L/128$ or smaller, with $L$ the box width, while coarser runs
  show pressure dips of up to 30% where the cooling peaks (Sect. 4, Fig. 5). This set's cells are
  $1/128$ of its width, but whether the same holds in two dimensions is not known.
- **Short in shear times, and outside the paper's survey.** With the relative speed read from the
  file, 0.081, the shear time $L/v_\mathrm{rel}$ is about 12.4, so the record spans about 13 shear
  times; Fielding et al. run at least 60 (Sect. 3) and average the cooling over 20 to 40
  (Sect. 4). Its Mach number, about 0.06 against the hot sound speed, is below the range 0.1 to
  3.2 that paper surveys (our arithmetic, in the table below). The 2D set is not one of that
  paper's runs, and The Well does not state the paper's dimensionless numbers for it.
- **`persistence_wasserstein` stalls on frame 90** (the log, "What part is evaluated"; issue 144).

## How it was generated

It was not generated by this project. The Well's authors ran it with Athena++ (Stone et al.
2020, as The Well cites it), about 84 seconds on 48 cores per run and 100 CPU hours for all 90,
and stored it on a uniform grid in single precision (The Well's card; Ohana et al. 2024,
appendix "Dataset Details"). Fielding et al. (2020, Sect. 3) describe the setup of their
three-dimensional runs: the two phases in pressure equilibrium and joined smoothly, sheared at
the relative velocity $v_\mathrm{rel}$, and seeded with grid-scale noise and a perturbation one
box long; their vertical boundary holds the density, pressure and streamwise velocity fixed.
The Well says only that its initial conditions are "Analytic, described in the paper", that
the seeding noise varies between runs, and that its $y$ boundary is zero-gradient. That paper controls the flow by three numbers
(Eq. 1): $\xi = t_\mathrm{sh}/t_\mathrm{cool}$, with $t_\mathrm{sh} = L/v_\mathrm{rel}$ the shear
time; the density contrast $\chi = \rho_\mathrm{cold}/\rho_\mathrm{hot}$; and the Mach number
$\mathcal{M} = v_\mathrm{rel}/c_\mathrm{s,hot}$, with $c_\mathrm{s,hot}$ the hot phase's sound
speed. The Well states only $t_\mathrm{cool}$; the contrast and the speeds below were read from
the file's first frame for this page.

| Variable | Value | Source |
|---|---|---|
| Solver, equations | Athena++; Euler with the cooling sink above, $\gamma = 5/3$ | The Well's card, "Equation"; Ohana et al. (2024), appendix "Dataset Details" |
| Cooling time | $t_\mathrm{cool} = 0.32$, one of 0.03, 0.06, 0.1, 0.18, 0.32, 0.56, 1.00, 1.78, 3.16 | The Well's card; the file's attribute `tcool` |
| What $t_\mathrm{cool}$ means | the cooling time of gas at $T_\mathrm{mix}$, where the cooling peaks | Fielding et al. (2020), Sect. 3; for the 2D set, our reading |
| Density contrast $\chi$ | 100: density 100 below $y = 0$ and 1 above it | read from the file, frame 0 |
| Pressure | 1 everywhere at $t = 0$ (pressure equilibrium) | read from the file, frame 0 |
| Shear | $v_x$ about $-0.040$ below and $+0.040$ above, so $v_\mathrm{rel} = 0.081$; small perturbations (rms $v_y$ 0.0048) | read from the file, frame 0, means over $\lvert y \rvert > 0.2$ |
| Mach number $\mathcal{M}$ | about 0.062, with $c_\mathrm{s,hot} = \sqrt{\gamma P/\rho} = 1.29$; 0.62 against the cold phase's sound speed | our arithmetic from the stored density and pressure |
| Grid | $128 \times 384$, uniform, on $[-0.5, 0.5] \times [-1, 2]$ | The Well's card; Ohana et al. (2024), Table 1 |
| Boundaries | periodic in $x$, zero-gradient in $y$ | The Well's card; the file's `bc_type` attributes `PERIODIC` and `OPEN` |
| Runs | 90, ten seeds for each cooling time; the test-split file holds one | The Well's card; the file's attribute `n_trajectories` |
| Stored frames | 101, every 1.597033 from $t = 0$ to 159.7033; solver step $1.36 \times 10^{-2}$ to $1.74 \times 10^{-2}$ | The Well's card; the file's time array |
| File, trajectory | `turbulent_radiative_layer_tcool_0.32.hdf5` of the test split | `path`, `trajectory` in the configuration |
| Fields | `density`, `velocity`, `pressure` | `fields`, `reader.include_redundant: true` |
| Cell size | $1/128$ on both axes | `reader.coordinates_span_domain: true` |
| Evaluated window | frames 50 to 100, every 5th: 11 frames | `time.start: 50`, `time.reduction: 5` |
| Analysis grid | the native $128 \times 384$ | the schema's default |

### Configurations

| Configuration | What it is |
|---|---|
| `well_radiative_layer_tcool0p32` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/well_radiative_layer_tcool0p32.yaml); reader [`fmeval/data/well.py`](https://github.com/khegazy/pde_metrics/blob/main/fmeval/data/well.py)) | The test-split run at $t_\mathrm{cool} = 0.32$, the middle of the nine published values: 101 frames from $t = 0$ to 159.7, saved every 1.597 |

The file is read in place from The Well's test split, through the `well` reader; nothing is
converted. Another cooling time is the same configuration with
`dataset.trajectory=turbulent_radiative_layer_tcool_<value>` and the matching `complexity`
parameter. There is no solver configuration under `docs/datasets/logs/kinet_runs/`, since this
project did not run the solver.

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/well_radiative_layer_tcool0p32_dynamics.webm"></video>

*The density of `well_radiative_layer_tcool0p32`, the published run itself, over the whole
record: every stored frame (a stride of 1) from frame 0 to frame 100, $t = 0$ to 159.7, 101
frames shown at ten per second, on one colour range shared by every frame (0.843 to 109), on
the stored $128 \times 384$ cells, the grid an evaluation of it uses (the configuration sets no
coarser analysis grid); made by
`python -m fmeval.cards dynamics well_radiative_layer_tcool0p32 --video density --override dataset.time.start=0`,
with the frames and the colour range in
`docs/datasets/_generated/well_radiative_layer_tcool0p32_dynamics.json`. The override draws the
roll-up before the evaluated window, which starts at frame 50 ($t \approx 80$) and takes every
fifth frame to frame 100. The axes run from
0, so the plotted $y$ is the domain's $y$ plus 1 and the plotted $x$ its $x$ plus 0.5.* If the
video does not play (Safari before version 16, or Safari on iOS before 17.4),
[download it](_generated/well_radiative_layer_tcool0p32_dynamics.webm).

![Density at five times across the proposed window](_generated/well_radiative_layer_tcool0p32_density.png)

*Frames 50, 60, 75, 85 and 100, five of the eleven in the evaluated window, on the stored
$128 \times 384$ cells. Drawn by `python -m fmeval.cards dynamics well_radiative_layer_tcool0p32`; the numbers behind
it, and the same figure for each velocity component and the pressure, are in
`docs/datasets/_generated/`.* The dense layer (density 100 at $t = 0$) is at the bottom and the
dilute one (density 1) at the top.

## Grid, boundaries and fields

The grid is $128 \times 384$ cells on $[-0.5, 0.5] \times [-1, 2]$. The published coordinate
arrays run from each bound to the other inclusive (128 points from $-0.5$ to $0.5$), but the last
periodic column is the neighbour of the first, not a copy of it, and the cells are square only
if each axis holds $N$ cells of size $L/N = 1/128$ rather than $N - 1$. The configuration sets the
reader option `coordinates_span_domain: true` for this; without it the two axes would get the
unequal spacings $1/127$ and $3/383$.

The file declares $x$ periodic and $y$ `OPEN` (zero-gradient outflow, as The Well's page states).
The reader maps `OPEN`, and the `WALL` type of other Well sets, to `neumann`: on $y$ the
degradations act on the field extended evenly across each end. Metrics that need a periodic
domain are not run on this dataset; in a smoke run `spectrum_l2` and `wasserstein` were skipped
for that reason and `mse` ran on every degradation of the default ladder.

Fields are `density`, `velocity` and `pressure`. The pressure is the solver's own, so the
configuration exposes it (`include_redundant: true`, whose default drops the pressure of the
isothermal lattice-Boltzmann runs). Vorticity is not listed: the spectral curl refuses a grid that is not periodic.

## The proposed window

From frame 0 to frame 50 ($t = 80$) the fraction of cells at intermediate density
($2 < \rho < 50$) grows from 0.003 to 0.045 and the rms vertical velocity from 0.005 to 0.030;
after that both fluctuate, about 0.03 and 0.025, with no trend to the end of the run. The
configuration therefore starts at frame 50. That is an agent's proposal from these two numbers,
for a person to confirm (`docs/recipes/add-a-dataset.md`, step 3). It evaluates every fifth
frame of the window, 11 frames, because the per-frame `mse` values decorrelate over about five
frames (the log, "What part is evaluated").

## What the evaluation sees

On the 64-cell analysis grid (coarsened by two, to $64 \times 192$), the severity calibration
resolves the characteristic scale of density to 20 cells, velocity to 18 and pressure to 7. The
density's energy sits in the lowest modes (half of it at $|k| \le 1$), so the high-pass filters
cannot resolve all their severity levels on it, and several smoothing levels leave the pressure
unchanged. Those numbers come from the first smoke run; the configuration itself evaluates on
the native $128 \times 384$ grid.

## References

- Fielding, D. B., Ostriker, E. C., Bryan, G. L. & Jermyn, A. S. (2020). Multiphase gas and the
  fractal nature of radiative turbulent mixing layers. *Astrophys. J. Lett.* 894, L24.
  <https://ui.adsabs.harvard.edu/abs/2020ApJ...894L..24F>; [arXiv:2003.08390](https://arxiv.org/abs/2003.08390),
  read from its arXiv source on 2026-11-30 (Eq. 1; Sect. 3, the setup, cooling curve and survey;
  Sect. 4 and Figs. 2 and 5). The source The Well cites.
- Ohana, R. et al. (2024). The Well: a large-scale collection of diverse physics simulations
  for machine learning. *NeurIPS*. <https://arxiv.org/abs/2412.00568>, read from its arXiv
  source on 2026-11-30 (Table 1; the appendix "Dataset Details", its subsection on
  `turbulent_radiative_layer_2D`); the set's page,
  <https://polymathic-ai.org/the_well/datasets/turbulent_radiative_layer_2D/>, read 2026-11-26
  for the equations, domain, boundaries and cooling times, and again on 2026-11-30; its card,
  <https://huggingface.co/datasets/polymathic-ai/turbulent_radiative_layer_2D>, read 2026-11-30.
- Stone, J. M., Tomida, K., White, C. J. & Felker, K. G. (2020). The Athena++ adaptive mesh
  refinement framework: design and magnetohydrodynamic solvers. *Astrophys. J. Suppl.* 249, 4.
  doi:10.3847/1538-4365/ab929b. Not opened; named as The Well's bibliography cites it.
