# Forced stationary two-dimensional turbulence

!!! note "Simulated; registered as evidence, not yet cited by any metric's page"
    One kinet run on $2048^2$ stored on $1024^2$, readable as `kinet_forced_re40k` and registered as evidence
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
reaches a steady state with both ranges present. This is the setting in which the metrics of
spectra, spectral fluxes, increments and tails are defined by their own fields (spec 04,
Sect. 1).

It was simulated with the kinet lattice-Boltzmann solver on a $2048^2$ grid and stored
**block-averaged to $1024^2$** by kinet's coarse graining (each stored cell the mean of $2 \times 2$
cells of the run), so that the stored grid carries no numerical artifact of its own (see "How
fine the grid is" below). The collision is entropic BGK with kinet's entropic stabiliser and
entropic equilibrium. Every number on this page is in the units of the stored grid: a stored
cell and a stored step, which is two of the run's steps (the run keeps the Mach number, so its
time step halves with its cell). In those units the flow is at Mach number 0.1 and Reynolds
number 40 000 (kinematic viscosity $\nu = 1.478 \times 10^{-3}$ cells² per step), from kinet's
random-mode initial condition (`k0: 4`, seed 42). The force is kinet's `random_modes` law: an
Ornstein–Uhlenbeck process (a random signal that forgets its past over a correlation time) for
each Fourier mode with $31 \le |\mathbf n| \le 33$, $\mathbf n$ the integer wavenumber,
correlation time 10 steps, seed 1729, projected onto its divergence-free part. The drag is
kinet's `linear` law with the constant rate $-5 \times 10^{-5}$ per step. The record is 220 000
steps. On the run's own grid the same physics reads: correlation time 20 steps, variance
$6.375 \times 10^{-12}$, drag $-2.5 \times 10^{-5}$ per step, 440 000 steps saved every 2000th
(the log, section 2, gives the scaling).

**Two additions to kinet were needed**, a negative rate on the `linear` law (a drag) and the
`minimum_mode` key that turns the ball of forced modes into a shell. They are open as pull
request 289 of `khegazy/kinet` (branch `datasets/forced-drag`), whose case file
`homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d` is this run as committed: run with
no override but the output settings, it resolves to this run's identity key, `d1528bc2`. Until
the pull request is merged, kinet's `main` cannot reproduce the dataset. Every configuration,
command and check is in `docs/datasets/logs/kinet_runs/forced_turbulence_2d/`.

**The settings differ from the specification's plan** (Re 2700, drag $2.26 \times 10^{-4}$).
At the planned viscosity, a 60 000-step pilot lost 77% of the injected energy to viscosity at
the forcing scale, its spectrum peaked at shell 32, and no inverse range formed. Five more
pilots, on $1024^2$ with plain BGK, raised the Reynolds number and lowered the drag
(`calibration_summary.txt` in the folder above; the log, decision 1).

## Governing equations

kinet's weakly compressible physics on D2Q9 recovers the isothermal compressible Navier–Stokes
equations with a body force (kinet's guide, Sect. 1, as recorded in spec 04, Eq. 7):

$$\partial_t\rho + \nabla\cdot(\rho\mathbf u) = 0, \qquad
\partial_t(\rho\mathbf u) + \nabla\cdot(\rho\mathbf u\mathbf u) = -\nabla p + \nabla\cdot\boldsymbol\tau
+ \rho\,\mathbf a(\mathbf x, t) - \alpha\,\rho\,(\mathbf u - \langle\mathbf u\rangle) \tag{1}$$

with $\rho$ the density, $\mathbf u$ the velocity, $p = c_s^2\rho$ the pressure with
$c_s^2 = 1/3$, $\boldsymbol\tau$ the viscous stress of viscosity $\nu$, $\mathbf a$ the
`random_modes` acceleration, $\alpha = 5 \times 10^{-5}$ per step the drag rate and
$\langle\cdot\rangle$ the average over the domain. The drag term is the `linear` law's
`carrier * rate * (u - mean)` with the density as carrier and a negative rate (kinet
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

## What this run shows, and what it does not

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

What it does **not** show:

- The inverse range is under a decade (shells 6 to 28) and its slope, $-1.52$, is shallower
  than $-5/3$. The direct range is short and steep, $-4.50$; it is a friction-steepened range at
  this resolution, not a $k^{-3}$ one.
- The arrest scale above, with the measured rates, is 1112 cells, larger than the box (1024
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

## Configurations

| Configuration | What it is |
|---|---|
| `kinet_forced_re40k` | The $2048^2$ run (identity key `d1528bc2`) block-averaged to $1024^2$, steps 140 000 to 220 000 evaluated on a $256^2$ analysis grid |

The stored file keeps the initial condition and steps 4 000, 8 000, ..., 220 000 (56 frames,
1.88 GB), written from kinet's coarse-grained file, whose clock counts the run's steps, by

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

![Vorticity at five times over the evaluation period](_generated/kinet_forced_re40k_vorticity.png)

*Drawn by `python -m fmeval.cards dynamics kinet_forced_re40k` from five frames spread over the
evaluated period, on the native grid; density and the two velocity components are drawn beside
it, and the numbers behind each are in `docs/datasets/_generated/kinet_forced_re40k_*.json`.*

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

The first, third and fourth were read in full by the author of spec 04 (via ar5iv); this page
cites them as that specification records them.
