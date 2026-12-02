# 020 — "The full entropic solver" in kinet is the entropic stabiliser with the entropic equilibrium

**Date:** 2026-11-28. **Made by:** the dataset agent of build-order step 22, on the branch
`forced_fine`. **Reverse with:** rerun the case with
`equilibrium_closure/numeric@case.simulate_equilibrium_closure.F=polynomial` (the case's earlier
equilibrium) beside the entropic collision and stabiliser, after reading the measurements below;
then update `configs/dataset/kinet_forced_re40k.yaml`, the page and its log, delete this file and
its row.

## The question that would have been asked

The owner asked for "the full entropic solver" on the forced turbulence case, whose kinet case
file used plain BGK with the polynomial equilibrium. Switching only the collision to
`entropic_BGK` with the `entropic` stabiliser keeps the polynomial equilibrium. Should the
equilibrium also become kinet's `entropic` one, which changes a second setting the owner did not
name?

## The choice

**Yes.** In kinet, the full entropic solver is `entropic_BGK` with the `entropic` stabiliser and
the `entropic` equilibrium, together. The stabiliser is never paired with the polynomial
equilibrium in data this repository uses.

## Evidence and sources

- **kinet's own cases.** Every shipped weakly compressible case that uses the entropic stabiliser
  pairs it with the entropic equilibrium (kinet `simulations/`, read at `6126d8d4b`:
  `doubly_periodic/shear_layer`, which `kinet_re5e4` comes from, the HIT `Re-50k_Ma-1en1` cases,
  `kolmogorov/Re-50k_Ma-1en1`, the Taylor–Green cases, the `testing/minimal_weakly*` cases). None
  pairs it with the polynomial equilibrium.
- **kinet's own statement of why.** The isoentropic path length alpha = 2 at f = Feq holds only
  where Feq is the maximum of the entropy at the moments (kinet
  `solver/lbm/collisions/entropic/entropic.py`, `state_equilibrium_inertia`). The polynomial
  equilibrium is not that maximum; reasoning, not measured directly: the entropy then keeps a
  first-order slope at Feq, so alpha − 2 grows as the departure from equilibrium shrinks, which
  is a well-resolved flow's case.
- **Measured on this case** (20 000 steps on 1024², same initial state and forcing, steps 10 000
  to 20 000; `docs/datasets/logs/kinet_runs/forced_turbulence_2d/checks/stats_debug_eq_10000_20000.txt`):

  | | Plain BGK | Entropic stabiliser, polynomial equilibrium | Entropic stabiliser, entropic equilibrium |
  |---|---|---|---|
  | alpha, range | 2 | 1.0 to 10.5 | 1.9977 to 2.0012 |
  | Cells with \|alpha − 2\| > 0.01 | 0 | 48% | 0 |
  | Cells with alpha > 4 tau (negative local viscosity) | 0 | 17% | 0 |
  | Viscous dissipation with the local viscosity, over nominal | 1 | 1.9 | 1.001 |
  | E(512) / E(peak) | 1.9e-10 | 5.1e-6 | 1.9e-10 |
  | Energy above shell 256, share | 8.0e-6 | 7.7e-5 | 7.7e-6 |
  | Cost per step | 3.3 ms | 18.9 ms | 11.2 ms |

  Without forcing the polynomial pairing does the same, more so (median \|alpha − 2\| 0.075, 28% of
  cells above 4 tau, E(512)/E(peak) 5.8e-7 against 5.1e-18 for unforced BGK;
  `checks/stats_unforced_control_2000_4000.txt`, `checks/stats_unforced_bgk_vs_entpoly_2000_4000.txt`),
  so the force does not cause it. On the full 220 000-step run the entropic pairing kept alpha
  within 1.9961 to 2.0022 and every statistic within about 1% of BGK
  (`checks/three_way_50000_220000.txt`).

## What it changes

The forced turbulence dataset (`kinet_forced_re40k`) is a 2048² run with the entropic
collision, stabiliser and equilibrium; the kinet case file on `datasets/forced-drag` carries all
three. At 1024² this pairing changes no statistic the page reports beyond about 1%, so the choice
matters for the polynomial pairing it rules out, which puts noise at the grid scale.
