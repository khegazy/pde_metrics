# `persistence_wasserstein` is too slow to run on the turbulence evidence datasets

**Category:** compute
**Priority:** medium. The card cites only `forecast_re5e4`, so its numbers on the turbulence
ladder of `kinet_re5e4` are missing.
**Status:** open. On Kareem's instruction (2026-11-04) the metric is not run on `kinet_re5e4`
for now; it is listed under `not_run` in its `card.yaml`, citing this issue. (`kinet_re1e6`,
held back with it, was withdrawn as a dataset on 2026-11-28.)

## Context

`persistence_wasserstein` is the 1-Wasserstein distance between two fields' sublevel-set
persistence diagrams, with the L-infinity ground norm (Cohen-Steiner et al. 2010, Sect. 3),
computed with Hera at relative error delta = 1e-6 (judgement 018). A vorticity field of the
turbulence datasets has thousands of features, so each diagram has thousands of points, and every
comparison solves an approximate optimal matching between them. The degradation ladder needs one
comparison per frame, severity level and field.

## Evidence

Off-run timings on `kinet_re5e4` frame 5000, vorticity, all homology dimensions, delta = 1e-6
(`agent_logs/2026-11-03-update_metric_eval_principles/task-metrics-topology-shocks.md`):

| Analysis grid | Blur, sigma 1 | Noise, 0.1 |
|---|---|---|
| 256 x 256 | 5.6 s | 23.9 s |
| 128 x 128 | 0.18 s | 2.9 s |
| 64 x 64 | 0.015 s | 0.078 s |

The final evidence pass of `update_metric_eval_principles` (code at `adbdc88`) ran it as 12 frame
shards on `kinet_re5e4` (14 frames, 91 severity levels over 23 axes, density and vorticity,
256 x 256) and 2 on `kinet_re1e6` (81 frames, 128 x 128). The 14 processes shared the login node's
cap of 32 cores per user (`cpu.max` 3200000/100000). None had finished after about 9.75 hours
(launched 09:04, stopped 18:50), and they were stopped. Every other metric's shard on the same
runs finished within about 3 hours.

On `kinet_double_mach_reflection` (2026-11-27), one frame (t = 0.071) of density on its 384 x 120
window with the default ladder did not finish within 900 s and was stopped; `persistence_distance`
on the same frame took 9.3 s of metric time (21 s wall with the ladder). On the candidate runs of
`kinet_isentropic_vortex_mu1em7` (512^2) and `kinet_oblique_riemann_45deg` (the 264^2 window), with
no ladder, it took 1.4 s and 0.4 s per frame.

On `kinet_forced_re40k` (2026-11-27, its earlier native $1024^2$ file; the $2048^2$ run
block-averaged to the same grid that replaced it on 2026-11-28 has the same grid, frames and
scales, so the cost is expected to be the same, not measured), one frame (step 140 000) of density
and vorticity with the default ladder did not finish within 900 s on the 64 analysis grid nor within 900 s on the 128
grid (both stopped by `timeout`;
`/pscratch/sd/k/khegazy/fluid_metrics_results/build_datasets/forced_cost/logpw64.txt` and
`logpw128.txt`; a second run at 64 stopped after 560 s, `logpw64b.txt`), which is at least 4.9 s per
comparison; `persistence_distance` on the same frame took 60 s of metric time at 256 and 204 s at
512. Whether one input stalls or every comparison is slow was not diagnosed. The 64 grid is the
coarsest that keeps that dataset's forcing shell, so options 1 and 4 below do not help there,
and its configuration sets no `slow_metrics`.

## Options

1. Run it at a 128 x 128 analysis grid, which is roughly 8 to 30 times faster per comparison. The
   card would then report a different resolution from the other metrics on `kinet_re5e4`, which
   its run summary must say.
2. Use Hera's default delta = 0.01: 1.5 times faster, with a relative change of 2.3e-4 in the
   distance on the measured pair. Alone this does not bring the run within a working day.
3. Run the 256 x 256 ladder on compute nodes under an allocation, as many shards as there are
   frames, instead of on a login node.
4. Fewer frames: a larger `dataset.time.reduction` for this metric alone.

Options 1 and 4 can be stated in a dataset's configuration since step 32 of
`dataset_specs/BUILD_ORDER.md` (2026-11-27): `slow_metrics: {persistence_wasserstein:
{analysis_resolution: 128, every: 4}}`, or the same with `+dataset.slow_metrics.<metric>=...` on
the command line. The metric then runs in a pass of its own at that grid, its rows carry the grid
in `analysis_grid`, and it sits in a folder of its own outside the comparison folder. Which grid
and stride to use per dataset is not chosen. Neither option avoids a stall inside Hera on one
input (`docs/datasets/logs/advecting_blobs.md`, `sedov_taylor.md`); a time limit per evaluation
is not built, because Hera does not return control to Python while it runs, so a limit would
need a process per evaluation.
