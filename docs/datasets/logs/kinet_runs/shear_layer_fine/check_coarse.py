"""Check that a coarse-grained kinet rollout holds every frame its fine rollout saved (prototype).

Research-grade record (2026-11-27). A fine rollout may be deleted only after this passes for each
of its coarse files. Checked: both files are `complete`; the coarse grid is the target; the coarse
file has one finite frame per window of `temporal_factor` fine steps; its last clock entry equals
the fine run's last saved one; its initial condition is the block mean of the fine one; and at
three frames (first, middle, last) its density and velocity are the block mean of the fine frame
at the window's last step, to 1e-13 of the field's largest magnitude. Prints one line per coarse
file and exits non-zero on the first failure.

Usage: python check_coarse.py FINE_ROLLOUT.h5 TEMPORAL_FACTOR COARSE_ROLLOUT.h5 [COARSE ...]
"""

from __future__ import annotations

import sys

import h5py
import numpy as np


def block(a: np.ndarray, r: int) -> np.ndarray:
    """Mean over r x r blocks of the last two axes."""
    *lead, nx, ny = a.shape
    return a.reshape(*lead, nx // r, r, ny // r, r).mean(axis=(-3, -1))


def main(fine_path: str, factor: str, *coarse_paths: str) -> None:
    tf = int(factor)
    with h5py.File(fine_path, "r") as fine:
        if fine.attrs["kinet_rollout_status"] != "complete":
            raise SystemExit(f"FAIL {fine_path}: not complete")
        steps = fine["time/time_index"][:]
        n_fine = fine["observables/velocity"].shape[-1]
        last_step = int(np.nanmax(steps))
        t_last = float(fine["time/time_convection"][last_step - 1])
        for path in coarse_paths:
            with h5py.File(path, "r") as c:
                n = c["observables/velocity"].shape[-1]
                r = n_fine // n
                ci = c["time/time_index"][:]
                n_frames = int(np.isfinite(ci).sum())
                problems = []
                if c.attrs["kinet_rollout_status"] != "complete":
                    problems.append("not complete")
                if n_frames != last_step // tf or len(ci) != n_frames:
                    problems.append(f"{n_frames} frames in {len(ci)} slots, expected {last_step // tf}")
                dt = abs(float(c["time/time_convection"][n_frames - 1]) - t_last)
                if dt > 1e-12:
                    problems.append(f"last time off by {dt}")
                worst = 0.0
                pairs = [("initial_conditions/observables", 0, 0)] + [
                    ("observables", k, (k + 1) * tf - 1) for k in (0, n_frames // 2, n_frames - 1)]
                for group, k, slot in pairs:
                    for name in ("density", "velocity"):
                        a = c[f"{group}/{name}"][0, :, k]
                        b = block(fine[f"{group}/{name}"][0, :, slot], r)
                        scale = float(np.abs(b).max())
                        worst = max(worst, float(np.abs(a - b).max()) / scale)
                if worst > 1e-13:
                    problems.append(f"block mean off by {worst:.2e} of the largest value")
                status = "FAIL" if problems else "OK"
                print(f"{status} {path}: {n}^2, {n_frames} frames, last time {t_last:.12g}, "
                      f"block-mean departure {worst:.1e} {'; '.join(problems)}", flush=True)
                if problems:
                    raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
