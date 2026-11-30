# The Reynolds ladder has one member: four cannot be read and one was withdrawn

**Category:** data generation required
**Priority:** medium
**Status:** open. The ladder has one member, `kinet_re5e4`, so it compares nothing. The
Re = 6.25e4, 7.5e4, 8.75e4 and 1e5 runs cannot be opened, and the Re = 1e6 run `kinet_re1e6`,
its second member from 2026-11-04, was withdrawn on 2026-11-28 because its 1024^2 grid does not
resolve that Reynolds number (`docs/datasets/logs/reynolds_ladder_2d.md`, "The reference rebuilt
on a fine grid", sections 3 and 7). The comparison itself is built:
`python evaluate.py -m dataset_family=<name> ...` runs every member of a family and gathers
them into one folder (`fmeval.io.FamilyComparison`), whose report section 12
(`complexity_response`) draws each member's rank correlation, Gaussian-impostor damage and
sensitivity level against its complexity rank. The sweep's option,
`configs/dataset_family/reynolds_ladder_2d.yaml`, was removed with `kinet_re1e6`, because a
sweep needs two members (`tests/test_configs.py`).

## Context

The question is whether a metric's behaviour holds as physical complexity rises. A metric that
is monotone at Re = 5e4 and scrambles at a higher Reynolds number is not trustworthy for a
foundation model. Two members show whether a statistic moves with Reynolds number; they cannot
show how.

## Evidence

Under `datasets/kinet/doubly_periodic/old/` (checked 2026-11-04, h5py 3.16, HDF5 2.0):

| Re | File the member should use | State |
|---|---|---|
| 6.25e4 | `WeaklyCompIsoT_Re-625e2_.../D2Q9_shape-512-512_T-20000_H-243712.h5` | does not open |
| 7.5e4 | `WeaklyCompIsoT_Re-75e3_.../D2Q9_shape-512-512_T-20000_H-a7fd0a.h5` | does not open |
| 8.75e4 | `WeaklyCompIsoT_Re-875e2_.../D2Q9_shape-512-512_T-20000_H-205256.h5` | does not open |
| 1e5 | `WeaklyCompIsoT_Re-1e5_.../D2Q9_shape-512-512_T-20000_H-3ab478.h5` | permission denied (group `jalb`) |

"Does not open" is h5py's "bad object header version number". Each such file's superblock has
the file-consistency flag set and an end-of-file address of 2048 bytes, and its root object
header is all zeros: the HDF5 metadata was never written. The T = 10000 runs at 6.25e4 and 8.75e4
(`H-a6b5d2`, `H-2a5d90`) are in the same state, as are the 512^2, 128^2 and two of the 256^2
Re = 5e4 runs there. Only the 1e5 run's 64^2 coarse-grained copy opens, which is below the
family's 128^2 analysis grid.

Why the T = 20000 files: at Mach 0.1 a 512^2 run takes two solver steps per step of a 256^2 run
over the same physical time, and the run configs (`configs/<hash>.yaml` beside each file) give
the same initial condition (lambda 80, epsilon 0.05, density 1) and a run length of 20000 steps
on 512^2, the span of `kinet_re5e4`'s 10000 on 256^2. The T = 10000 files on 512^2 cover half of
it.

## What is needed

A second member and more, each a run of the same shear layers (lambda 80, epsilon 0.05,
density 1, Mach 0.1, end time 2.2553) at a Reynolds number **below 5e4**. Kareem, 2026-11-29:
"Because this is a chaotic system there will be a divergence unless the resolution becomes very fine. Simulating at 1024 is too expensive. Do not simulate above Re=50000, if you want other Reynolds numbers the pick smaller ones". So no simulation is run above Re = 5e4, and a new member is at a lower Reynolds number
(`dataset_specs/BUILD_ORDER.md`, decision 20). Earlier, on Re = 1e6 (2026-11-28): "That is very
high".

- **Simulate it** with the current kinet on a grid fine enough for its Reynolds number, stored
  by coarse graining, as `kinet_re5e4` was rebuilt (`judgements/021`; the configuration is under
  `docs/datasets/logs/kinet_runs/shear_layer_fine/`). Re = 5e4 needed 2048^2; a lower Reynolds
  number needs less.
- **The four files above are not members** under that rule: they are at Re = 6.25e4 to 1e5.
  They are also 512^2 runs of the older kinet, so by the measurement that withdrew `kinet_re1e6`
  they would carry more solver error than `kinet_re5e4` does now (an inference: at Re = 5e4 a
  512^2 run's vorticity error on the stored grid is 7% at the median frame), and they use the old
  dataset names (`rho`, `u`, `t`), which `kinet_raw` does not read.

Either way each member needs a config that inherits `_reynolds_ladder_2d`, with
`reader: {frame_stride: N}` if it stores N frames per frame of the 256^2 clock, its rank and
parameters under `complexity`; the sweep option restored with the members' names; and its
severity calibration checked at the family's analysis grid (`AGENTS.md` §5).
`configs/dataset/kinet_re1e6.yaml` and `configs/dataset_family/reynolds_ladder_2d.yaml` in the
git history (both removed 2026-11-28) are the patterns.

## Related

`configs/dataset/_reynolds_ladder_2d.yaml`; `judgements/021`;
`docs/datasets/reynolds_ladder_2d.md`.
