"""Check converted flat files against the coarse tiers they came from (prototype).

Research-grade record (2026-11-28). For each pair: the flat file opens with `KinetRawTrajectory`;
its frame count is the tier's saved frames plus the initial condition; at frame 0, every
`--every`-th frame and the last, density, velocity and vorticity equal the tier's exactly; its
clock equals the tier's; and, with `--clock`, its clock is compared with another flat file's at
the same frame indices (the archived run's, to show the stored clock is unchanged).

Usage: python check_converted.py [--every N] [--clock OLD_FLAT.h5] TIER.h5 FLAT.h5 [TIER FLAT ...]
"""

from __future__ import annotations

import argparse

import h5py
import numpy as np

from fmeval.data.kinet_raw import KinetRawTrajectory


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("files", nargs="+")
    p.add_argument("--every", type=int, default=100)
    p.add_argument("--clock", default=None)
    a = p.parse_args()
    for tier_path, flat_path in zip(a.files[::2], a.files[1::2]):
        with h5py.File(tier_path, "r") as tier, KinetRawTrajectory(flat_path) as flat:
            n = tier["observables/velocity"].shape[2]
            clock = np.concatenate([tier["initial_conditions/time/time_convection"][:],
                                    tier["time/time_convection"][:]])
            problems = []
            if len(flat) != n + 1:
                problems.append(f"{len(flat)} frames, expected {n + 1}")
            if not np.array_equal(flat.times, clock):
                problems.append(f"clock differs by {np.abs(flat.times - clock).max():.1e}")
            frames = sorted({0, *range(0, n + 1, a.every), n})
            for k in frames:
                got = flat.frame(k, ["density", "velocity", "vorticity"])
                for name in ("density", "velocity", "vorticity"):
                    want = (tier[f"initial_conditions/observables/{name}"][0, :, 0] if k == 0
                            else tier[f"observables/{name}"][0, :, k - 1])
                    if not np.array_equal(got[name], want):
                        problems.append(f"{name} differs at frame {k}")
            line = (f"{'FAIL' if problems else 'OK'} {flat_path}: {len(flat)} frames, grid "
                    f"{flat.grid.shape}, spacing {flat.grid.spacing}, fields {flat.fields}, "
                    f"{len(frames)} frames compared with {tier_path}")
            if a.clock:
                with h5py.File(a.clock, "r") as old:
                    t_old = old["time"][:]
                m = min(len(t_old), len(flat.times))
                line += f"; clock against {a.clock}: largest difference {np.abs(t_old[:m] - flat.times[:m]).max():.1e} over {m} frames"
            print(line + ("; " + "; ".join(problems) if problems else ""), flush=True)


if __name__ == "__main__":
    main()
