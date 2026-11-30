# The double Mach reflection's stored field is not free of numerical artifacts

**Category:** data generation
**Priority:** medium. `kinet_double_mach_reflection` is the only reference with several
interacting shocks, and a metric scored on it may respond to the solver's artifacts rather than
to the flow (Kareem, 2026-11-27: simulate fine enough that artifacts are negligible).
**Status:** open (2026-11-30). The dataset reads a $1920 \times 480$ run block-averaged to
$480 \times 120$ (`N480_coarse-480-120.h5`), the finest grid Kareem decided for it; he does not want
finer reruns. It passes the positivity test of the criterion and fails the rest narrowly or by a
factor of about two, so what remains is stated on the dataset's page instead of rerun.

## Evidence

What remains in the stored field, at the dataset's three stored times, in cells of $1/120$, with
the $960 \times 240$ and the native $480 \times 120$ runs reduced to the same grid in brackets
(`docs/datasets/logs/double_mach_reflection.md`, decisions 6 to 8 and the entry of 2026-11-30):

- the incident shock trails its exact position by 0.28 to 0.65 cells (0.75 to 1.16; 1.39 to 2.21),
  a fixed 1.3 to 2.4 cells of each run's own grid, so a first-order error that halves with the
  cell;
- its 10 %-to-90 % width is 1.40 to 1.63 cells (1.40 to 1.78; 1.66 to 2.83), against 0.93 to 1.60
  for an exact sharp shock averaged onto these cells, so its widest reading is 0.03 cells above the
  exact shock's widest;
- a band of excess density left where the initial shock stood (the thin feature above the
  reflected shock) peaks 1.8 % above the post-shock density at $t = 0.2$ (3.3 %; 5.6 %), and a band
  trailing the incident shock 2.3 % (4.8 %; 8.5 %);
- the field differs from the $960 \times 240$ run by 1.5 to 2.6 % over density, pressure and
  velocity (relative L2 in the evaluated window), so its own error is probably of that size;
- no stored value, at any of the 3022 saved frames, falls below the unshocked state; on the
  native $1920 \times 480$ grid 2350 of those frames dip more than 1 % below it in a cell or a few
  at the foot of the incident shock, which the $4 \times 4$ block mean removes.

## What it affects

A metric that places shocks against the exact front reads up to two thirds of a cell of solver
error, and a detector of features, or a statistic of the regions the exact solution holds uniform,
may respond to the two bands. The metric cards' runs on this dataset were made on the native file
and describe it until the evaluation is rerun.

## What would remove the rest

1. A finer grid: each halving has about halved the lag and the bands (measured over three grids),
   so a $3840 \times 960$ run would bring them to about a third of a cell and 1 %; Kareem has said he
   does not want finer reruns.
2. The bands' source: they start at the sharp initial discontinuity and at the imposed top shock
   (read from the native run's frames; the mechanism is not checked against a source). A smoothed
   initial shock or another top-face treatment in kinet's case changes the problem, so it is the
   owner's decision.

The fine runs' raw output was deleted on the owner's instruction; the archived configurations in
`docs/datasets/logs/kinet_runs/shocks_2d/dmr_N240_t0p2/` and `dmr_N480_t0p2/` regenerate them.
