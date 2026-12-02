"""What the repository's shock detector sees of the Mach 1.8 cylinder's bow shock (prototype).

For one stored frame of a NeurDE (kinet) run of `flow_around_objects/cylinder`, brought to the
dataset's 500 x 300 grid by a block mean when the run is finer, this measures:

* per row y: the front's position x_s (the steepest rise of the first compression met from the
  inlet, sub-cell by a parabola through three centred slopes), the largest two-neighbour pressure
  ratio the detector reads within 4 cells of it (both grid axes, as ``shock_mask`` does), and
  whether ``shock_mask`` flags any cell there;
* the front's local angle from a quadratic fit of x_s(y) over +-4 rows, and from it the normal
  Mach number M_n = M_1 sin(beta), sin(beta) = 1/sqrt(1 + (dx_s/dy)^2), beta the angle between the
  front and the stream (NACA Report 1135, oblique-shock section: the normal component of the
  upstream Mach number, M_1 sin(theta), carries the normal-shock relations);
* M_n also from the pressure behind the front (largest p within 8 cells behind x_s, over p_1),
  inverted through the normal-shock pressure ratio, a rough check only (the flow behind an
  oblique front keeps changing);
* on the centre row (150): the stand-off, 146 minus the x where p crosses the half of the
  normal-shock jump, p_1 (1 + 3.613)/2; the pressure at the last fluid node (145, 150) against the
  Rayleigh pitot value 0.934; the max-slope thickness (p_2 - p_1)/max dp/dx with p_2 the
  normal-shock value.

The detector is imported from the repository (``metrics/shock_set_distance/metric.py``), so the
threshold is the one the metrics use (1.805), never restated.

Usage (repository .venv, from the repository root):
  python bow_shock_check.py PATH --frames 120 200 [--factor K] [--json OUT]
PATH is a converted flat file (frames are indices) or a kinet rollout (frames are solver steps of
the 500 x 300 clock, i.e. fine step / K). K is the run's cells per stored cell.
"""

from __future__ import annotations

import argparse
import json

import h5py
import numpy as np

from metrics.shock_set_distance.metric import shock_mask

GAMMA, M1, P1 = 1.4, 1.8, 0.2
CX, CY, RADIUS = 166, 150, 20         # the body's centre cell and radius on the stored grid
WINDOW = ((0, 144), (6, 294))         # configs/dataset/kinet_supersonic_cylinder.yaml
P2_RATIO = (2 * GAMMA * M1**2 - (GAMMA - 1)) / (GAMMA + 1)       # NACA 1135 Eq. 93: 3.613
PITOT = P1 * ((GAMMA + 1) * M1**2 / 2) ** (GAMMA / (GAMMA - 1)) * (
    (GAMMA + 1) / (2 * GAMMA * M1**2 - (GAMMA - 1))) ** (1 / (GAMMA - 1))  # Eq. 100: 0.934


def mach_from_ratio(r: float) -> float:
    """Invert the normal-shock pressure ratio (NACA 1135 Eq. 93) for the upstream Mach number."""
    return float(np.sqrt(((GAMMA + 1) * r + (GAMMA - 1)) / (2 * GAMMA))) if r > 1 else 1.0


def read_pressure(path: str, frame: int, factor: int) -> np.ndarray:
    """One frame's pressure on the stored grid: the block mean over factor x factor cells."""
    with h5py.File(path, "r") as f:
        if "observables" in f:
            steps = f["time/time"][:]
            hit = np.flatnonzero(steps == frame * factor)
            if hit.size == 0:
                raise KeyError(f"step {frame * factor} not saved; saved {steps[np.isfinite(steps)][-5:]}")
            p = f["observables/pressure"][0, 0, int(hit[0])]
        else:
            p = f["pressure"][0, 0, frame]
    nx, ny = p.shape
    if factor > 1:
        p = p.reshape(nx // factor, factor, ny // factor, factor).mean(axis=(1, 3))
    return np.asarray(p, dtype=np.float64)


def two_neighbour_ratio(p: np.ndarray) -> np.ndarray:
    """The detector's ratio max(p-, p+)/min(p-, p+) per cell, the larger of the two axes."""
    q = np.pad(p, 1, mode="edge")
    rx = np.maximum(q[2:, 1:-1], q[:-2, 1:-1]) / np.minimum(q[2:, 1:-1], q[:-2, 1:-1])
    ry = np.maximum(q[1:-1, 2:], q[1:-1, :-2]) / np.minimum(q[1:-1, 2:], q[1:-1, :-2])
    return np.maximum(rx, ry)


def measure(p: np.ndarray) -> dict:
    nx, ny = p.shape
    ii, jj = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    solid = (ii - CX) ** 2 + (jj - CY) ** 2 <= RADIUS**2
    near_body = np.zeros_like(solid)
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            near_body |= np.roll(np.roll(solid, dx, 0), dy, 1)
    mask = shock_mask(p) & ~near_body
    ratio = two_neighbour_ratio(p)
    xs = np.full(ny, np.nan)
    rmax = np.full(ny, np.nan)
    flagged = np.zeros(ny, bool)
    pbehind = np.full(ny, np.nan)
    for y in range(ny):
        row = p[:, y]
        stop = (CX - int(np.sqrt(max(RADIUS**2 - (y - CY) ** 2, 0))) - 3
                if abs(y - CY) <= RADIUS else nx - 2)
        above = np.flatnonzero(row[3:stop] > 1.15 * P1)
        if above.size == 0:
            continue
        x0 = int(above[0]) + 3
        lo, hi = max(x0 - 4, 1), min(x0 + 6, stop)
        d = row[lo + 1:hi + 1] - row[lo - 1:hi - 1]
        k = int(np.argmax(d))
        i = lo + k
        if 0 < k < d.size - 1:
            a, b, c = d[k - 1], d[k], d[k + 1]
            xs[y] = i + 0.5 * (a - c) / (a - 2 * b + c)
        else:
            xs[y] = i
        band = slice(max(i - 4, 0), min(i + 5, nx))
        rmax[y] = ratio[band, y].max()
        flagged[y] = mask[band, y].any()
        pbehind[y] = row[i:min(i + 9, stop + 3)].max() / P1
    # Local slope dx_s/dy from a quadratic over +-4 rows.
    slope = np.full(ny, np.nan)
    for y in range(4, ny - 4):
        yy = np.arange(y - 4, y + 5)
        ok = np.isfinite(xs[yy])
        if ok.sum() >= 7:
            c = np.polyfit(yy[ok] - y, xs[yy][ok], 2)
            slope[y] = c[1]
    mn_geom = M1 / np.sqrt(1 + slope**2)
    mn_p = np.array([mach_from_ratio(r) if np.isfinite(r) else np.nan for r in pbehind])
    # Centre row: stand-off, nose pressure, max-slope thickness.
    row = p[:, CY]
    half = P1 * (1 + P2_RATIO) / 2
    k = int(np.flatnonzero(row[:CX - RADIUS] > half)[0])
    x_half = (k - 1) + (half - row[k - 1]) / (row[k] - row[k - 1])
    width = (P1 * (P2_RATIO - 1)) / np.max(np.diff(row[:CX - RADIUS - 8]))
    # Flagged set: extent off the axis, inside the dataset's window and on the upstream domain.
    (wx0, wx1), (wy0, wy1) = WINDOW
    in_window = mask[wx0:wx1, wy0:wy1]
    fy = np.flatnonzero(mask.any(axis=0))
    out = {
        "standoff_cells": float(CX - RADIUS - x_half), "x_half": float(x_half),
        "nose_pressure": float(p[CX - RADIUS - 1, CY]), "pitot": float(PITOT),
        "max_slope_width_p": float(width),
        "flagged_cells_window": int(in_window.sum()),
        "flagged_cells_upstream": int(mask.sum()),
        "flagged_rows": [int(fy.min()), int(fy.max())] if fy.size else None,
    }
    # The flagged set's ends, as the contiguous run of flagged rows through the axis.
    if flagged[CY]:
        top = CY
        while top + 1 < ny and flagged[top + 1]:
            top += 1
        bot = CY
        while bot - 1 >= 0 and flagged[bot - 1]:
            bot -= 1
        out["contiguous_flagged_rows"] = [bot, top]
        out["reach_off_axis"] = [CY - bot, top - CY]
        out["mn_geom_at_ends"] = [float(mn_geom[bot]), float(mn_geom[top])]
        out["mn_p_at_ends"] = [float(mn_p[bot]), float(mn_p[top])]
        out["x_s_at_ends"] = [float(xs[bot]), float(xs[top])]
    else:
        out["contiguous_flagged_rows"] = None
    # Where M_n (geometry) first falls to 1.3 on each side.
    for side, rng in (("below", range(CY, -1, -1)), ("above", range(CY, ny))):
        hit = [y for y in rng if np.isfinite(mn_geom[y]) and mn_geom[y] <= 1.3]
        out[f"row_mn_1p3_{side}"] = (int(hit[0]) if hit else None)
    # Artifacts. Overshoot: on rows 0, 40 and 80 off the axis, the largest fall of p within 12
    # cells behind the front, over that row's jump (the pressure behind a bow shock keeps rising
    # toward the body on the axis, and changes slowly off it, so a fall is an oscillation).
    # Ripple: the rms of the second difference over 4 (the amplitude of a two-cell oscillation)
    # along y in the shock layer (rows 135 to 165, from 4 cells behind the front to 6 cells ahead
    # of the body) and in the stream ahead of the front (x 5 to x_s - 8, rows 20 to 280), over
    # the normal-shock jump.
    falls = []
    for off in (0, 40, 80):
        y = CY + off
        if not np.isfinite(xs[y]):
            continue
        i = int(round(xs[y]))
        seg = p[i + 1:i + 13, y]
        drop = float(np.max(np.maximum.accumulate(seg) - seg))
        falls.append(drop / (pbehind[y] * P1 - P1))
    out["overshoot_fall_rows_0_40_80"] = [round(v, 5) for v in falls]
    jump = P1 * (P2_RATIO - 1)
    lo = int(np.ceil(xs[CY])) + 4
    layer = p[lo:CX - RADIUS - 6, 135:166]
    up = p[5:int(np.nanmin(xs[20:281])) - 8, 20:281]
    out["ripple_layer_y"] = float(np.sqrt(np.mean((np.diff(layer, 2, axis=1) / 4) ** 2)) / jump)
    out["ripple_upstream_y"] = float(np.sqrt(np.mean((np.diff(up, 2, axis=1) / 4) ** 2)) / jump)
    out["ripple_upstream_x"] = float(np.sqrt(np.mean((np.diff(up, 2, axis=0) / 4) ** 2)) / jump)
    out["rows"] = {int(y): {"x_s": round(float(xs[y]), 2), "rmax": round(float(rmax[y]), 4),
                            "flag": bool(flagged[y]), "mn_geom": round(float(mn_geom[y]), 3),
                            "mn_p": round(float(mn_p[y]), 3), "p_behind": round(float(pbehind[y]), 3)}
                   for y in range(ny) if np.isfinite(xs[y])}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--frames", type=int, nargs="+", required=True)
    ap.add_argument("--factor", type=int, default=1)
    ap.add_argument("--json")
    ap.add_argument("--offsets", type=int, nargs="*", default=[0, 20, 30, 40, 50, 60, 80, 100])
    a = ap.parse_args()
    res = {}
    for fr in a.frames:
        r = measure(read_pressure(a.path, fr, a.factor))
        res[fr] = r
        print(f"--- frame {fr}: standoff {r['standoff_cells']:.2f}  nose p {r['nose_pressure']:.4f} "
              f"(pitot {r['pitot']:.4f})  width(p, max slope) {r['max_slope_width_p']:.2f}  "
              f"flagged window {r['flagged_cells_window']} upstream {r['flagged_cells_upstream']}")
        print(f"    contiguous flagged rows {r['contiguous_flagged_rows']}  reach {r.get('reach_off_axis')}  "
              f"Mn(geom) at ends {np.round(r.get('mn_geom_at_ends', []), 3)}  Mn(p) at ends "
              f"{np.round(r.get('mn_p_at_ends', []), 3)}  x_s at ends {np.round(r.get('x_s_at_ends', []), 1)}")
        print(f"    rows where Mn(geom) first <= 1.3: below {r['row_mn_1p3_below']} above {r['row_mn_1p3_above']}")
        print(f"    overshoot fall (rows 0, 40, 80) {r['overshoot_fall_rows_0_40_80']}  ripple: layer y "
              f"{r['ripple_layer_y']:.2e}, upstream y {r['ripple_upstream_y']:.2e}, upstream x {r['ripple_upstream_x']:.2e}")
        for off in a.offsets:
            for y in sorted({CY - off, CY + off}):
                if y in r["rows"]:
                    q = r["rows"][y]
                    print(f"    y {y:3d} (off {off:3d}): x_s {q['x_s']:6.1f} rmax {q['rmax']:.3f} "
                          f"flag {int(q['flag'])} Mn_geom {q['mn_geom']:.3f} Mn_p {q['mn_p']:.3f} p_behind/p1 {q['p_behind']:.3f}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
