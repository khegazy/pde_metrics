"""Bow-shock quality and grid-refinement difference of the kinet Mach 1.8 cylinder runs (prototype).

Kareem's rule of 2026-11-27 asks that a simulation be fine enough that its artifacts are small to
negligible. This script measures, on the stagnation line (the row through the cylinder's centre)
and in the shock layer, what the rule is about, for any number of runs, each a kinet rollout
(grouped layout, ``observables/...``) or a converted flat file (``kinet_raw`` layout):

* the density jump across the normal part of the bow shock, against the Rankine-Hugoniot ratio
  rho2/rho1 = (gamma + 1) M^2 / ((gamma - 1) M^2 + 2), the normal-shock relation that follows
  from conserving mass, momentum and energy across a stationary normal shock in a perfect gas
  (derived in docs/datasets/logs/supersonic_cylinder.md, 2026-11-27 entry). Behind a bow shock the subsonic flow keeps compressing toward the
  stagnation point, so the post-shock density is the line fitted to the profile behind the
  shock, evaluated at the shock's centre (the point of steepest rise);
* the shock width, (rho2 - rho1) / max d rho/dx (the maximum-slope thickness), and the distance
  between the 10% and 90% points of the jump, in the run's own cells;
* overshoot: the largest excess of the profile over that fitted line behind the shock, and the
  largest departure from the inflow ahead of it, both over the jump;
* grid-scale ripple: the rms of the second difference over 4 (the amplitude of a two-cell
  oscillation), along x and along y, in the shock layer (rows within 15 cells of the centre at
  500 x 300, between three widths behind the shock and 12 cells ahead of the body) and in the
  upstream stream, over the jump;
* non-finite values in every stored frame;
* with ``--reference`` and ``--candidate`` (two converted files on one grid), the relative L2
  difference of each field inside the dataset's window at each evaluated frame, over the norm
  of the reference field and over the norm of its departure from the inflow state, and the share
  of the squared difference that lies in the shock band (cells where either density gradient
  exceeds 0.05 per cell).

Usage:
  python -B cylinder_refinement_check.py runs NAME=PATH[:SCALE] ... --frames 120 160 200
  python -B cylinder_refinement_check.py diff REFERENCE CANDIDATE --frames 120 160 200
SCALE is the run's cells per cell of the 500 x 300 grid (2 for a 1000 x 600 rollout), so that
the fit windows and the ripple region cover the same physical region on every grid. Frames are
indices into the stored time axis of a flat file, or saved-step numbers for a rollout.
"""

from __future__ import annotations

import argparse
import json

import h5py
import numpy as np

from fmeval.data.kinet_raw import KinetRawTrajectory

GAMMA, MACH = 1.4, 1.8
#: The dataset's window, cells [start, stop) per axis (configs/dataset/kinet_supersonic_cylinder.yaml).
WINDOW = ((0, 144), (6, 294))
RH_DENSITY = (GAMMA + 1) * MACH**2 / ((GAMMA - 1) * MACH**2 + 2)


def read_run(path: str, frame: int) -> tuple[dict[str, np.ndarray], np.ndarray | None]:
    """Return the density, pressure and velocity of one frame and the solid mask, if stored.

    A rollout is addressed by solver step (its ``time/time``), a flat file by frame index.
    """
    with h5py.File(path, "r") as f:
        if "observables" in f:
            steps = f["time/time"][:]
            slot = int(np.flatnonzero(steps == frame)[0])
            out = {k: f[f"observables/{k}"][0, :, slot] for k in ("density", "pressure", "velocity")}
            solid = (np.asarray(f["geometry/masks/solid"]).astype(bool)
                     if "geometry/masks/solid" in f else None)
        else:
            out = {k: f[k][0, :, frame] for k in ("density", "pressure", "velocity")}
            solid = None
    return out, solid


def nonfinite_counts(path: str) -> dict[str, int]:
    """Count non-finite values of every stored field over every recorded frame."""
    counts = {}
    with h5py.File(path, "r") as f:
        group = f["observables"] if "observables" in f else f
        steps = f["time/time"][:] if "observables" in f else None
        for name in ("density", "pressure", "velocity"):
            ds = group[name]
            frames = (np.flatnonzero(np.isfinite(steps)) if steps is not None
                      else range(ds.shape[2]))
            counts[name] = int(sum(np.count_nonzero(~np.isfinite(ds[0, :, int(t)]))
                                   for t in frames))
    return counts


def front(rho: np.ndarray, nose: int, cy: int, scale: float) -> dict[str, float]:
    """Jump, widths, overshoot and ripple of the bow shock on and around the row ``cy``."""

    def n(cells: float) -> int:
        """A length given in cells of the 500 x 300 grid, in cells of this grid."""
        return max(1, int(round(cells * scale)))

    line = rho[:nose, cy]
    r1 = float(line[: n(50)].mean())
    d = np.diff(line)
    # The steepest rise ahead of the cold, dense layer on the isothermal wall (the last ~12
    # cells before the nose at 500 x 300), which is not the shock.
    i = int(np.argmax(d[: nose - n(15)]))
    # Sub-cell centre of the steepest rise: a parabola through the three slopes around it.
    a, b, c = d[i - 1], d[i], d[i + 1]
    xs = i + 0.5 + 0.5 * (a - c) / (a - 2 * b + c)
    width = 4.0 * scale
    for _ in range(2):  # the fit window depends on the width, which depends on the fit
        lo = int(np.ceil(xs + 3 * width))
        hi = min(lo + n(10), nose - n(12))
        x = np.arange(lo, hi)
        slope, icept = np.polyfit(x, line[lo:hi], 1)
        r2 = slope * xs + icept
        width = (r2 - r1) / b
    jump = r2 - r1
    xx = np.arange(nose)
    crossings = [float(np.interp(r1 + q * jump, line[: i + n(3)], xx[: i + n(3)]))
                 for q in (0.1, 0.9)]
    behind = slice(int(np.ceil(xs + width)), hi)
    over = float(np.max(line[behind] - (slope * xx[behind] + icept)) / jump)
    ahead = float(np.max(np.abs(line[: int(xs - 3 * width)] - r1)) / jump)
    rows = slice(cy - n(15), cy + n(16))
    layer = rho[lo - n(3): nose - n(12), rows]
    up = rho[n(5): int(xs - 4 * width), n(6): -n(6)]

    def ripple(block: np.ndarray, axis: int) -> float:
        return float(np.sqrt(np.mean((np.diff(block, 2, axis=axis) / 4) ** 2)) / jump)

    return {"x_shock": float(xs), "rho1": r1, "rho2": float(r2),
            "rho2_over_rho1": float(r2 / r1), "rh_ratio": RH_DENSITY,
            "jump_error": float(r2 / r1 / RH_DENSITY - 1),
            "max_slope_width": float(width), "width_10_90": crossings[1] - crossings[0],
            "post_shock_slope": float(slope), "overshoot": over, "ahead_departure": ahead,
            "ripple_layer_x": ripple(layer, 0), "ripple_layer_y": ripple(layer, 1),
            "ripple_upstream_x": ripple(up, 0), "ripple_upstream_y": ripple(up, 1)}


def runs(specs: list[str], frames: list[int]) -> dict:
    """Measure every run at every frame. The body's nose and centre row come from the solid
    mask when the file stores one, else from the 500 x 300 run's (x 146, row 150) times SCALE."""
    out = {}
    for spec in specs:
        name, rest = spec.split("=", 1)
        path, scale = (rest.rsplit(":", 1) + ["1"])[:2] if rest.count(":") else (rest, "1")
        scale = float(scale)
        res = {"path": path, "scale": scale, "nonfinite": nonfinite_counts(path), "frames": {}}
        for t in frames:
            fields, solid = read_run(path, t)
            if solid is not None:
                cy = int(round(np.argwhere(solid).mean(axis=0)[1] - 0.5 * (scale - 1)))
                nose = int(np.flatnonzero(solid[:, cy])[0])
            else:
                cy, nose = int(150 * scale), int(146 * scale)
            res["frames"][t] = {"centre_row": cy, "nose": nose,
                                **front(fields["density"][0], nose, cy, scale)}
        out[name] = res
        print(json.dumps({name: res}, indent=1))
    return out


def diff(reference: str, candidate: str, frames: list[int]) -> dict:
    """Relative L2 differences of two converted runs inside the dataset's window."""
    opts = {"include_redundant": True, "window": WINDOW, "boundary": ("neumann", "neumann")}
    out = {}
    with KinetRawTrajectory(reference, **opts) as ref, KinetRawTrajectory(candidate, **opts) as can:
        if ref.grid != can.grid or not np.allclose(ref.times, can.times, rtol=1e-12, atol=0):
            raise ValueError("the two runs differ in grid or clock")
        names = ("density", "velocity", "pressure")
        inflow = {k: v[..., :10, :].mean(axis=(-2, -1), keepdims=True)
                  for k, v in ref.read_frame(frames[0], names).items()}
        for t in frames:
            a, b = can.read_frame(t, names), ref.read_frame(t, names)
            band = np.zeros(b["density"].shape[-2:], bool)
            for rho in (a["density"][0], b["density"][0]):
                gx, gy = np.gradient(rho)
                band |= np.hypot(gx, gy) > 0.05
            row = {"time": float(ref.times[t]), "shock_band_cells": int(band.sum())}
            for k in names:
                e2 = (a[k] - b[k]) ** 2
                row[k] = {"rel_l2": float(np.sqrt(e2.sum() / (b[k] ** 2).sum())),
                          "rel_l2_departure": float(np.sqrt(e2.sum()
                                                            / ((b[k] - inflow[k]) ** 2).sum())),
                          "share_in_shock_band": float(e2[..., band].sum() / e2.sum())}
            out[t] = row
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    p_runs = sub.add_parser("runs")
    p_runs.add_argument("specs", nargs="+")
    p_diff = sub.add_parser("diff")
    p_diff.add_argument("reference")
    p_diff.add_argument("candidate")
    for p in (p_runs, p_diff):
        p.add_argument("--frames", type=int, nargs="+", required=True)
        p.add_argument("--out", help="JSON file to write")
    args = parser.parse_args()
    result = (runs(args.specs, args.frames) if args.mode == "runs"
              else diff(args.reference, args.candidate, args.frames))
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(result, fh, indent=1)
