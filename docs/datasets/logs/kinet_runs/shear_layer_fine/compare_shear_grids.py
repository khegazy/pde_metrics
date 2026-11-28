"""Compare runs of the kinet Re 5e4 shear layer on nested grids, reduced to a stored grid (prototype).

Research-grade record of the grid-convergence measurement of 2026-11-27 (the reference of
`kinet_re5e4` rebuilt on a finer grid). Solver output only; nothing here trains a model.

Every run is the shipped case `doubly_periodic/shear_layer` (Re 5e4, Ma 0.1, lambda 80,
epsilon 0.05, entropic BGK with the entropic stabiliser) on N^2 cells for 10000 * N / 256
steps, saved every 50 * N / 256 steps, so its saved frame k is step 50 k of the 256^2 clock
(acoustic scaling: the step shrinks with the cell). kinet paints cell i of N at (i + 1/2)/N,
so a cell of a grid G is exactly the union of (N/G)^2 cells of N, and each run is reduced to
G by the block mean, the conservative remap the pipeline uses.

Per frame and per stored grid G, with every run of N >= G block-averaged to G and the
vorticity recomputed spectrally from that velocity on G (as the pipeline recomputes it):

* relative L2 difference of each field between two runs, rms(a - b) / rms(b - <b>), the
  second run the finer, with the repository's fluctuation statistics (fmeval/context.py);
* the energy 0.5 <|u - <u>|^2>, the enstrophy 0.5 <omega^2>, and the velocity's energy in
  the octave shells the spectrum_l2 metric reads (OCTAVES, shells rint(|k|));
* the two vortex cores: the extremum of each sign of the vorticity after a periodic Gaussian
  smoothing of G/32 cells, refined by a parabola through its neighbours, and the circulation
  of the same-sign vorticity within G/8 cells of it. Positions are in cells of the 256 grid.

Optionally an old flat file that stores every step of its own grid (kinet_re5e4 `dc804f`, or
kinet_re1e6 `85db0e`, both with nodes at i/(N-1)) is reduced to 256 and compared at the same
frames with the 256 run, if any, and with the finest run reduced to 256.

Usage:
    python compare_shear_grids.py OUT_PREFIX --runs 256=R256 512=R512 1024=R1024 \
        [--grids 256 512] [--old FLAT.h5] [--every 1]
writes OUT_PREFIX.json (every number) and OUT_PREFIX.txt (the tables).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import h5py
import numpy as np
from scipy.ndimage import gaussian_filter

from fmeval.context import fluctuation, fluctuation_rms
from fmeval.data.base import GridSpec
from fmeval.derived import vorticity_from_velocity
from metrics.spectrum_l2.metric import OCTAVES, radial_shells

BASE = 256          # the stored clock and grid of kinet_re5e4
FRAME_STEPS = 50    # saved cadence on the 256 clock


def read_frame(f: h5py.File, n: int, step256: int) -> tuple[float, np.ndarray, np.ndarray]:
    """Convective time, density (N, N) and velocity (2, N, N) of a grouped rollout at step
    `step256` of the 256 clock (step 0 is the initial condition, solver step s is slot s - 1)."""
    if step256 == 0:
        g, slot = f["initial_conditions"], 0
    else:
        g, slot = f, step256 * n // BASE - 1
        if int(f["time/time_index"][slot]) != slot + 1:
            raise RuntimeError(f"{f.filename}: slot {slot} holds step {f['time/time_index'][slot]}")
    return (float(g["time/time_convection"][slot]), g["observables/density"][0, 0, slot],
            g["observables/velocity"][0, :, slot])


def block(a: np.ndarray, r: int) -> np.ndarray:
    """Mean over r x r blocks of the last two axes (the conservative remap for nested cells)."""
    *lead, nx, ny = a.shape
    return a.reshape(*lead, nx // r, r, ny // r, r).mean(axis=(-3, -1))


def rel(a: np.ndarray, b: np.ndarray) -> float:
    """rms(a - b) over rms of b's fluctuation, channels pooled as fmeval.context does."""
    return float(np.sqrt(np.mean((a - b) ** 2)) / fluctuation_rms(b))


def vortices(omega: np.ndarray) -> dict[str, list[float]]:
    """Position (in 256-grid cells) and circulation of the strongest core of each sign."""
    g = omega.shape[-1]
    smooth = gaussian_filter(omega, g / 32, mode="wrap")
    out = {}
    for sign, name in ((1, "positive"), (-1, "negative")):
        s = sign * smooth
        i, j = np.unravel_index(np.argmax(s), s.shape)
        pos = []
        for c, m, p in ((i, s[(i - 1) % g, j], s[(i + 1) % g, j]),
                        (j, s[i, (j - 1) % g], s[i, (j + 1) % g])):
            pos.append((c + 0.5 * (m - p) / (m - 2 * s[i, j] + p)) * BASE / g)
        x = np.arange(g)
        dx = (x[:, None] - i + g / 2) % g - g / 2
        dy = (x[None, :] - j + g / 2) % g - g / 2
        disk = (dx**2 + dy**2 <= (g / 8) ** 2) & (sign * omega > 0)
        out[name] = [pos[0], pos[1], float(omega[disk].sum() / g**2)]
    return out


def separation(a: list[float], b: list[float]) -> float:
    """Periodic distance between two positions, in 256-grid cells."""
    d = (np.asarray(a[:2]) - np.asarray(b[:2]) + BASE / 2) % BASE - BASE / 2
    return float(np.hypot(*d))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("out")
    p.add_argument("--runs", nargs="+", required=True, help="N=grouped rollout.h5")
    p.add_argument("--grids", nargs="+", type=int, default=[BASE])
    p.add_argument("--old", default=None, help="old flat file (every step of its own grid)")
    p.add_argument("--every", type=int, default=1, help="use every n-th saved frame")
    a = p.parse_args()
    runs = dict(sorted((int(k), v) for k, v in (r.split("=") for r in a.runs)))
    ns = list(runs)
    files = {n: h5py.File(path, "r") for n, path in runs.items()}
    for n, f in files.items():
        if f.attrs["kinet_rollout_status"] != "complete":
            raise RuntimeError(f"{runs[n]}: kinet_rollout_status={f.attrs['kinet_rollout_status']}")
    old = h5py.File(a.old, "r") if a.old else None
    # Steps of the 256 clock that every run recorded. A run resumed from a checkpoint restarts
    # its save cadence at the resume, so its later frames fall off the common clock; they are
    # left out rather than compared at a different time.
    recorded = [{int(s) * BASE // n for s in f["time/time_index"][:] if np.isfinite(s)
                 and int(s) * BASE % n == 0} for n, f in files.items()]
    last = min(int(np.nanmax(f["time/time_index"][:])) * BASE // n for n, f in files.items())
    steps = [s for s in range(0, last + 1, FRAME_STEPS * a.every)
             if s == 0 or all(s in r for r in recorded)]

    result = {"runs": {str(n): runs[n] for n in ns}, "steps_256": steps, "time": [],
              "grids": {}, "old": a.old}
    for g in a.grids:
        result["grids"][str(g)] = {"pairs": {}, "stats": {}, "old": {}}
    shells = {g: radial_shells((g, g)) for g in a.grids}
    for step in steps:
        frames = {n: read_frame(f, n, step) for n, f in files.items()}
        times = [t for t, _, _ in frames.values()]
        if max(times) - min(times) > 1e-12 * max(1.0, max(times)):
            raise RuntimeError(f"step {step}: clocks disagree {times}")
        result["time"].append(times[0])
        for g in a.grids:
            grid = GridSpec((g, g), (1.0 / g, 1.0 / g), ("periodic", "periodic"))
            red = {}
            for n, (_, rho, vel) in frames.items():
                if n < g:
                    continue
                v = block(vel, n // g)
                red[n] = {"density": block(rho, n // g), "velocity": v,
                          "vorticity": vorticity_from_velocity(v, grid)[0]}
            res = result["grids"][str(g)]
            have = sorted(red)
            finest = have[-1]
            pairs = [(have[i], have[i + 1]) for i in range(len(have) - 1)]
            pairs += [(n, finest) for n in have[:-2]]
            for lo, hi in pairs:
                d = res["pairs"].setdefault(f"{lo}-{hi}", {k: [] for k in
                                                          ("density", "velocity", "vorticity")})
                for k in d:
                    d[k].append(rel(red[lo][k], red[hi][k]))
            for n in have:
                s = res["stats"].setdefault(str(n), {"energy": [], "enstrophy": [],
                                                     "octave_energy": [], "vortices": []})
                v, w = red[n]["velocity"], red[n]["vorticity"]
                s["energy"].append(float(0.5 * np.mean(np.sum(fluctuation(v) ** 2, axis=0))))
                s["enstrophy"].append(float(0.5 * np.mean(w**2)))
                power = sum(np.abs(np.fft.fft2(c)) ** 2 for c in fluctuation(v))
                spec = np.bincount(shells[g].ravel(), power.ravel())
                s["octave_energy"].append([float(spec[k]) for k in OCTAVES if k < len(spec)])
                s["vortices"].append(vortices(w))
            if old is not None and g == BASE:
                r = old["velocity"].shape[-1] // BASE   # old frames per 256 step = cells per 256 cell
                rho_o = block(old["density"][0, 0, step * r], r)
                vel_o = block(old["velocity"][0, :, step * r], r)
                o = {"density": rho_o, "velocity": vel_o,
                     "vorticity": vorticity_from_velocity(vel_o, grid)[0]}
                for n in sorted({n for n in (BASE, finest) if n in red}):
                    d = res["old"].setdefault(f"old-{n}", {k: [] for k in
                                                          ("density", "velocity", "vorticity")})
                    for k in d:
                        d[k].append(rel(o[k], red[n][k]))
                vo = vortices(o["vorticity"])
                res["old"].setdefault("old_vortices", []).append(vo)
        print(f"step {step} t={times[0]:.4f}", flush=True)

    Path(a.out + ".json").write_text(json.dumps(result, indent=1))
    lines = []
    t = np.asarray(result["time"])
    pick = [i for i, s in enumerate(steps) if s % 1000 == 0 or s in (50, 250, 500)]
    for g, res in result["grids"].items():
        lines.append(f"\n=== stored grid {g}^2: relative L2 difference, rms(a - b) / rms(b')")
        for name, d in res["pairs"].items():
            lines.append(f"\n-- pair {name} (step on 256 clock, t, density, velocity, vorticity)")
            for i in pick:
                lines.append(f"  {steps[i]:6d} {t[i]:7.4f}  {d['density'][i]:.3e}  "
                             f"{d['velocity'][i]:.3e}  {d['vorticity'][i]:.3e}")
        have = sorted(int(n) for n in res["stats"])
        fin = res["stats"][str(have[-1])]
        lines.append(f"\n-- statistics against the finest ({have[-1]}): relative difference of "
                     "energy, enstrophy, octave-shell energy k=" + ",".join(
                         str(k) for k in OCTAVES if k < int(g) // 2 + 1)
                     + "; vortex-core separation (256 cells) and relative circulation, + and -")
        for n in have[:-1]:
            s = res["stats"][str(n)]
            lines.append(f"  run {n}:")
            for i in pick:
                e = s["energy"][i] / fin["energy"][i] - 1
                z = s["enstrophy"][i] / fin["enstrophy"][i] - 1
                oc = " ".join(f"{x / y - 1:+.1e}" for x, y in
                              zip(s["octave_energy"][i], fin["octave_energy"][i]))
                vs = " ".join(
                    f"{separation(s['vortices'][i][c], fin['vortices'][i][c]):.2f}"
                    f"/{s['vortices'][i][c][2] / fin['vortices'][i][c][2] - 1:+.1e}"
                    for c in ("positive", "negative"))
                lines.append(f"  {steps[i]:6d}  E {e:+.2e}  Z {z:+.2e}  shells {oc}  vort {vs}")
        for name, d in res.get("old", {}).items():
            if name == "old_vortices":
                continue
            lines.append(f"\n-- old file against run {name} at 256 (density, velocity, vorticity)")
            for i in pick:
                lines.append(f"  {steps[i]:6d} {t[i]:7.4f}  {d['density'][i]:.3e}  "
                             f"{d['velocity'][i]:.3e}  {d['vorticity'][i]:.3e}")
    Path(a.out + ".txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
