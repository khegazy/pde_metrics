"""Check the coarse-grained fine reference against the runs it must agree with (prototype).

Research-grade record (2026-11-28). The fine reference (2048^2, every 8th step saved) was
coarse-grained to 512^2 and that tier to 256^2. Checked here, each as the largest absolute
difference over the frames compared, relative to the largest magnitude of the field:

1. the 256^2 tier against the convergence run on 2048^2 (same configuration but its save
   cadence and recorded fields), block-averaged here, at every frame both hold (every 50 steps
   of the 256 clock): the two runs are the same simulation, so this is round-off or zero;
2. the 256^2 tier against the 512^2 tier block-averaged here, at every 500th frame;
3. the dev run (the first 100 steps of the 256 clock, its own 800-step run) against the first
   101 frames of the 256^2 tier, initial condition included.

Usage: python check_reference.py TIER256 TIER512 CONV2048_ROLLOUT DEV_TIER256 OUT.txt
"""

from __future__ import annotations

import sys

import h5py
import numpy as np


def block(a: np.ndarray, r: int) -> np.ndarray:
    """Mean over r x r blocks of the last two axes."""
    *lead, nx, ny = a.shape
    return a.reshape(*lead, nx // r, r, ny // r, r).mean(axis=(-3, -1))


def frame(f: h5py.File, name: str, k: int) -> np.ndarray:
    """Field `name` (C, X, Y) of a dense coarse tier at coarse frame k; 0 is the initial state."""
    if k == 0:
        return f[f"initial_conditions/observables/{name}"][0, :, 0]
    return f[f"observables/{name}"][0, :, k - 1]


def main(t256: str, t512: str, conv: str, dev: str, out: str) -> None:
    lines = []
    with h5py.File(t256, "r") as a, h5py.File(t512, "r") as b, h5py.File(conv, "r") as c, \
            h5py.File(dev, "r") as d:
        n_frames = a["observables/velocity"].shape[2]
        cs = c["time/time_index"][:]
        worst = {"density": 0.0, "velocity": 0.0}
        n = 0
        for k in range(0, n_frames + 1, 50):
            slot = 8 * k - 1
            if k and not (np.isfinite(cs[slot]) and int(cs[slot]) == 8 * k):
                continue
            for name in worst:
                ref = (c[f"initial_conditions/observables/{name}"][0, :, 0] if k == 0
                       else c[f"observables/{name}"][0, :, slot])
                ref = block(ref, 8)
                worst[name] = max(worst[name], float(np.abs(frame(a, name, k) - ref).max()
                                                     / np.abs(ref).max()))
            n += 1
        lines.append(f"1. 256 tier against the 2048 convergence run block-averaged, {n} frames: "
                     + ", ".join(f"{k} {v:.1e}" for k, v in worst.items()))
        worst = {"density": 0.0, "velocity": 0.0}
        for k in range(0, n_frames + 1, 500):
            for name in worst:
                ref = block(frame(b, name, k), 2)
                worst[name] = max(worst[name], float(np.abs(frame(a, name, k) - ref).max()
                                                     / np.abs(ref).max()))
        lines.append(f"2. 256 tier against the 512 tier block-averaged, every 500th frame: "
                     + ", ".join(f"{k} {v:.1e}" for k, v in worst.items()))
        worst = {"density": 0.0, "velocity": 0.0, "vorticity": 0.0}
        t_dev = np.concatenate([d["initial_conditions/time/time_convection"][:],
                                d["time/time_convection"][:]])
        t_ref = np.concatenate([a["initial_conditions/time/time_convection"][:],
                                a["time/time_convection"][:101 - 1]])
        for k in range(101):
            for name in worst:
                ref = frame(a, name, k)
                worst[name] = max(worst[name], float(np.abs(frame(d, name, k) - ref).max()
                                                     / np.abs(ref).max()))
        lines.append(f"3. dev run against the first 101 frames of the 256 tier: "
                     + ", ".join(f"{k} {v:.1e}" for k, v in worst.items())
                     + f"; clocks differ by at most {np.abs(t_dev - t_ref).max():.1e}")
    open(out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(*sys.argv[1:])
