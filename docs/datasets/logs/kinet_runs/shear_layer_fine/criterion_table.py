"""Set each grid's estimated solver error against the mildest degradation levels (prototype).

Research-grade record of the grid choice of 2026-11-27. Inputs: the JSON that
compare_shear_grids.py wrote for the 256, 512, 1024 and 2048 runs, and the results.csv of the
recorded evidence run on kinet_re5e4 (frames 2000 to 10000, every 50th), whose `energy_changed`
is the energy of each level's change over the field's fluctuation energy, so its square root is
the same relative L2 change, rms(change) / rms(fluctuation), that compare_shear_grids.py reports.

Error estimate (Richardson, second order; the measured ratio of successive differences is 4.0
to 4.2 over the window): the finest run's error is e_2048 = d(1024, 2048) / 3, and a coarser
run's error is its difference from the finest plus that, e_N = d(N, 2048) + e_2048, on each
stored grid. Gain and bias change every field by exactly 0.01 of its fluctuation rms at their
mildest strength by construction (configs/degradation/default.yaml), multiplicative noise at
1e-4 changes velocity and vorticity by 1e-4 (same file), and additive noise by 1e-3; the other
axes are read from the evidence run, at their mildest level that is not flagged degenerate.

For each grid, field and axis: the fraction of the 161 frames at which e_N is below the level's
change at the same frame, and the median and largest ratio e_N / change. Then, per stored grid,
each coarser run's statistics against the finest run's over the same frames: relative energy
and enstrophy, the velocity energy in each octave shell, the vortex-core separation and the
relative circulation (compare_shear_grids.py defines each).

Usage: python criterion_table.py CONV.json RESULTS.csv OUT.txt
"""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

FIELDS = ("density", "velocity", "vorticity")
CONSTRUCTED = {"gain": {f: 1e-2 for f in FIELDS}, "bias": {f: 1e-2 for f in FIELDS},
               "multiplicative_noise": {"velocity": 1e-4, "vorticity": 1e-4},
               "additive_noise": {f: 1e-3 for f in FIELDS}}
NOT_AXES = ("identity", "mean_field", "gaussian_impostor", "uncorrelated")


def main(conv: str, results: str, out: str) -> None:
    r = json.load(open(conv))
    steps = np.asarray(r["steps_256"])
    window = (steps >= 2000) & (steps <= 10000)
    df = pd.read_csv(results, usecols=["field", "metric", "degradation", "level", "frame_index",
                                       "energy_changed", "severity_degenerate"])
    d = df[(df.metric == "mse") & (df.level > 0) & ~df.severity_degenerate.astype(bool)
           & ~df.degradation.isin(NOT_AXES)]
    mild = d[d.level == d.groupby(["field", "degradation"])["level"].transform("min")]
    frames = steps[window]
    change = {}
    for (fld, axis), g in mild.groupby(["field", "degradation"]):
        s = g.drop_duplicates("frame_index").set_index("frame_index")["energy_changed"]
        if set(frames) <= set(s.index):
            change[(fld, axis)] = np.sqrt(s.loc[frames].to_numpy())
    for axis, per in CONSTRUCTED.items():
        for fld, v in per.items():
            change[(fld, axis)] = np.full(len(frames), v)
    lines = []
    for g, res in r["grids"].items():
        pairs = res["pairs"]
        finest = max(int(p.split("-")[1]) for p in pairs)
        coarser = sorted({int(p.split("-")[0]) for p in pairs if p.endswith(f"-{finest}")})
        lines.append(f"\n=== stored grid {g}^2, frames 2000-10000 every 50 (161), estimated error "
                     f"e_N against the mildest level of each axis")
        for fld in FIELDS:
            e_f = np.asarray(pairs[f"{finest // 2}-{finest}"][fld])[window] / 3.0
            est = {finest: e_f}
            for n in coarser:
                est[n] = np.asarray(pairs[f"{n}-{finest}"][fld])[window] + e_f
            lines.append(f"\n{fld}: estimated error, median / largest over the window: " + "; ".join(
                f"{n}: {np.median(e):.1e} / {e.max():.1e}" for n, e in sorted(est.items())))
            lines.append(f"  {'axis (mildest level)':24s} {'change median':>13s}  " + "  ".join(
                f"{n:>5d}: below / med ratio / max ratio" for n in sorted(est)))
            for (f2, axis), c in sorted(change.items(), key=lambda kv: np.median(kv[1])):
                if f2 != fld:
                    continue
                cells = []
                for n, e in sorted(est.items()):
                    ratio = e / c
                    cells.append(f"{n:>5d}: {np.mean(ratio < 1):5.0%} / {np.median(ratio):8.2g} / "
                                 f"{ratio.max():8.2g}")
                lines.append(f"  {axis:24s} {np.median(c):13.2e}  " + "  ".join(cells))
        chain = sorted(n for n in [*coarser, finest] if f"{n}-{2 * n}" in pairs)
        lines.append(f"\n--- ratio of successive differences d(N/2, N) / d(N, 2N) on {g}^2 "
                     "(4 for a second-order error), at steps of the 256 clock")
        show = [i for i, s_ in enumerate(steps) if s_ in (50, 1000, 2000, 3000, 4000, 5000, 6000,
                                                          7000, 8000, 9000, 10000)]
        for fld in FIELDS:
            for lo, hi in zip(chain[:-1], chain[1:]):
                a = np.asarray(pairs[f"{lo}-{hi}"][fld])
                b = np.asarray(pairs[f"{hi}-{2 * hi}"][fld])
                lines.append(f"  {fld:9s} d({lo},{hi})/d({hi},{2 * hi}): " + " ".join(
                    f"{steps[i]}:{a[i] / b[i]:.2f}" for i in show))
        stats = res["stats"]
        fin = stats[str(finest)]
        idx = np.flatnonzero(window)
        lines.append(f"\n--- statistics against the finest ({finest}) on {g}^2 over the window, median "
                     "and largest absolute value")
        for n in sorted(stats, key=int)[:-1]:
            s = stats[n]
            e = np.abs(np.asarray(s["energy"]) / np.asarray(fin["energy"]) - 1)[window]
            z = np.abs(np.asarray(s["enstrophy"]) / np.asarray(fin["enstrophy"]) - 1)[window]
            oc = np.abs(np.asarray(s["octave_energy"]) / np.asarray(fin["octave_energy"]) - 1)[window]
            sep = np.array([[np.hypot(*((np.asarray(s["vortices"][i][c][:2])
                                         - np.asarray(fin["vortices"][i][c][:2]) + 128) % 256 - 128))
                             for c in ("positive", "negative")] for i in idx])
            circ = np.array([[abs(s["vortices"][i][c][2] / fin["vortices"][i][c][2] - 1)
                              for c in ("positive", "negative")] for i in idx])
            lines.append(f"  run {n}: energy {np.median(e):.1e} / {e.max():.1e}; enstrophy "
                         f"{np.median(z):.1e} / {z.max():.1e}; vortex separation (256 cells) "
                         f"{np.median(sep):.2f} / {sep.max():.2f}; circulation {np.median(circ):.1e} / "
                         f"{circ.max():.1e}")
            lines.append("    octave shells 1, 2, 4, ...: " + "  ".join(
                f"{a:.1e}/{b:.1e}" for a, b in zip(np.median(oc, 0), oc.max(0))))
    open(out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
