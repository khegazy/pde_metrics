# Forced stationary two-dimensional turbulence

!!! note "Simulated; registered as evidence, not yet cited by any metric's page"
    One NeurDE run on $2048^2$ stored on $1024^2$, readable as `kinet_forced_re40k` and registered as evidence
    (`evidence_datasets` in `configs/cards/default.yaml`). No metric has been run on it for its
    page yet. It is the repository's first statistically stationary flow: every other flow
    here decays.

## The problem

A two-dimensional, weakly compressible, isothermal flow on a doubly periodic square of
$1024^2$ cells, driven by a random force confined to a shell of wavenumbers and held in a
statistically steady state by a linear drag. In two dimensions energy injected at a forcing
scale moves to larger scales (the *inverse cascade*) while enstrophy, the mean squared
vorticity, moves to smaller ones (the *direct cascade*); without a drag the energy would pile
up at the box scale and grow without bound (`dataset_specs/04_forced_stationary_turbulence.md`,
Sect. 1, citing Chertkov et al. 2007). The drag removes energy at large scales so that the flow
reaches a steady state with both ranges present. *Statistically stationary* means that every
average over the flow, such as its energy, its spectrum or the distribution of its velocity
differences, stays the same over time while the field itself keeps changing.

## What it tests

It is the setting in which the metrics of spectra, spectral fluxes, increments and tails are
defined by their own fields (spec 04, Sect. 1). Each of them comes from a field that defines
it on stationary turbulence with a scaling range: a spectrum drawn against $k^{-5/3}$ and
$k^{-3}$ and compensated to read a plateau (`metrics/spectrum_l2/card.md`, "How its field
reports it"); a flux $\Pi(k)$ normalised by the injection rate, with a plateau and a sign change
at the forcing scale (`metrics/spectral_energy_flux/card.md`, same section); the flatness of
increments against separation in units of the dissipation and integral scales
(`metrics/increment_flatness/card.md`; issue 128); and an exceedance rate against a threshold
set on a separate base period (`proposals/EXP-tail_exceedance-base-period-climatology.md`).
Every other flow in the repository decays, so no metric could yet be shown reading the
statistic its field defines on stationary turbulence with a scaling range (spec 04, Sect. 1;
the log, section 1).

| Configuration | What metrics are tested on with it |
|---|---|
| `kinet_forced_re40k` | The forward and inverse cascades of forced two-dimensional turbulence held stationary by a drag: the spectrum on each side of the forcing scale, the sign and size of the energy flux, increments at separations stated against the forcing and integral scales, and tails against a base period of the same flow |

What it serves, from its log (section 1) and build-order step 22
(`dataset_specs/BUILD_ORDER.md`, Option B-dc of spec 04):

- the eight spectral, increment and tail metrics spec 04 names (`spectrum_l2`,
  `spectral_energy_flux`, `increment_w1`, `increment_w1_by_separation`, `increment_flatness`,
  `energy_distance`, `tail_index`, `tail_exceedance`), each as one more experiment of the
  degradation ladder, and, like every registered dataset, every other metric that can run on
  its fields (the generated list at the end of this page);
- the data half of `proposals/EXP-tail_exceedance-base-period-climatology.md` (a base period is
  on disk; the harness half is issue 095);
- the forced data that issue 085's two-dimensional cascade checks wait on (the checks are not
  built);
- physical scales in cells for issue 128 (forcing scale 32 cells, integral scale 141 cells,
  native grid);
- the weakly compressible, forced, dual-cascade part of
  `proposals/EXP-spectral_energy_flux-forced-2d-compressible-flux-loop.md`, not its compressible
  Mach 0.3 to 0.5 case.

## Why this is the right test

- **Its statistics do not drift.** After the spin-up the kinetic energy has a standard
  deviation of 1.0% of its mean ("What this run shows" below), so every evaluated frame is a
  sample of one and the same flow. On a decaying flow the frames of a window are samples of
  different flows: on the decaying shear layer of `kinet_re5e4` the vorticity variance fell to
  0.70 of its value between steps 5000 and 9000 (as recorded in the docstring of
  `degradations/random_large_translation/degradation.py`). That a stationary reference
  makes a time average of a statistic, and a threshold set on one period and applied to
  another, mean the same thing throughout the window is our reasoning, not a cited result.
- **Its answers are known in advance.** The laws of the dual cascade fix, for incompressible
  forced two-dimensional turbulence with a friction, the slope of the spectrum on each side of
  the forcing scale, the sign and size of each flux and the third-order structure function
  ("What the dual cascade predicts" below), and spec 04 (Sect. 2) lists them as what the dataset
  must provide. The friction is what makes a stationary state possible: in the words of
  Boffetta and Musacchio (2010, text after Eq. 1), it "removes energy at large scales in order to
  reach a stationary state".
- **Its scales are known in cells.** The forcing shell fixes the forcing scale at 32 stored
  cells and the measured integral scale is 141 cells, so an increment separation can be stated
  against a physical scale (issue 128).
- **Its grid adds no artifact of its own** at any shell the stored file holds ("How fine the grid
  is" below), so a metric reads the physics, not the discretisation.
- **It is how learned surrogates of turbulence are judged.** Kochkov et al. (2021, *PNAS*
  118(21), e2101784118, Sect. III) test their learned solver on two-dimensional Kolmogorov flow
  forced by $\sin(4y)$ with a drag $-0.1\,\mathbf u$, "a velocity dependent drag preventing
  accumulation of energy at large scales". Because the prediction loses its correlation with
  the reference, which "is expected due to the chaotic nature of turbulent flows"
  (Sect. III.A.1), they compare energy spectra averaged over a later window "when all solutions
  have decorrelated with the reference solution" (Fig. 2c caption). That comparison is the job
  the spectral and distributional metrics do here, and it needs a reference whose statistics
  hold still over the window (our reasoning).

**Its limits.** What it does **not** show, measured on the stored file:

- The inverse range is under a decade (shells 6 to 28) and its slope, $-1.52$, is shallower
  than $-5/3$. The direct range is short and steep, $-4.50$; it is a friction-steepened range at
  this resolution, not a $k^{-3}$ one.
- The arrest scale ("What the dual cascade predicts" below), with the measured rates, is 1112 cells, larger than the box (1024
  cells), so the friction does not arrest the cascade inside the domain; the spectrum peaks at
  shell 4 instead. No condensate (a box-size vortex pair) forms over the record, though the
  energy in the lowest shells is 16% higher in the second half of the window than in the first.
- It is weakly compressible: local Mach numbers reach 0.39 and the density varies by 6.7%
  below and 2.4% above its mean. How much that moves the incompressible laws above has not been
  quantified. It is not the Mach 0.3 to 0.5 compressible flux loop of
  `proposals/EXP-spectral_energy_flux-forced-2d-compressible-flux-loop.md`, and it has no shocks.
- The stored pressure is the solver's gauge $(\rho - 1)c_s^2$, which carries nothing beyond the
  density, so it is not converted (issue 101); no shock metric runs here.
- The constants $C$ and $S_3$ have not been measured on it. The energy flux is negative below
  the forcing shell and of the drag's size, but grows in magnitude up to the forcing shell
  ($-6.9$, $-12.2$, $-14.9$ and $-16.4 \times 10^{-8}$ per step at shells 8, 16, 24 and 29,
  against $\epsilon_\alpha = 15.5 \times 10^{-8}$) instead of standing on a plateau; that is an
  observation in issue 150, not a check the evaluation runs.

It is also one realisation, with no second forcing seed, and two of the checks it was built
for wait on the harness: a threshold set from the base period (issue 095) and the flux read
against the injection and drag rates (issue 150). `persistence_wasserstein` did not finish one
frame of the ladder within 900 s even on a $64^2$ grid, so it is not run here (the log,
section 3; issue 144).

## How it was generated

It was simulated with the NeurDE lattice-Boltzmann solver, on its branch `datasets/forced-drag`
at commit `6126d8d4b` (below), on a $2048^2$ grid and stored **block-averaged to $1024^2$** by
NeurDE's coarse graining (each stored cell the mean of $2 \times 2$ cells of the run), so that the
stored grid carries no numerical artifact of its own (see "How fine the grid is" below). NeurDE
([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named kinet; the
configuration names, the reader `kinet_raw` and the data paths keep the old name. The collision
is entropic BGK with NeurDE's entropic stabiliser and entropic equilibrium. Every number on this page is in the units of the stored grid: a stored
cell and a stored step, which is two of the run's steps (the run keeps the Mach number, so its
time step halves with its cell). In those units the flow is at Mach number 0.1 and Reynolds
number 40 000 (kinematic viscosity $\nu = 1.478 \times 10^{-3}$ cells² per step), from NeurDE's
random-mode initial condition (`k0: 4`, seed 42). The force is NeurDE's `random_modes` law: an
Ornstein–Uhlenbeck process (a random signal that forgets its past over a correlation time) for
each Fourier mode with $31 \le |\mathbf n| \le 33$, $\mathbf n$ the integer wavenumber,
correlation time 10 steps, seed 1729, projected onto its divergence-free part. The drag is
NeurDE's `linear` law with the constant rate $-5 \times 10^{-5}$ per step. The record is 220 000
steps. On the run's own grid the same physics reads: correlation time 20 steps, variance
$6.375 \times 10^{-12}$, drag $-2.5 \times 10^{-5}$ per step, 440 000 steps saved every 2000th
(the log, section 2, gives the scaling).

The key variables, where each is set (the run's are in its saved configuration,
[`config.yaml`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/forced_turbulence_2d/entropic_eq_2048_440000/config.yaml),
and its command,
[`command_62135614.txt`](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/forced_turbulence_2d/entropic_eq_2048_440000/command_62135614.txt)):

| Variable | Value, stored grid | Value, run's grid | Where it is set |
|---|---|---|---|
| Code | NeurDE, branch `datasets/forced-drag` at commit `6126d8d4b0ae274b16b1b0ad4c1bd98d7b020265`, with no uncommitted changes | same | the job header and `RUN.txt` of the run |
| Grid | $1024^2$, the $2 \times 2$ block mean | $2048^2$, doubly periodic | `case.discretization.spatial.grid` on the command; NeurDE's `coarse_grain` with `targets_spatial=[1024,1024]` |
| Lattice and collision | D2Q9, entropic BGK, entropic stabiliser, entropic equilibrium | same | the case file; `collision`, `stabilizer` and `equilibrium_closure` on the command |
| Mach and Reynolds numbers | 0.1 and 40 000 | same | `physics.parameters` of the case file |
| Force | `random_modes`, shell $31 \le \lvert\mathbf n\rvert \le 33$, seed 1729, correlation time 10 steps | correlation time 20 steps, variance $6.375 \times 10^{-12}$ | `forcing_term.terms.0` of the case file, the time and variance on the command |
| Drag | `linear`, rate $-5 \times 10^{-5}$ per step | $-2.5 \times 10^{-5}$ per step | `forcing_term.terms.1.rate` on the command |
| Initial condition | random modes, `k0: 4`, seed 42 | same | `initial_conditions` of the case file |
| Record | 220 000 steps | 440 000 steps, saved every 2000th | `case.discretization.temporal.grid` and `io.save_every_n` on the command |
| Stored frames | the initial condition and every 4000th step, 56 frames | | `convert_kinet --every 4` (below) |
| Evaluated window | frames 35 to 55, steps 140 000 to 220 000, all 21 | | `time.start: 35` in the configuration |
| Analysis grid | $256^2$ | | `analysis_resolution: 256` in the configuration |
| Fields | density, velocity, vorticity; the pressure is not carried | | `fields` in the configuration |

**Two additions to NeurDE were needed**, a negative rate on the `linear` law (a drag) and the
`minimum_mode` key that turns the ball of forced modes into a shell. They are open as pull
request 289 of `khegazy/kinet` (branch `datasets/forced-drag`), whose case file
`homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d` is this run as committed: run with
no override but the output settings, it resolves to this run's identity key, `d1528bc2`. Until
the pull request is merged, NeurDE's `main` cannot reproduce the dataset. Every configuration,
command and check is in `docs/datasets/logs/kinet_runs/forced_turbulence_2d/`
([on GitHub](https://github.com/khegazy/pde_metrics/tree/main/docs/datasets/logs/kinet_runs/forced_turbulence_2d)).

**The settings differ from the specification's plan** (Re 2700, drag $2.26 \times 10^{-4}$).
At the planned viscosity, a 60 000-step pilot lost 77% of the injected energy to viscosity at
the forcing scale, its spectrum peaked at shell 32, and no inverse range formed. Five more
pilots, on $1024^2$ with plain BGK, raised the Reynolds number and lowered the drag
(`calibration_summary.txt` in the folder above; the log, decision 1).

### Configurations

| Configuration | What it is |
|---|---|
| `kinet_forced_re40k` ([configuration](https://github.com/khegazy/pde_metrics/blob/main/configs/dataset/kinet_forced_re40k.yaml); [solver configuration](https://github.com/khegazy/pde_metrics/blob/main/docs/datasets/logs/kinet_runs/forced_turbulence_2d/entropic_eq_2048_440000/config.yaml)) | The $2048^2$ run (identity key `d1528bc2`) block-averaged to $1024^2$, steps 140 000 to 220 000 evaluated on a $256^2$ analysis grid |

The stored file keeps the initial condition and steps 4 000, 8 000, ..., 220 000 (56 frames,
1.88 GB), written from NeurDE's coarse-grained file, whose clock counts the run's steps, by

```bash
python onto_coarse_clock.py <rollout_coarse-1024-1024.h5> <on the stored clock.h5>
python -m fmeval.data.convert_kinet <on the stored clock.h5> \
    <data>/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-40k_Ma-1en1_forced_drag/d1528bc2_coarse-1024-1024.h5 --every 4
```

(`onto_coarse_clock.py` is in the run folder above.) The earlier native $1024^2$ BGK run,
`7a817df3.h5`, was deleted from CFS on 2026-11-28; its configuration is archived in the run folder.

The reader option `cell: 1` reads it in cells and solver steps, so a frame's time is its solver
step. Two disjoint periods are on disk: a **base period**, steps 52 000 to 128 000 (frames 13 to
32), kept for a test that sets a threshold from it (not built: issue 095), and the **evaluation
period**, steps 140 000 to 220 000 (frames 35 to 55), the configuration's time selection. Their
mean energies are $1.549 \times 10^{-3}$ and $1.540 \times 10^{-3}$, 0.6% apart, within the slow
wander of the total energy: each period holds between about 5 and 17 independent samples of the
total energy (its correlation time is uncertain) and about 36 of the velocity field. Frames 4 000
steps apart are nearly independent samples of the velocity field (autocorrelation 0.05 at that
lag in the check).

```bash
python evaluate.py 'metrics=[mse]' dataset=kinet_forced_re40k
python evaluate.py 'metrics=[mse]' dataset=kinet_forced_re40k dataset.analysis_resolution=512
```

The second line keeps the direct range nearly whole at about four times the cost, and is as free
of numerical artifacts as the first; the measured costs and the reasoning are in the log,
`docs/datasets/logs/forced_turbulence_2d.md`.

## The dynamics

<video controls muted loop playsinline preload="metadata" width="600" style="max-width: 100%; height: auto" src="../_generated/kinet_forced_re40k_dynamics.webm"></video>

*The vorticity of `kinet_forced_re40k` as a slideshow of every third tested frame: frames 35,
38, ..., 53 (a stride of 3), steps 140 000 to 212 000, 7 frames 12 000 steps apart shown at one
per second (7 seconds), on one colour range shared by every frame, $[-0.0402, 0.0347]$, on the
$256^2$ analysis grid the metrics are tested on, the stored $1024^2$ grid block-averaged by 4 with
the vorticity recomputed from the coarse velocity; made by
`python -m fmeval.cards dynamics kinet_forced_re40k --video vorticity --stride 3`, with the
frames, the grids and the colour range in
`docs/datasets/_generated/kinet_forced_re40k_dynamics.json`. Testing uses all 21 stored frames
from 35 to 55, 4000 steps apart, about two velocity correlation times, so each frame is a nearly
independent sample of the flow rather than the next moment of the last one.* If the video does
not play (Safari before version 16, or Safari on iOS before 17.4), [download it](_generated/kinet_forced_re40k_dynamics.webm).

![Vorticity at five times over the evaluation period](_generated/kinet_forced_re40k_vorticity.png)

*Drawn by `python -m fmeval.cards dynamics kinet_forced_re40k` from five of the 21 tested
frames, 35, 40, 45, 50 and 55, on the $256^2$ analysis grid the metrics are tested on (the stored
$1024^2$ grid block-averaged by 4); density and the two velocity components are drawn beside it
the same way, and the numbers behind each are in
`docs/datasets/_generated/kinet_forced_re40k_*.json`.*

## Governing equations

NeurDE's weakly compressible physics on D2Q9 recovers the isothermal compressible Navier–Stokes
equations with a body force (NeurDE's guide, Sect. 1, as recorded in spec 04, Eq. 7):

$$\partial_t\rho + \nabla\cdot(\rho\mathbf u) = 0, \qquad
\partial_t(\rho\mathbf u) + \nabla\cdot(\rho\mathbf u\mathbf u) = -\nabla p + \nabla\cdot\boldsymbol\tau
+ \rho\,\mathbf a(\mathbf x, t) - \alpha\,\rho\,(\mathbf u - \langle\mathbf u\rangle) \tag{1}$$

with $\rho$ the density, $\mathbf u$ the velocity, $p = c_s^2\rho$ the pressure with
$c_s^2 = 1/3$, $\boldsymbol\tau$ the viscous stress of viscosity $\nu$, $\mathbf a$ the
`random_modes` acceleration, $\alpha = 5 \times 10^{-5}$ per step the drag rate and
$\langle\cdot\rangle$ the average over the domain. The drag term is the `linear` law's
`carrier * rate * (u - mean)` with the density as carrier and a negative rate (NeurDE
`kinet/forcing/laws/linear.py` on the branch). In the incompressible limit Eq. (1) becomes the
vorticity equation of forced two-dimensional turbulence with linear friction (Boffetta and
Musacchio 2010, *Phys. Rev. E* 82, 016307, Eq. 1, as read in spec 04, Sect. 3.1):

$$\partial_t \omega + \mathbf{u}\cdot\nabla\omega = \nu \nabla^2 \omega - \alpha\,\omega + f_\omega \tag{2}$$

with $\omega$ the vorticity and $f_\omega$ the curl of the force. Multiplying the
incompressible momentum equation by $\mathbf u$ and averaging gives the stationary energy
balance (a standard derivation, not taken from a source)

$$\epsilon_I = \epsilon_\alpha + \epsilon_\nu, \qquad \epsilon_\alpha = 2\alpha E, \qquad
\epsilon_\nu = 2\nu Z \tag{3}$$

with $\epsilon_I$ the injection rate, $E = \langle|\mathbf u|^2\rangle/2$ the kinetic energy and
$Z = \langle\omega^2\rangle/2$ the enstrophy. At Mach 0.1 these hold up to compressible
corrections, which nobody has quantified for this run.

## What the dual cascade predicts

For incompressible forced two-dimensional turbulence with a friction, at a forcing wavenumber
$k_f$:

- **Spectra.** $E(k) = C\,\epsilon^{2/3} k^{-5/3}$ for $k \ll k_f$ and
  $E(k) = C'\,\eta^{2/3} k^{-3}[\ln(k/k_f)]^{-1/3}$ for $k \gg k_f$, with $C \approx 6$ and
  $\eta$ the enstrophy flux (Boffetta and Ecke 2012, *Annu. Rev. Fluid Mech.* 44, 427–451,
  Eqs. 12–13; **not opened here**: cited as recorded in `metrics/spectrum_l2/card.md` and spec 04,
  Eq. 2).
- **The friction steepens the direct range.** Boffetta and Musacchio (2010, Table I) report a
  correction $\delta$ to the exponent $-3$ of 1.8, 1.1, 0.75, 0.50 and 0.35 as the resolution
  rises from $2048^2$ to $32768^2$ (as read in spec 04, Sect. 3.1, caveat (i)).
- **Fluxes.** The energy flux is $\Pi_E(k) = -\epsilon_\alpha$ below $k_f$ (inverse) and the
  enstrophy flux $\Pi_Z(k) = \eta_\nu$ above it (direct), $\eta_\nu$ the viscous enstrophy
  dissipation (Boffetta 2007, *J. Fluid Mech.* 589, 253–260, text after Eq. 2, as read in
  spec 04, Sect. 3.1; no equation number).
- **Third-order structure function** of the longitudinal velocity increment $\delta_r u_L$:
  $S_3(r) = \tfrac32\,\epsilon_\alpha r$ for $r \gg \ell_f$ and $S_3(r) = \tfrac18\,\eta_\nu r^3$
  for $r \ll \ell_f$, both positive (Boffetta and Musacchio 2010, Eqs. 4–5, as read in spec 04).
- **Arrest scale** of the inverse cascade, $\ell_\alpha \simeq \epsilon_\alpha^{1/2}\alpha^{-3/2}$
  (Boffetta and Musacchio 2010, text after Table I, as read in spec 04, Eq. 4).

## What this run shows

Measured on the stored file by the job's check over every frame it saved from step 50 000 on,
1000 steps apart (`docs/datasets/logs/kinet_runs/forced_turbulence_2d/checks/entropic_eq_2048_440000_coarse1024.txt`,
made by `check_forced.py` beside it, whose step labels are the run's, twice the stored steps):

| Quantity | Value |
|---|---|
| Spin-up | over by step 50 000; the drag's energy relaxation time $1/(2\alpha)$ is 10 000 steps |
| Kinetic energy after spin-up | mean $1.546 \times 10^{-3}$, standard deviation 1.0% of the mean |
| rms speed, rms Mach number | 0.0556, 0.096 |
| Largest speed, largest local Mach number | 0.225, 0.39 |
| Density range | 0.933 to 1.024 |
| Inverse range | slope $-1.52$ over shells 6 to 28 (prediction $-5/3$) |
| Direct range | slope $-4.50$ over shells 40 to 120 (prediction $-3$, steeper with friction) |
| Spectrum peak | shell 4; shells $\lvert\mathbf n\rvert < 3$ hold 3.6% of the energy, $5.1 \times 10^{-5}$ and $6.0 \times 10^{-5}$ in the two halves of the window |
| Energy budget, Eq. (3) | drag 74% of the injection, viscosity 26% ($\epsilon_I = 2.09 \times 10^{-7}$ per step) |
| Integral scale, large-eddy time | 141 cells, 2530 steps |
| Correlation time of the velocity field | about 2220 steps |
| Correlation time of the total energy | about 4700 steps (16 000 on the earlier BGK run, 6 000 on a 150 000-step pilot, so uncertain) |

What it does not show is listed under "Its limits" in "Why this is the right test" above.

## How fine the grid is

The owner's rule (2026-11-28): simulate on a grid fine enough that the simulation is stable and
its artifacts are small to negligible, so that a metric measures the physics rather than the
discretisation. The same problem was run three ways and compared on statistics over steps
50 000 to 220 000 (171 frames each; the runs are different realisations of the forcing after
about 12 000 steps, so no field-by-field comparison is meaningful there):

| Statistic | $1024^2$, plain BGK | $1024^2$, entropic | $2048^2$ entropic, block-averaged to $1024^2$ (stored) |
|---|---|---|---|
| Kinetic energy, its standard deviation | $1.535 \times 10^{-3}$, 1.2% | $1.531 \times 10^{-3}$, 0.9% | $1.546 \times 10^{-3}$, 1.0% |
| Enstrophy | $1.831 \times 10^{-5}$ | $1.840 \times 10^{-5}$ | $1.846 \times 10^{-5}$ |
| rms Mach, largest local Mach | 0.0960, 0.37 | 0.0958, 0.38 | 0.0963, 0.39 |
| Drag share of the injection | 0.739 | 0.738 | 0.739 |
| Slopes over shells 6–28 and 40–120 | $-1.53$, $-4.48$ | $-1.55$, $-4.48$ | $-1.52$, $-4.50$ |
| Energy flux at shells 16 and 29, $10^{-8}$ per step | $-12.4$, $-16.0$ | $-12.1$, $-16.2$ | $-12.2$, $-16.4$ |
| Shell energy over the stored file's, shells 40–128 / 129–256 | 1.00 / 1.02 | 1.00 / 1.02 | 1 |
| Shell energy over the stored file's, shells 320 / 384 / 448–512 | 0.94 / 0.58 / 0.06–0.07 | 0.91 / 0.53 / 0.06 | 1 |

(`checks/three_way_50000_220000.txt` in the run folder, made by `stats_compare.py`.) Two native
$1024^2$ runs differ from each other by 0.3 to 1.6% shell by shell, and from the stored file by
about the same to shell 256; above shell 300 a native $1024^2$ run holds up to fifteen times too
little energy, its dissipation range damped by the grid. The unfiltered $2048^2$ field itself falls
to $10^{-15}$ of the peak at its last shell. So the stored file is free of numerical artifacts at
every shell it holds, and an analysis grid of $256^2$ or $512^2$ would read the same from either
grid. The entropic collision changes nothing here at $1024^2$ that the statistics see: its
stabiliser keeps its relaxation within $2 \pm 0.004$, plain BGK's value, and costs 3.4 times as much
per step; it is used because the owner asked for the full entropic solver. The log, section 4,
records why the entropic stabiliser is paired with the entropic equilibrium and never with the
polynomial one, which creates noise at the grid scale here.

## References

- Boffetta, G. (2007). Energy and enstrophy fluxes in the double cascade of two-dimensional
  turbulence. *J. Fluid Mech.* 589, 253–260. doi:10.1017/S0022112007008014.
- Boffetta, G. and Ecke, R. E. (2012). Two-dimensional turbulence. *Annu. Rev. Fluid Mech.* 44,
  427–451. doi:10.1146/annurev-fluid-120710-101240. Not opened by this page's author or by
  spec 04's.
- Boffetta, G. and Musacchio, S. (2010). Evidence for the double cascade scenario in
  two-dimensional turbulence. *Phys. Rev. E* 82, 016307. doi:10.1103/PhysRevE.82.016307.
- Chertkov, M., Connaughton, C., Kolokolov, I. and Lebedev, V. (2007). Dynamics of energy
  condensation in two-dimensional turbulence. *Phys. Rev. Lett.* 99, 084501.
  doi:10.1103/PhysRevLett.99.084501.
- Kochkov, D., Smith, J. A., Alieva, A., Wang, Q., Brenner, M. P. and Hoyer, S. (2021). Machine
  learning–accelerated computational fluid dynamics. *Proc. Natl. Acad. Sci. USA* 118(21),
  e2101784118. doi:10.1073/pnas.2101784118; [arXiv:2102.01010](https://arxiv.org/abs/2102.01010).
  Read via ar5iv on 2026-11-30 (Sect. III, Sect. III.A.1, Fig. 2c caption).

The first, third and fourth were read in full by the author of spec 04 (via ar5iv); this page
cites them as that specification records them. The third was opened again via ar5iv
([arXiv:1006.4110](https://arxiv.org/abs/1006.4110)) on 2026-11-30 for the quotation in "Why
this is the right test" (the text after Eq. 1) and to check Eqs. 4–5, the arrest scale and the
values of $\delta$ in Table I.
