"""Check a converted OpenFOAM candidate against what OpenFOAM wrote, frame by frame.

Research-grade (kept for the OpenFOAM candidate of dataset_specs/BUILD_ORDER.md step 25). The file
went OpenFOAM case -> foam_case.py rollout -> kinet.apps.coarse_grain (block mean to 256^2,
temporal_factor 1) -> fmeval.data.convert_kinet. For every frame of the converted file this compares:

* velocity with the 256^2 block mean of the case's U at the same time, which should agree to
  round-off (the block mean is a sum of four, so a few ulp), and, as the tell of an x-y swap, with
  the same field transposed (components exchanged and axes transposed), which should not;
* density with the constant 1, and vorticity with the spectral curl of the converted velocity
  (candidates_checks.curl, per 256^2 cell), which kinet's coarse graining recomputes;
* the clock: time_index the step of the 256^2 grid, time the case's time in domain crossings.

Prints one line per frame and a summary line; exits 1 if a tolerance is exceeded.
Usage (kinet's environment): python roundtrip_check.py CASE CONVERTED
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "isotropic_candidates"))
from candidates_checks import curl  # noqa: E402
from candidates_driver import block_average  # noqa: E402
from foam_case import BOX, cell_index, velocity_at  # noqa: E402

TOLERANCE = 1e-13  # largest velocity or vorticity difference relative to the field's largest value


def main() -> None:
    case, converted = Path(sys.argv[1]), Path(sys.argv[2])
    params = json.loads((case / "case_parameters.json").read_text())
    cells = params["cells"]
    ij = cell_index(case, cells)
    worst = {"u": 0.0, "w": 0.0, "rho": 0.0, "clock": 0.0}
    swapped = []
    with h5py.File(converted, "r") as f:
        steps, clock = f["time_index"][:], f["time"][:]
        for frame, step in enumerate(steps):
            name = "0" if step == 0 else f"{step:g}"
            want = block_average(velocity_at(case, name, ij, cells), cells // BOX)
            u = f["velocity"][0, :, frame]
            scale = np.abs(want).max()
            transposed = np.stack([want[1].T, want[0].T])
            d = {"u": np.abs(u - want).max() / scale,
                 "w": np.abs(f["vorticity"][0, 0, frame] - curl(u)).max() / np.abs(curl(u)).max(),
                 "rho": np.abs(f["density"][0, 0, frame] - 1.0).max(),
                 "clock": abs(clock[frame] - step * params["u_l"] / BOX)}
            swapped.append(np.linalg.norm(u - transposed) / np.linalg.norm(want))
            worst = {k: max(worst[k], float(v)) for k, v in d.items()}
            print(f"step {step:7g}: max|u - block mean| / max|u| {d['u']:.2e}; vorticity vs curl "
                  f"{d['w']:.2e}; density - 1 {d['rho']:.1e}; clock {d['clock']:.1e}; "
                  f"x-y swapped distance {swapped[-1]:.3f}")
    ok = (worst["u"] <= TOLERANCE and worst["w"] <= TOLERANCE and worst["rho"] == 0.0
          and worst["clock"] <= 1e-15 and min(swapped[1:] or swapped) > 0.1)
    print(f"{converted}: {len(steps)} frames, worst {json.dumps(worst)}, smallest swapped distance "
          f"{min(swapped):.3f}, ok {ok}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
