# The double Mach reflection's stored field is not free of numerical artifacts

**Category:** data generation
**Priority:** medium. `kinet_double_mach_reflection` is the only reference with several
interacting shocks, and a metric scored on it may respond to the solver's artifacts rather than
to the flow (Kareem, 2026-11-27: simulate fine enough that artifacts are negligible).
**Status:** open (2026-11-30). The dataset reads a $1920 \times 480$ run block-averaged to
$480 \times 120$ (`N480_coarse-480-120.h5`), the finest grid Kareem decided for it; he does not want
finer reruns. Judged by the criterion as revised in decision 9 of the log, each test read against
what the exact solution reads on the same cells, it passes the positivity test, passes the test of
spurious features for the shock-set metrics (open for other metrics), and fails the lag, width and
error tests by measured margins, so what remains is stated on the dataset's page instead of rerun.

## Evidence

What remains in the stored field, at the dataset's three stored times, in cells of $1/120$, with
the $960 \times 240$ and the native $480 \times 120$ runs reduced to the same grid in brackets
(`docs/datasets/logs/double_mach_reflection.md`, decisions 6 to 9 and the entries of 2026-11-30):

- the incident shock trails its exact position by 0.28 to 0.65 cells (0.75 to 1.16; 1.39 to 2.21),
  a fixed 1.3 to 2.4 cells of each run's own grid, so a first-order error that halves with the
  cell; less what the estimator reads on the exact shock, 0.40 to 0.56 cells on average over the
  rows $y = 0.6$ to 0.9, $\pm 0.02$ (0.83 to 1.12; 1.65 to 2.17);
- its 10 %-to-90 % width, 1.40 to 1.63 cells, says little by itself, because the exact viscous
  shock averaged onto these cells reads 0.97 to 1.61 depending on where it falls within a cell;
  less the exact shock's reading at the same position on each row, it is 0.09 to 0.10 cells wider
  on average over those rows, $\pm 0.02$ (0.17 to 0.21; 0.45 to 0.48), about 0.63 cells against
  0.29 for the exact viscous shock in a model of a smooth shock;
- a band of excess density left where the initial shock stood (the thin feature above the
  reflected shock) peaks 1.8 % above the post-shock density at $t = 0.2$ (3.3 %; 5.6 %), and a band
  trailing the incident shock 2.3 % (4.8 %; 8.5 %);
- the field differs from the $960 \times 240$ run by 1.5 to 2.6 % over density, pressure and
  velocity (relative L2 in the evaluated window), and with the order of 0.71 to 0.93 observed over
  the three grids its own error is estimated at 2.1 to 3.4 % (Richardson extrapolation, Roy 2005,
  J. Comput. Phys. 205, Eqs. 18 and 22), more than the mildest level of 7 of the 18 degradation
  axes other than noise changes the field;
- the shock detector of the shock-set metrics flags no cell in the bands: the largest pressure
  ratio across a cell there is 1.05, against the 1.8 it needs;
- no stored value, at any of the 3022 saved frames, falls below the unshocked state; on the
  native $1920 \times 480$ grid 2350 of those frames dip more than 1 % below it in a cell or a few
  at the foot of the incident shock, which the $4 \times 4$ block mean removes.

## What it affects

A metric that places shocks against the exact front reads about half a cell of solver error (up
to 0.72 on a row), a metric that compares a shock's profile with the exact one reads a shock about
twice as thick as the exact viscous one, and a detector of features other than the shock detector,
or a statistic of the regions the exact solution holds uniform, may respond to the two bands. At
the mildest level of seven degradation axes a metric responds to a change smaller than the field's
own estimated error. The metric cards' runs on this dataset were made on the native file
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
