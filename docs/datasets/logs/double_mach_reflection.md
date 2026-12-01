# Log: double Mach reflection

The page is `docs/datasets/double_mach_reflection.md`.

## `kinet_double_mach_reflection` (2026-11-27)

### What it is for

A two-dimensional pattern of several shocks that meet, from a solver, for the metrics that detect
and compare shocks: a straight incident shock, a curved reflected shock and a short Mach stem at a
triple point, of very different strengths (`dataset_specs/03_two_dimensional_shocks.md`, Sect. 4.2;
build-order step 18; `proposals/EXP-shock_set_distance-2d-shock-dataset.md`, which it narrowed). It
has no exact solution, so it is a reference for the degradation ladder, like
`kinet_supersonic_cylinder`.

### How it is treated

- **Source since 2026-11-30 (decision 8).** `N480_coarse-480-120.h5`: the $1920 \times 480$ run
  (jobs 62203506 to 62295425, kinet `main` at `e67a1136e`) reduced to $480 \times 120$ by kinet's
  coarse graining, a mean over each $4 \times 4$ block with no time reduction, then converted at the
  saved frames nearest the three evaluated times (steps 4150, 8165, 12043; $t = 0.070828$,
  0.136748, 0.2). The commands are in the entry of 2026-11-30. The coarser runs of the same problem
  stay on CFS beside it: `N240_coarse-480-120.h5`, the $960 \times 240$ run reduced by $2 \times 2$
  blocks (the stored field from 2026-11-28 to 2026-11-30, decision 7), and `N120.h5`, the native
  run the bullets below describe (the stored field until 2026-11-28). The reader, window and
  boundaries apply unchanged.
- **Source.** kinet's case `double_mach_reflection/default`, run on 2026-11-27 by the job agent
  (kinet `perf/cleanup` at `d1cd353b83e9`, one A100, job 62114362): PonD solver, $480 \times 120$
  cells, $t = 0.2$ in 2967 steps saved every 100, dynamic viscosity 0.01 (the case's), Prandtl number
  0.71. Records, the job's checks and its density plot (not archived, see the kinet_runs README):
  `docs/datasets/logs/kinet_runs/shocks_2d/`.
- **Conversion.** `convert_kinet_grouped(<rollout>, <dest>, every=10)` from
  `/pscratch/sd/k/khegazy/kinet_datasets/shocks_2d/double_mach_reflection/double_mach_reflection/default/a90f3f06/tiers/full/rollout.h5`
  to `/global/cfs/cdirs/m4790/Data/kinet/double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2/N120.h5`
  (7.4 MB): the initial condition and steps 1000, 2000, 2967 ($t = 0.0708$, 0.1368, 0.2), density,
  velocity and absolute pressure, the clock `time/time` (the converter's adaptive-run rule,
  `docs/datasets/logs/isentropic_vortex.md`). Checked equal to its source in every field and on the
  clock. The name follows the run's label, `dmr_N120`, the cells across the height.
- **Reader.** `kinet_raw`, no new code: `include_redundant` (the pressure is the solver's absolute
  one), `window: [[0, 384], [0, 120]]`, `boundary: [neumann, neumann]`.
- **Window and boundaries.** Measured: beyond $x = 3.2$ the gas is the pre-shock state at every kept
  frame (to $1.4 \times 10^{-8}$ at $t = 0.2$, exactly before); the first three columns are the
  post-shock inflow to $3 \times 10^{-14}$ (density, velocity) and $5 \times 10^{-13}$ (pressure); the
  wall-normal velocity in the row next to the wall is at most 0.51 against 4.8 anywhere. What the
  mirror does at each face is on the page.

### What part is evaluated

- **Kept:** frames 1 to 3 of the converted file, $t = 0.071$, 0.137, 0.2, on the native
  $384 \times 120$ window, with the default ladder.
- **Why.** The pattern grows about linearly in time (the Mach stem's foot moves at a steady rate in
  the job's check), so the frames hold one pattern at three sizes on the grid, from small to the
  standard final picture; at the first saved frame ($t = 0.009$) the Mach stem's foot is 13 cells from the wall's start, and frames between the
  kept ones would be near copies. The window drops a quarter of the cells, which are a constant
  state. Three frames are three samples of a deterministic pattern, not independent turbulence;
  the shock-set metrics' detector flags 644, 785 and 941 cells in them.
- **Measured cost** (login node, 2026-11-27, `evaluate.py` on the three frames): `rmse` alone
  74.3 s wall (55.8 s of it the ladder); the 27 deterministic metrics other than the persistence
  ones, of which 15 run here (12 need a periodic domain), 99.7 s wall (ladder 55.8 s, metrics 7.0 s,
  the five shock-set distances 0.38 s per frame each); `persistence_distance` on density 21.1 s wall
  for one frame (9.3 s of metric time); `persistence_wasserstein` on density did not finish one frame
  in 900 s and was stopped (issue 144). Projected: the panel without `persistence_wasserstein` about
  2.5 minutes (my arithmetic). Disk 7.4 MB, all read.
- **Calibration** (`data/calibration.csv` of the `rmse` run): characteristic scales 240 (density),
  210 (velocity), 214 (pressure) cells on the window's extension, spread 0.09, 0.24, 0.07 across the
  frames (velocity just below `DRIFT_WARN`, 0.25); the mildest `highpass_ideal` level is a no-op on
  every field and is excluded.

### Decisions and why

1. **What it is called** (agent, on the task's instruction): a viscous solution of this solver at
   $\mu = 0.01$, not the inviscid picture of Woodward and Colella, with its measured lag of the
   incident shock (about 2 cells) and an unexplained thin feature stated on the page and in its
   label.
2. **The window $x < 3.2$** (agent). Still gas adds only a constant region to every statistic, and
   costs a quarter of the evaluation. The cut lies in that gas at every kept frame, so its mirror is
   exact. Alternative: the whole domain (the right face is zero-gradient in still gas, equally
   exact). To reverse: drop `window`.
3. **`neumann` on every face, no new boundary type** (agent). The inflow and the cut are exact
   mirrors; the wall's normal velocity and the imposed top shock are wrong only within a kernel
   width of the face (the page says how). A reflecting-wall type with an odd normal velocity would be
   a new entry of `BOUNDARIES` acting per channel, which the extension does not do today, and it is
   the open question 1 of `dataset_specs/BUILD_ORDER.md`, default `neumann`. Windowing the wall away
   would cut out the Mach stem and the jet, the pattern's point. To reverse: add the type and set it
   on y.
4. **No `slow_metrics` for `persistence_wasserstein`** (agent). Which grid or stride the persistence
   metrics get on each dataset is open (`BUILD_ORDER.md`, framework limit 1), and a coarser grid on a
   non-square window was not tried. Recorded in issue 144.
5. **Registered as evidence** with a label that says it has no exact answer and is not the
   benchmark picture.
6. **The stored field stays the native $480 \times 120$ run; the $960 \times 240$ run did not
   meet the criterion below** (agent, 2026-11-28, under Kareem's rules of 2026-11-27: simulate
   fine enough that artifacts are negligible, and make a finer run the dataset only if the
   stored field is free of numerical artifacts at the stored resolution). The criterion, fixed
   before the full run's numbers were read, is that at the stored resolution, at every evaluated
   time: (a) no value lies more than 1 % below the unshocked state (density 1.4, pressure 1),
   which nothing in the exact solution falls below; (b) the incident shock's foot on the rows
   $y = 0.6$ to $0.9$ is within 0.5 stored cells of Eq. (1) of the page; (c) its 10 %-to-90 %
   density width is at most 1.5 stored cells, since a shock this viscosity resolves (thickness of
   order $\mu / (\rho_1 u_1) \approx 0.01 / (1.4 \times 11.5)$, a tenth of a cell; an
   order-of-magnitude estimate, not a computed profile) gives at most one stored cell once block
   averaged (corrected in decision 8: an exact shock read by the same estimator gives 0.93 to 1.60
   cells); (d) no feature absent from the exact solution, such as the bands below, exceeds
   1 % of the local state; (e) the relative L2 difference from the next coarser run, block
   averaged to the same grid, is small enough that the finer run's own error, of about that size
   for a first-order method, is negligible. The coarse-grained $960 \times 240$ run passes (a) at
   the three stored frames and fails (b), (c) and (d) clearly; on (e) the difference is 2.5 to
   3.7 % in density. Every one of these numbers is about half the native run's, so the finer run
   is a better field, but not one free of artifacts. Marginal points: (a) holds at the stored
   frames only (12 of the 2997 saved frames of the coarse-grained run fall to 1.23), and stored
   at $240 \times 60$ the run meets (a) at every frame and is borderline on (b) and (c) (0.29 to
   0.62 cells, 0.97 to 1.60 cells) but fails (d) and (e) as at $480 \times 120$. To reverse: point
   `trajectory` at `N240_coarse-480-120` (same reader, window and frames; the test's foot
   positions and times must be remeasured), which the owner may prefer as an interim improvement.
7. **The stored field is the $960 \times 240$ run block-averaged to $480 \times 120$** (coordinator,
   2026-11-28, on Kareem's rule to use the finer run unless the coarse one is known to be clean;
   it supersedes the outcome of decision 6, whose criterion and verdict stand). The file is
   better than the native one on every check of decision 6, and it is still not free of numerical
   artifacts. What remains at the stored resolution, at the three evaluated times: the incident
   shock 0.75 to 1.16 cells behind Eq. (1) and 1.4 to 1.8 cells wide; the two bands of excess
   density, 3.3 % (the one the thin feature belongs to) and 4.8 % (trailing the incident shock)
   above the post-shock 8 at $t = 0.2$; a difference of 2.5 to 4.8 % from the native run (density,
   pressure, velocity); and a field above the unshocked state at the stored times only (12 of the
   2997 saved frames dip, to 1.23). What it affects: a metric that places shocks against the exact
   front reads the lag as about one cell of error, and a detector of features, or any statistic of
   the regions the exact solution holds uniform, may respond to the two bands, which belong to the
   solver and not to the flow. The reader, window, boundaries and evaluated frames are unchanged;
   the frames are those nearest the old times (3.2e-5 and 2.3e-5 later and earlier, one fine step).
   To reverse: set `trajectory: N120` and restore the test's foot positions and times from
   `checks/check_dmr_N120.txt`.
8. **The stored field is the $1920 \times 480$ run block-averaged to $480 \times 120$** (Kareem,
   2026-11-29, choosing among the options of issue 151: "run at 1920x480"; the bar he set for
   switching is "better", with the remaining artifacts stated). It is better than both coarser runs
   on every check, and judged by the criterion of decision 6, unchanged, it is still not free of
   numerical artifacts at the stored resolution:
   - (a) passes: no value below the unshocked state at any of the 3022 saved frames;
   - (b) fails narrowly: the shock's foot is 0.28 to 0.65 cells behind Eq. (1), above 0.5 on 6 of
     the 12 row-times;
   - (c) fails as written, but the threshold was wrong: widths of 1.40 to 1.63 cells, while an
     exact sharp shock, averaged over the same cells and read by `check_dmr.py`'s estimator, gives
     0.93 to 1.60 (computed for this shock's angle over 1000 offsets of the shock within a cell).
     The field's shock is as thin as this measure can show; decision 6 said one cell;
   - (d) fails: the two bands peak 1.8 % and 2.3 % above the post-shock density at $t = 0.2$;
   - (e) fails: the field differs from the $960 \times 240$ run by 1.5 to 2.6 %.
   How each quantity scaled over the three grids, each halving of the cell: the shock's lag fell by
   0.4 to 0.6, a fixed 1.3 to 2.4 cells of each native grid, so a first-order error; the
   two bands fell by 0.47 to 0.59 in peak and by 0.63 to 0.75 in physical width; the difference
   between successive runs fell by 0.52 to 0.61 (an order of about 0.7 to 0.9); the measured
   width reached the floor of its estimator. So a further halving would buy a lag of about a third
   of a cell and bands near 1 %, and nothing in width; Kareem has said he does not want finer
   reruns, and these limits are stated on the page instead. What they affect: a metric that places
   shocks against the exact front reads up to two thirds of a cell of solver error, and a detector
   of features or a statistic of the regions the exact solution holds uniform may respond to the
   bands. To reverse: set `trajectory` to `N240_coarse-480-120` or `N120` and restore the test's
   foot positions and times from `checks/check_dmr_N240.txt` or `check_dmr_N120.txt`.
9. **Each of decision 6's tests is read against what the exact solution reads on the same cells**
   (agent, 2026-11-30, on Kareem's question of that day: "Where did the 1.5 in test c come from?
   Is this an important number or a heuristic number that may be system and grid specific. If a
   perfect shock can fail this test then this test does not seem reliable."). It supersedes
   decision 6's test (c) and the thresholds of its tests (a), (b), (d) and (e); the quantities,
   rows, times and window stay, and which file is stored (decisions 7 and 8) does not change.
   Where the 1.5 came from: decision 6 estimated the viscous shock's thickness as
   $\mu / (\rho_1 u_1)$ with the shock's speed along $x$, 11.5, "a tenth of a cell", assumed that
   block averaging then reads at most one cell, and allowed half a cell more without saying why.
   It was a heuristic for this estimator, this angle and this grid. Computed here, the steady
   Navier–Stokes shock of the incident shock's two states with the run's constant viscosity 0.01
   and Prandtl number 0.71 (NeurDE's relaxation time is $1/2 + \mu/p$ with $\mu$ constant,
   `kinet/physics/compressible_fluids/parameters.py`) is 0.29 stored cells wide from 10 % to 90 %
   along a row, three times the estimate. That profile, its mass centre on Eq. (1) of the page, is
   the exact incident shock below. Each revised test subtracts what the exact solution reads, so a
   perfect field reads zero, and takes its tolerance from the estimator's own scatter or from a
   quantity measured elsewhere in the repository, never from a chosen number. Pooled tests use
   all 37 stored rows from $y = 0.6$ to 0.9, whose offsets within a cell cover the whole cell
   (the front moves $1/\sqrt3$ of a cell per row), and two standard errors of their mean as the
   tolerance. Measured by `_scripts/grid_tests_dmr.py` (`checks/grid_tests_dmr.txt`) on the three
   stored files at the three stored times; the stored field first, then the $960 \times 240$ and
   the native run:
   - (a) A perfect field's smallest value is the unshocked state itself. Positivity is a sign
     test, so its only tolerance is round-off; the 1 % had no basis. Revised: nothing below the
     unshocked state by more than round-off. Passes: $-3.3 \times 10^{-16}$ relative, beside
     $2.2 \times 10^{-16}$ in the still gas ($-2.5 \times 10^{-5}$, fails; $-0.40$, fails).
   - (b) A perfect field's foot reads up to 0.09 cells from Eq. (1), depending on its offset
     within the cell (decision 8), so it passed the old test; the 0.5 cell had no basis. Revised:
     the lag less what the exact shock reads at each row's offset (the net lag), its mean over the
     rows within two standard errors of zero. Fails: $-0.40$, $-0.50$, $-0.56$ cells
     ($\pm 0.02$), every row between $-0.23$ and $-0.72$ ($-0.83$ to $-1.12$; $-1.65$ to $-2.17$).
   - (c) A perfect field failed the old test: the exact viscous shock reads 0.97 to 1.61 cells, above
     1.5 on 54 of the 111 row-times, and a sharp one 0.93 to 1.60. The estimator is continuous in
     the offset but steep in it (up to 5.4 cells of width per cell of offset), and a spread shock
     does not follow a sharp shock's dependence on the offset, so one row's excess over the exact
     reading scatters as much as the signal: a tanh shock 0.5 cells wide reads 0.01 to 0.27 above a
     sharp one. Averaged over offsets, the excess rises steadily with thickness (0.02, 0.08, 0.30
     for 0.25, 0.5 and 1.0 cells). Revised, keeping `check_dmr.py`'s estimator: on each row, the
     width less that of the exact viscous shock placed so that its foot reads the measured foot
     (so a lag is not counted as width), the width excess, its mean over the rows within two
     standard errors of zero (0.03 to 0.04 here). The exact viscous shock reads only 0.035 above
     a sharp one, so the test cannot resolve a shock thinner than about a third of a cell. Fails:
     0.097, 0.095, 0.091 cells ($\pm 0.02$) (0.17 to 0.21; 0.45 to 0.48), about halving with each
     halving of the cell; read through the tanh model, a shock about 0.63 cells wide against
     0.29 for the exact one (0.80 to 0.89; 1.29 to 1.34).
   - (d) A perfect field holds the gas between the reflected and incident shocks at exactly 8; the
     1 % had no basis. A threshold needs the smallest feature each kind of metric responds to, and
     only one is fixed in the repository: the detector of the six shock-set metrics flags a cell
     whose neighbours' pressures differ by a ratio of 1.805 (Mach 1.3). Revised: per kind of
     metric. In that gas the density departs from 8 by up to 3.6 to 4.9 % and the pressure from
     116.5 by up to 3.0 to 7.0 %, but the largest pressure ratio across a cell is 1.013 to 1.048
     (up to 1.090; 1.131) and the detector flags no cell there on any run: negligible for the
     shock-set metrics. Pointwise metrics read the bands as part of the error in (e). For other
     feature detectors, such as `persistence_distance`, no threshold is measured: open.
   - (e) "Negligible" had no measured referent. Revised: the stored field's own error, estimated
     from the three grids by Richardson extrapolation, is below the change the mildest usable
     level of each degradation axis makes, both as RMS over the window: judgement 021's test for
     the shear layer, the noise axes left out as there. The observed order is 0.71 to 0.93 (Roy
     2005, J. Comput. Phys. 205, 131–156, Eq. 18) and the estimated error 2.1 to 3.4 % of each
     field's RMS (Eq. 22; applying both to whole-field RMS norms is our adaptation). Fails: the
     error exceeds the mildest level of 7 of the 18 other axes on at least one field and time:
     `bias`, `gain`, `translate_subpixel`, `band_attenuate`, `coarsen_bandlimited`,
     `median_blur` (pressure and velocity from $t = 0.137$, density at 0.2) and `coarsen`
     (velocity from 0.137). The mildest levels were read from the `rmse` run on the native file
     (`shocks2d_dmr_rmse`), not remeasured. Roy (2005, Sects. 3.3 and 3.3.6) states that the
     extrapolation assumes smooth solutions in the asymptotic range, which a field with shocks and
     an order below the scheme's formal one is not, so the estimate is rough; with his factor of
     safety of 3 (Eq. 25) the band is 6 to 10 %.

   Verdict: passes (a); passes (d) for the shock-set metrics and leaves it open for the rest;
   fails (b), (c) and (e), each by a measured margin. What it affects: a metric that places shocks
   against the exact front reads about half a cell of solver error (up to 0.72 on a row); a metric
   that compares a shock's profile with the exact one reads a shock about twice as thick as the
   exact viscous one; a feature detector other than the shock detector may respond to the bands;
   and at the mildest level of the seven axes in (e), a metric responds to a change smaller than
   the stored field's own error. To reverse: restore decision 6's thresholds; the quantities and
   `check_dmr.py` are unchanged.

### Log entries

**2026-11-27, dataset agent (build-order step 18).**

- Converted the run (above), checked it against its source.
- Config `kinet_double_mach_reflection`; page; dynamics figures (`python -m fmeval.cards dynamics
  kinet_double_mach_reflection`: density, pressure, both velocity components at the three times).
- Test: `test_the_double_mach_window_reproduces_the_incident_shock_and_leaves_out_still_gas`
  (`data`, `tests/test_loader_contract.py`): the incident shock's foot on rows $y = 0.60$ to $0.90$
  at $t = 0.137$ and 0.2 equals the job's measured values (`checks/check_dmr_N120.txt`) to their four
  decimals, and the columns left out are still gas.
- Runs: `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/shocks2d_dmr_rmse`,
  `shocks2d_dmr_panel`, `shocks2d_dmr_persistence`; `shocks2d_dmr_persistence_w` was stopped.
- Not verified: the cause of the thin feature above the reflected shock; whether the solver's
  pattern converges to the inviscid one on finer grids (not run).

**2026-11-28, dataset agent (a finer run, under Kareem's resolution rule of 2026-11-27).**

- **What was run.** The same case and overrides on $960 \times 240$ cells (same viscosity 0.01,
  Prandtl number 0.71, initial and boundary data, end time 0.2), from a detached worktree of kinet
  `origin/main` at `e67a1136e` (the squash merge of `perf/cleanup`; the case differs only by the
  renamed key `face_pc.max_iterations`, and the composed configuration equals the archived one
  apart from the grid, the save cadence and `io.record_populations`, the new name of
  `io.record_distributions`). A debug test to $t = 0.03$ (job 62133981, 826 steps, 1.08 s per step)
  proved the configuration and the coarse graining; the full run (job 62134603, regular queue,
  one A100) took 5992 steps, 6555 s of stepping (1.094 s per step, the debug rate), 1 h 57 min of
  job time including both coarse grainings (111 s and 76 s), after 2 h 55 min in the queue. It saved
  every second step, 2997 frames, so that a frame lies within one step ($3.4 \times 10^{-5}$) of
  every saved time of the native run: the adaptive step differs between the grids (step 2000 of the
  fine run is at $t = 0.0692$, against 0.0708 at step 1000 of the native one).
- **Coarse graining**, by kinet's own operator as the job's last step: `python -m
  kinet.apps.coarse_grain task=coarse_grain <the run's overrides> '++task.targets_spatial=[480,120]'
  task.temporal_factor=1 task.vorticity=none task.ignore_datasets=[...]`, a block mean over $2 \times 2$
  cells with no time reduction (every saved frame kept as saved), no vorticity (the run stores
  none), and the visualisation copy, the relaxation times, the temperature and the specific
  energy left out; once more to $240 \times 60$ (factor 4). It accepts the adaptive-step file; it
  rewrites `discretization.temporal.length` to the slot count (5992), which no reader here uses,
  and keeps the clock `time/time` as it was.
- **Conversion.** `convert_kinet` gained `times` (`--times`, about ten lines, tested in
  `tests/test_loader_contract.py`): on an adaptive-step run it keeps the saved frame nearest each
  given time, since `--every` counts a fixed stride back from the last frame and could not reach
  both 0.0708 and 0.1368 on a run whose step differs from the native one (its best stride was off by
  $7.6 \times 10^{-4}$ and kept a fourth frame). `python -m fmeval.data.convert_kinet <480-120 tier>
  <dest>/N240_coarse-480-120.h5 --times 0.07080358 0.13676752 0.2` wrote
  `/global/cfs/cdirs/m4790/Data/kinet/double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2/N240_coarse-480-120.h5`
  (7 402 264 bytes): the initial condition and steps 2050, 4054, 5992 at $t = 0.070835$, 0.136744,
  0.2, density, velocity and absolute pressure; checked equal to its source in every kept frame,
  field and clock, all finite. No config reads it.
- **Measured, at the stored resolution** (`checks/check_dmr_N240.txt`, `compare_N120_vs_N240cg_480x120.txt`,
  `compare_N120cg_vs_N240cg_240x60.txt`, `diagnostics_N240_full960x240_at_N120_times.txt` under the
  archive's `shocks_2d/`), native run against the coarse-grained finer run at the three stored
  times:

  | Quantity | native $480 \times 120$ | $960 \times 240$ to $480 \times 120$ | $960 \times 240$ to $240 \times 60$ |
  |---|---|---|---|
  | Smallest density, pressure at the stored frames | 0.837, 0.996 (at $t = 0.137$) | 1.400, 1.000 | 1.400, 1.000 |
  | The same over every saved frame | 0.455, 0.535 (31 frames, 5 below 99 % of ambient) | 1.226, 1.000 (2997 frames, 12 below) | 1.400, 1.000 (none below) |
  | Incident shock behind Eq. (1), rows 0.6 to 0.9, stored cells | 1.39 to 2.21 | 0.75 to 1.16 | 0.29 to 0.62 |
  | Its 10 %-to-90 % width, stored cells | 1.66 to 2.83 | 1.40 to 1.78 | 0.97 to 1.60 |
  | Relative L2 difference from the next coarser run, density / pressure / velocity | — | 3.7, 2.8, 2.5 % / 4.8, 3.6, 3.3 % / 4.1, 3.5, 3.5 % | 3.0, 2.3, 2.1 % / 4.0, 2.9, 2.7 % / 3.4, 2.8, 3.0 % |
  | Band left where the initial shock stood (the thin feature), row $y = 0.6$ at $t = 0.2$: peak above 8, width | 5.6 %, 0.133 | 3.3 %, 0.092 | 3.1 %, 0.100 |
  | Band trailing the incident shock, same row and time | 8.5 %, 0.133 | 4.8 %, 0.100 | 4.6 %, 0.100 |
  | RMS of $\lvert\rho - 8\rvert / 8$ between the reflected and the incident shock, $t = 0.2$ | 1.42 % | 0.77 % | 0.62 % |

  The coarser-run columns at $240 \times 60$ compare the native run block-averaged by 2 with the
  finer run block-averaged by 4. Read on the native $960 \times 240$ grid, the incident shock lags by
  1.5 to 2.4 of its own cells with a width of 1.9 to 2.4 of them, the same count of cells as the
  native $480 \times 120$ run: the lag and the width are set by the cell, a first-order numerical
  error that halves in length with each refinement. On that grid 878 of the 2997 saved frames fall more
  than 1 % below the ambient density or pressure (down to 0.354 and 0.154), 659 of them with one
  to three cells below a density of 1.3, and 81 of a sample of 91 such cells sit within 1.5 cells of the exact incident shock
  (`checks/dip_locations_N240_full960x240.txt`): an intermittent undershoot at the foot of the
  Mach-10 front that refinement does not remove and the block mean dilutes.
- **The thin feature** is the upper end of a band of excess density left where the initial
  discontinuity stood: in the native run's density at $t = 0.024$ to 0.15 a band parallel to the
  incident shock starts at the shock's initial position and moves with the post-shock gas, and
  its top end, cut off by the reflected shock, is the sliver above it at $t = 0.2$ (measured on the
  frames; that it is the start-up error of a shock begun as a sharp discontinuity is my reading,
  not checked against a source). On the finer run it remains, at 0.58 of the amplitude, 0.69 of the
  physical width across the row, so it neither vanished nor thinned in proportion to the cell; at
  the 30 contour levels of the job's plot it no longer shows, because 3.3 % lies within one level
  spacing of 8. The band trailing the incident shock, which meets the top face, behaves alike.
- **Verdict** (decision 6): not free of numerical artifacts at $480 \times 120$, nor at $240 \times 60$;
  the dataset is unchanged, and the native file stays its source.
- **What would meet the criterion, and its cost.** The run already ends at the last time the
  dataset reads ($t = 0.2$), and the regular queue ran at the debug rate, so neither saves time. A
  $1920 \times 480$ run would take about 12 000 steps (the step halves with the cell): 32 GPU-hours
  at the 9.7 s per step of the 31-step throughput run (`checks/timings.txt`, three progress windows,
  rising), or 15 at the per-cell rate this run measured (my arithmetic, not measured). Extrapolating
  the measured halving (an inference), it would bring the lag at $480 \times 120$ to about 0.5 cells
  and the width near 1.3, but the bands only to about 2 % and 3 %, still above (d); bands this
  persistent suggest the set-up (a sharp initial discontinuity, the imposed top shock) rather
  than the resolution (my inference; Kemm (2014) studies how this test's set-up shapes its solution
  and was not read for this point), and changing the set-up changes the problem, so it is the
  owner's call. Recorded in issue 151.
- **Deleted on Kareem's instruction of 2026-11-27** ("after you downsample you should delete the
  fine grid simulation when you are finished with it"), on 2026-11-28 once the checks above were
  saved as text: the $960 \times 240$ rollout `.../double_mach_reflection/default/2d3f49f5/tiers/full/rollout.h5`
  (49 729 181 006 bytes, with its hard link `rollout.vtkhdf`), the debug run's rollout
  (1 402 897 593 bytes, the same twice) and its two trial coarse-grained tiers (1.5 GB, 0.4 GB), and a
  trial coarse-grained file (3.4 GB). The archived configuration and command regenerate every one
  (`docs/datasets/logs/kinet_runs/shocks_2d/dmr_N240_t0p2/`). Kept on scratch until it is purged:
  the run's coarse-grained tiers `tiers/480-120/rollout.h5` (11.0 GB) and `tiers/240-60/rollout.h5`
  (2.8 GB), every saved frame on the stored grids, and the native run block-averaged to
  $240 \times 60$ under the work folder (1.4 GB).
- **The native file is now** the coarser run of a two-grid pair of the same problem, and still the
  dataset's source; `N240_coarse-480-120.h5` is the finer run on the same grid at the same times.
- Not verified: the band's cause; whether $1920 \times 480$ follows the projection; the shock
  thickness estimate in decision 6 against a computed viscous profile.

**2026-11-28, dataset agent (decision 7: the coarse-grained finer run becomes the stored field).**

- Config `kinet_double_mach_reflection`: `trajectory: N240_coarse-480-120`, the header comment
  saying which file is read, how it was made (the coarse-graining and conversion commands) and
  what remains in it, the remeasured face facts, and `complexity.label`; reader, window,
  boundaries and `time.start` unchanged.
- Remeasured on the new file (login node, the repository's `.venv`): the times 0.070835, 0.136744,
  0.2; the incident shock's foot on rows 72, 84, 96, 108 at the last two frames (2.0876, 2.1441,
  2.2003, 2.2582 and 2.8169, 2.8737, 2.9314, 2.9884, equal to `checks/check_dmr_N240.txt`), now pinned by
  `test_the_double_mach_window_reproduces_the_incident_shock_and_leaves_out_still_gas`; beyond
  $x = 3.2$ the pre-shock state to $2.3 \times 10^{-16}$ at every kept frame; the first three columns
  the inflow state to $3.2 \times 10^{-14}$ (density, velocity) and $4.3 \times 10^{-13}$ (pressure);
  the wall-normal velocity in the row next to the wall at most 0.64 against 4.7 in the window; the
  Mach stem's foot at 0.169, 1.079, 2.761 at $t = 0$, 0.071, 0.2.
- Not remeasured: the calibration scales, the shock detector's cell counts and the evaluation
  costs, which need an evaluation run, and every metric card's runs on this dataset. All were
  made on the native file; the page and the cards' config say so, and the owner's evidence step
  will replace them.
- Page rewritten for the new stored field: what it is, the block mean as part of its definition,
  what remains at the stored resolution and which metric readings it affects. Dynamics figures
  redrawn (`python -m fmeval.cards dynamics kinet_double_mach_reflection`); `python -m fmeval.cards
  catalog` rerun, with no change to `docs/catalog.json`. Issue 151 describes the dataset as it now
  is; the comment on this dataset in `configs/cards/default.yaml` says the cards' runs predate the
  change; the datasets index row and the run archive's README say which file is read.
- Deleted from scratch once the dataset read its file from CFS and every comparison was saved as
  text (Kareem's instruction of 2026-11-27): the coarse-grained tiers
  `.../2d3f49f5/tiers/480-120/rollout.h5` (11 048 693 464 bytes) and `tiers/240-60/rollout.h5`
  (2 763 322 264 bytes), and the native run block-averaged to $240 \times 60$ under
  `_work/shocks_2d/dmr_fine/old_to_240x60/` (1 368 640 616 bytes). The archived commands regenerate
  them.

**2026-11-30, dataset agent (decision 8: the $1920 \times 480$ run becomes the stored field).**

- **What was run.** The same case and overrides on $1920 \times 480$ cells, kinet `main` at
  `e67a1136e`, as one run of 12 043 steps to $t = 0.2$ in eight resumed segments on the regular
  queue (jobs 62203506, 62203522, 62213472, 62227075, 62239831, 62253211, 62267857, 62295425), after a
  debug test of a walltime stop and a resume (jobs 62189485, 62189927). 4.6 s per step, saved every
  fourth step (3022 frames), so a frame lies within two steps ($3.3 \times 10^{-5}$) of every time
  compared. Cost: 20.1 node-hours, of which 2.7 were lost to segment 62239831, killed by its time
  limit while finalising and before writing its checkpoint; later segments ran with
  `io.async_drain.margin_s=1500 io.compact_after_trim=false`, the settings to run it with
  (`docs/datasets/logs/kinet_runs/README.md`, the $1920 \times 480$ section).
- **Reduction and conversion.** kinet's coarse graining in the last job, a $4 \times 4$ block mean
  with no time reduction (1876 s), then `convert_kinet --times 0.07080358 0.13676752 0.2` to
  `/global/cfs/cdirs/m4790/Data/kinet/double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2/N480_coarse-480-120.h5`
  (7 402 264 bytes; steps 4150, 8165, 12043 at $t = 0.070828$, 0.136748, 0.2), checked equal to its
  source in every kept frame, field and clock, all finite.
- **The three grids at the stored resolution**, at the three stored times (`checks/check_dmr_N480.txt`,
  `compare_N240cg_vs_N480cg_480x120.txt`, `compare_N120_vs_N480cg_480x120.txt` and the files of
  2026-11-28 under the archive's `shocks_2d/`):

  | Quantity | native $480 \times 120$ | $960 \times 240$ by 2 | $1920 \times 480$ by 4 |
  |---|---|---|---|
  | Smallest density, pressure at the stored frames | 0.837, 0.996 | 1.400, 1.000 | 1.400, 1.000 |
  | The same over every saved frame | 0.455, 0.535 (5 of 31 frames below 99 % of ambient) | 1.226, 1.000 (12 of 2997) | 1.400, 1.000 (none of 3022) |
  | Incident shock behind Eq. (1), rows 0.6 to 0.9, stored cells | 1.39 to 2.21 | 0.75 to 1.16 | 0.28 to 0.65 |
  | Its 10 %-to-90 % width, stored cells (an exact shock reads 0.93 to 1.60) | 1.66 to 2.83 | 1.40 to 1.78 | 1.40 to 1.63 |
  | Thin-feature band, row $y = 0.6$, $t = 0.2$: peak above 8, physical width | 5.6 %, 0.133 | 3.3 %, 0.092 | 1.8 %, 0.058 |
  | Band trailing the incident shock, same row and time | 8.5 %, 0.133 | 4.8 %, 0.100 | 2.3 %, 0.075 |
  | RMS of $\lvert\rho - 8\rvert / 8$ between the reflected and the incident shock, $t = 0.2$ | 1.42 % | 0.77 % | 0.39 % |

  Relative L2 differences between successive grids in the window, at the three stored times:
  native against $960 \times 240$, density 3.7, 2.8, 2.5 %, pressure 4.8, 3.6, 3.3 %, velocity 4.1,
  3.5, 3.5 %; $960 \times 240$ against $1920 \times 480$, density 2.0, 1.7, 1.5 %, pressure 2.6, 2.2,
  1.9 %, velocity 2.2, 2.1, 2.1 %. On its own grid the $1920 \times 480$ shock trails by 1.3 to 2.4
  of its cells and is 2.6 to 3.9 of them wide; 2350 of its 3022 saved frames dip more than 1 %
  below ambient in a cell or a few (to a density of 0.49), 287 of a sample of 292 at the foot of
  the incident shock, and the $4 \times 4$ block mean removes every one. Its bands on its own grid
  have the stored peaks (1.8 %, 2.3 %) and physical widths 0.060 and 0.073.
- **The estimator's floor** (`checks/exact_shock_width.txt`, `_scripts/exact_shock_width.py`): an
  exact, infinitely thin incident shock averaged over the cells and read by `check_dmr.py` gives a
  10 %-to-90 % width of 0.93 to 1.60 cells (mean 1.38) and a foot within 0.09 cells, over 1000
  offsets of the shock within a cell. Decision 6 assumed one cell.
- **Verdict** (decision 8): better than both coarser runs on every check; passes (a), fails (b)
  narrowly, fails (c) as written while within an exact shock's reading, fails (d) and (e). Made the
  dataset at Kareem's request, the remaining artifacts stated on the page and in issue 151.
- **Files.** Config (`trajectory: N480_coarse-480-120`, its comments and label), the test's foot
  positions and times (`tests/test_loader_contract.py`), the page, this log, issue 151 and its
  index row, judgement 021's row, the comment in `configs/cards/default.yaml`,
  `dataset_specs/BUILD_ORDER.md`, the run archive, the dynamics figures; the catalog regenerated.
  Remeasured on the new file: beyond $x = 3.2$ the pre-shock state to $2.3 \times 10^{-16}$; the
  inflow columns to $2.7 \times 10^{-14}$ (density, velocity) and $5.3 \times 10^{-13}$ (pressure); the
  wall-normal velocity next to the wall at most 0.73 against 4.5 in the window; the Mach stem's foot
  at 0.169, 1.083, 2.766. Not remeasured: the calibration scales, the detector's cell counts, the
  costs and the cards' runs, all from the native file until the owner's evidence step.
- **What each file on CFS now is**, in
  `/global/cfs/cdirs/m4790/Data/kinet/double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2/`:
  `N480_coarse-480-120.h5`, the stored field; `N240_coarse-480-120.h5`, the $960 \times 240$ run
  reduced by $2 \times 2$ blocks (the stored field from 2026-11-28 to 30); `N120.h5`, the native run
  (until 2026-11-28). The two coarser ones are the comparison's coarser members.
- **Deleted on Kareem's instruction of 2026-11-27**, once the checks above were saved as text: the
  rollout `.../double_mach_reflection/default/3de3ca96/tiers/full/rollout.h5` (200 568 030 275 bytes,
  with its hard link `rollout.vtkhdf`) and the tier `tiers/480-120/rollout.h5` (22 203 411 536 bytes);
  kinet removed the run's six checkpoints (552 967 325 to 552 967 411 bytes each) itself when the run
  completed. Earlier: the debug rollout (8 995 073 602 bytes, with its hard link) and its two
  checkpoints (552 967 303 and 552 967 367 bytes) on 2026-11-28, and a 143 948 761 623-byte partial
  compaction file left by the killed segment on 2026-11-29. The archived configuration regenerates
  every one.
- Not verified: the bands' cause; whether a solver with less start-up error would remove them.

### Open points

- The stored field, the finest of three grids, still carries numerical artifacts: a shock lag under
  two thirds of a cell and bands of about 2 % (decisions 6 to 8; issue 151). Kareem does not want
  finer reruns.
- The calibration scales, the detector's cell counts and the costs above, and every metric card's
  run on this dataset, were measured on the native file; they describe it until the evaluation is
  rerun on the present one (the owner's evidence step).
- Every frame of every run is reproducible from the archived configurations and commands; the
  native raw run is on scratch until about eight weeks after 2026-11-27.
- `persistence_wasserstein` does not finish a frame (issue 144).
- The non-square window makes the spectral degradations' cutoffs anisotropic (issue 046).

### 2026-11-30, page agent (the page brought to the dataset-page standard, with a video of the native run)

- **Built on** commit `7ba83d1` (decision 8: the $1920 \times 480$ run is the stored field). The
  page's facts are that commit's; they were moved, not re-derived, and a script compared the old
  and new text: every number, every name in backticks and every link of the old page survives.
- **Reorganised** into the five standard sections. "The run" was split: the solver and the
  reduction went to "How it was generated", with a table of the key variables and where each is
  set and links on GitHub to the configuration and to `kinet_runs/shocks_2d/dmr_N480_t0p2/`
  (`config.yaml`, `RUN.txt`); its list of what remains in the field went to "Why this is the
  right test" as the limits, now ordered by the five parts of decision 6's test and saying which
  it passes and fails and what each means for a metric, in the words of decision 8; the stills,
  their caption and the Mach stem's foot positions went to "The dynamics". The variations table
  became a subsection of "How it was generated", with links to the configuration, the solver
  configuration and the two coarser runs' archive folders. "The window, and what the faces are",
  "What the evaluation sees" and "References" follow unchanged.
- **Owner's decisions stated, not reopened:** the grid is his choice, no finer run will be made
  (issue 151, decision 8), and nothing is simulated above Reynolds number 5e4 (judgement 021,
  where he gave it for the turbulence runs).
- **Gaps filled, each source opened on 2026-11-30:**
  - Kemm (2014), arXiv:1404.6510 v2, read in full (downloaded to
    `/pscratch/sd/k/khegazy/tmp_dataset_pages/dmr_work/kemm/`): the slip lines from both triple
    points (Sect. 1, Fig. 1); the problem as "a famous test for the quality of a Riemann solver",
    suggested by Woodward and Colella "as a benchmark for Euler codes" (Sect. 1); the self-similar
    structure (Sect. 1); the set-up's states, $x_0 = 1/6$, domain and $t = 0.2$ (Sect. 2) and the
    default $\Delta x = 1/480$ (Sect. 3). It also bears on the bands' cause, which this log had
    left unchecked against a source: Kemm finds in the standard set-up two numerical artifacts, one
    from the shock imposed on the top face and one from the under-resolved initial shock, the
    second not removed by smoothing the initial shock (Sect. 5) and "essentially impossible to get
    rid of" (Sect. 6), and at $\Delta x = 1/120$ not distinguishable from the secondary slip line
    (Sect. 2, Fig. 2). The page says the bands here are probably the same two artifacts, as our
    reading from a different scheme, not checked. Kemm does **not** print the top face's shock
    position, which the page had attributed only to spec 03's derivation.
  - Vedral, Rupp and Kuzmin (2024), arXiv:2407.04646 v1, Sect. 7.3.3, read from arXiv's HTML: the
    top face's post-shock condition for $x < 1/6 + (1 + 20t)/\sqrt3$, "the exact motion of the
    initial Mach 10 shock", and the initial front $x < 1/6 + y/\sqrt3$, which are Eq. (1) of the
    page at $y = 1$ and $t = 0$; the post-shock velocity $8.25$ at 30 degrees, which agrees with the
    page's $(7.1447, -4.125)$; the problem still used, as "the double Mach reflection problem of
    Woodward and Colella", to compare schemes.
  - Woodward and Colella (1984): **not opened.** The DOI resolves to Elsevier, which returned
    HTTP 403; Semantic Scholar marks the paper closed with its abstract elided. Its abstract was
    read on the University of Minnesota's record (experts.umn.edu): a comparison of numerical
    methods for flows with strong shocks, "illustrated by computed results for three test
    problems", which the abstract does not name. That the double Mach reflection is one of them is
    cited from Kemm and from Vedral et al.
- **The video.** The stored file holds three frames, so the configuration's own video would be
  three frames at one per second, the stills in turn; it was drawn to
  `/pscratch/sd/k/khegazy/tmp_dataset_pages/dmr_work/three_frame/` (3 frames, 3.0 s, 10 570
  bytes), confirmed so, and not committed. The $1920 \times 480$ run's 3022 saved frames and the
  $960 \times 240$ run's were deleted (entries of 2026-11-28 and 2026-11-30). What is left on
  scratch under `/pscratch/sd/k/khegazy/kinet_datasets/`: the native run's rollout,
  `shocks_2d/double_mach_reflection/double_mach_reflection/default/a90f3f06/tiers/full/rollout.h5`
  (131 265 936 bytes, 31 saved frames), and the throughput runs under `shocks_2d/_throughput/`,
  which stop by $t = 0.0156$ with at most 9 saved frames (their `RUN.txt` under
  `kinet_runs/shocks_2d/tput_dmr_*`); the `2d3f49f5` and `3de3ca96` tiers and the debug runs'
  folders are empty. So the video is of the native run:

  ```bash
  python -m fmeval.data.convert_kinet \
      /pscratch/sd/k/khegazy/kinet_datasets/shocks_2d/double_mach_reflection/double_mach_reflection/default/a90f3f06/tiers/full/rollout.h5 \
      /pscratch/sd/k/khegazy/tmp_dataset_pages/dmr_work/native/N120_every1.h5 --every 1
  python -m fmeval.cards dynamics kinet_double_mach_reflection --video density \
      --override dataset.path=/pscratch/sd/k/khegazy/tmp_dataset_pages/dmr_work/native/N120_every1.h5 \
      --override dataset.time.start=0
  ```

  The converted file (57 168 392 bytes, steps 0 to 2900 every 100 and 2967, $t = 0$ to 0.2)
  equals `N120.h5` at its three shared steps to 0.0 in every field. The configuration's reader is
  `kinet_raw`, so the video shows the run, read through the configuration's own window and fields.
  `docs/datasets/_generated/kinet_double_mach_reflection_dynamics.webm` and its JSON: frames 0 to
  30 at a stride of 1, 31 frames at 3 per second, 10.33 s, 22 265 bytes, VP9 yuv420p, 600 × 500,
  colour range 0.45480 to 22.191. ffprobe read 31 frames; frames 10 ($t = 0.0708$) and 30
  ($t = 0.2$) were extracted and looked at: the pattern, the jet and the faint band behind the
  incident shock show. The colour range's bottom is a one-cell dip of the native run at
  $t = 0.130$; each of its five dips below the unshocked state lies within 1.4 cells of Eq. (1)
  (measured for this page). The caption says it is the native run, how it differs from the stored
  field, and the overrides; the frame titles name the configuration.
- **Cannot be regenerated after the purge.** The native rollout and the converted file are on
  scratch, purged about eight weeks after 2026-11-27. After that the video needs the native run
  made again from `docs/datasets/logs/kinet_runs/shocks_2d/dmr_N120_t0p2/` (one A100, kinet
  `perf/cleanup` at `d1cd353b83e9`, 2967 steps at the 0.30 s per step of `BUILD_ORDER.md` step 18)
  and the commands above. A video of the stored field needs the $1920 \times 480$ run made again
  (about 20 node-hours, the entry of 2026-11-30), saved densely and reduced the same way.
- **Test.** `PAGES_NOT_YET_ON_THE_STANDARD` and its skip removed from `tests/test_documentation.py`:
  this was its last page, so every dataset page is now held to the standard.
- **Found out of date, not changed** (outside this page): the row of `docs/datasets/README.md`
  still says "a 960 × 240 run block-averaged to 480 × 120"; `proposals/EXP-shock_set_distance-2d-shock-dataset.md`
  still says the finer grids "were not run" and gives the dataset as "480 x 120 cells".
- Not verified: that the bands are Kemm's two artifacts; whether the viscosity changes the
  pattern's shape at small scales; Woodward and Colella's own text.

### 2026-11-30, rename agent (the solver named NeurDE; the shock-width wording corrected)

- **Why.** Kareem, 2026-11-30: "Make sure the simulated datasets say with what code they were generated from. For kinet, use NeurDE, I will be changing the repo name from kinet to NeurDE." The page's prose now calls the solver NeurDE. Identifiers keep `kinet`,
  because renaming them would break configurations, commands, data paths and links: configuration
  names, the readers, the converter, data paths, `kinet_runs/`, module paths such as
  `kinet/reference/...`, and anything in backticks. The repository is linked as `khegazy/kinet`,
  which GitHub redirects after a rename. `## How it was generated` says once, in the same sentence
  as every other page, that NeurDE was previously named kinet and which names keep the old one.
- **Code now stated** in `## How it was generated`, with a new `Code` row: NeurDE `origin/main` at
  `e67a1136e` with no uncommitted changes for the stored $1920 \times 480$ run
  (`shocks_2d/dmr_N480_t0p2/RUN.txt`) and the $960 \times 240$ run (`dmr_N240_t0p2/RUN.txt`);
  the native run on `perf/cleanup` at `d1cd353b8` (`dmr_N120_t0p2/RUN.txt`).
- **The shock-width wording corrected.** The page's third test said the field's width is one
  "an exact shock averaged onto these cells also reads" and that "the field's shock is as thin as
  this measure can show"; issue 151 said the width is "within what an exact sharp shock averaged
  onto these cells reads"; judgement 021 said "the field meets the latter". Decision 8's numbers
  are 1.40 to 1.63 stored cells for the run against 0.93 to 1.60 for an exact shock, so the
  widest reading is 0.03 cells above the exact shock's widest: close to, not within. All three
  now say so, quoting 1.63, 1.60 and the 0.03 difference from decision 8; no number changed. The
  same overstatement in decision 8 ("as thin as this measure can show") and in the entry of
  2026-11-30 ("within an exact shock's reading") stays as written, the log being append-only;
  this entry supersedes both.
- **Verified:** a script compared the page before and after: every number, link and backticked
  token survives; the default test suite, `python -m fmeval.cards check --all` and
  `mkdocs build --strict` pass. No number changed.

### 2026-11-30: the pictures drawn on the tested grid (pictures agent)

- **Why.** Kareem, 2026-11-30: "When displaying results, you should show them at the spatial resolution that the metrics are being tested on, unless the video becomes way too large." `python -m fmeval.cards dynamics` now draws every frame through `fmeval.remap.onto_analysis_grid`, the function the evaluation calls, with the configuration's `analysis_grid.resolution`, after recomputing derived fields as `evaluate.py` does (`RecomputingTrajectory` when `recompute_derived` is set); each JSON records `stored_grid`, `analysis_resolution`, `coarsening_factor`, `remap` and `drawn_grid`, and each frame title names the grid drawn.
- **What changed.** The owner's decision of 2026-11-30, "yes, use the three stills for double Mach reflection": the video of the native $480 \times 120$ run is removed from the page and its files (`kinet_double_mach_reflection_dynamics.webm` and `.json`) deleted from `docs/datasets/_generated/`. The metrics score each of the three stored frames on its own and no test uses the motion between them, so the page shows those three frames. The four stills were redrawn on the $384 \times 120$ cells of the window read, which is the tested grid (no analysis grid is set), so their numbers are unchanged; the caption now says they are exactly the three scored frames. The subsection "Why there is no video of the stored field" is replaced by one sentence; the deleted dense output of the $1920 \times 480$ and $960 \times 240$ runs and the cost of a rerun stay recorded in the entries above. The scratch file the video was drawn from, `/pscratch/sd/k/khegazy/tmp_dataset_pages/dmr_work/native/N120_every1.h5`, is no longer needed by the page; it was not deleted.
- **Verified.** Every new frame title, still and an extracted pair of frames of every video looked at; the default test suite, `python -m fmeval.cards check --all` and `mkdocs build --strict` pass (details in the commit messages).

### 2026-11-30, grid-test agent (decision 9: the five tests read against the exact solution)

- **Why.** Kareem's question about test (c), quoted in decision 9: a perfect shock could fail it.
  No simulation was run; every input is a file already on CFS.
- **What was done.** `_scripts/grid_tests_dmr.py` (new, prototype quality) reads the three stored
  files and writes `checks/grid_tests_dmr.txt`. It imports `front` and `width` from
  `check_dmr.py`, `uniform_region` (the gas the exact solution holds at the post-shock state, now
  a function of `compare_dmr.py` that its own diagnostics call) and the repository's `shock_mask`
  and `rmse`, and computes the exact viscous incident shock from the one-dimensional
  Navier–Stokes equations. `check_dmr.py` and `compare_dmr.py` now import `hdf5plugin` only if
  it is installed, since a converted file needs no blosc2 filter; `compare_dmr.py` on the stored
  $960 \times 240$ and $1920 \times 480$ files reproduces `checks/compare_N240cg_vs_N480cg_480x120.txt`
  line for line at the three evaluated times. Run with the `rmse` results of
  `/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/shocks2d_dmr_rmse/rmse_1795825604`:
  `PYTHONPATH=. python -B docs/datasets/logs/kinet_runs/shocks_2d/_scripts/grid_tests_dmr.py <that run>/data/results.csv`.
- **Found** (decision 9 has the numbers): the 1.5 was a heuristic; a perfect field failed the old
  test (c) on about half the row-times and passed the other four; the old tests' 0.5 cell, 1 %
  and "negligible" had no measured basis. Revised, the stored field passes (a), passes (d) for the
  shock-set metrics, and fails (b), (c) and (e) by measured margins.
- **Files.** This log (decision 9 and this entry), the page's limits and references, issue 151,
  judgement 021's row, `kinet_runs/README.md`, the scripts and the check above. The page's
  section "The dynamics" was not touched.
- Not verified: that NeurDE's 16-velocity kinetic model has the Navier–Stokes shock structure at
  Mach 10 (a kinetic shock may be thicker; a grid-independent part of the width excess would show
  it, and the excess's halving with each halving of the cell, 0.47, 0.19, 0.09, leaves little
  room for one, by our reading); that the stored rows sample offsets evenly enough for the pooled
  mean to equal the mean over offsets (37 rows at steps of $1/\sqrt3$ of a cell); the mildest
  ladder levels on the stored file rather than the native one; that the shock detector flags the
  same cells for a shock 0.6 cells wide as for the exact one.

### 2026-12-01: old scratch output deleted (cleanup agent)

- **Why.** Kareem, 2026-12-01: "removed old stuff if it is not being used and if it will not be
  used in the future". An audit listed the project's own files that nothing reads and nothing
  will, and the coordinating session deleted them on 2026-12-01. The audit's table is not
  committed, so this entry is the deletion record for this page.
- **Deleted from scratch** (a folder's size counts a hard-linked `rollout.h5` and
  `rollout.vtkhdf` pair twice):
  - `/pscratch/sd/k/khegazy/kinet_datasets/shocks_2d/_throughput` (399 892 444 bytes): the
    throughput runs of 2026-11-27 (`tput_*`, the double Mach reflection's and those of the vortex
    and oblique cases), not datasets. This supersedes the page agent's entry of 2026-11-30, which
    lists them among what is left on scratch; their records stay in
    `kinet_runs/shocks_2d/tput_*/`.
  - `/pscratch/sd/k/khegazy/kinet_worktrees/dmr_fine` (28 001 232 bytes): the NeurDE worktree of
    the $960 \times 240$ and $1920 \times 480$ runs. Its commit `e67a1136e` is on NeurDE's `main`,
    so `git worktree add <path> e67a1136e` in a NeurDE checkout recreates it;
    `kinet_runs/shocks_2d/_scripts/env_dmr_fine.sh` and the runs' `RUN.txt` still name the old path.
  - `/pscratch/sd/k/khegazy/fm_worktrees/site_dmr_1920` (116 843 470 bytes): a test build of the
    documentation site.
- **Already gone.** The converted native run cited by the page agent's entry of 2026-11-30,
  `/pscratch/sd/k/khegazy/tmp_dataset_pages/dmr_work/native/N120_every1.h5`, was deleted on
  2026-11-30 (its size was not recorded); the first command of that entry remakes it from the
  native rollout `a90f3f06`, which stays on scratch. The video drawn from it was replaced by the
  three stills on 2026-11-30 (the pictures agent's entry).
- No configuration read any deleted file, and no number of any measurement changed.
