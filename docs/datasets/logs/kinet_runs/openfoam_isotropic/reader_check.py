"""Open staged OpenFOAM candidates the way kinet_hit_re25k_candidates reads a candidate.

Research-grade (kept for the OpenFOAM candidate of dataset_specs/BUILD_ORDER.md step 25). For each key
it opens FOLDER/KEY/reference.h5 with the `kinet_raw` reader's options of the candidates configs
(`cell: 1`, `candidate: openfoam.h5`) and checks what fmeval.pipeline.run requires of a prediction
and what the kinet candidates were checked for: the candidate's clock equals the reference's exactly,
both have 21 frames on 256^2 with density, velocity and vorticity, every value of every frame is
finite, and the candidate's density is the constant 1 of an incompressible run.

Usage (the metrics repository's .venv): python reader_check.py FOLDER KEY [KEY ...]
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from fmeval.data.kinet_raw import KinetRawTrajectory

FIELDS = ["density", "velocity", "vorticity"]


def main() -> None:
    folder, keys = Path(sys.argv[1]), sys.argv[2:]
    ok = True
    for key in keys:
        with KinetRawTrajectory(folder / key / "reference.h5", cell=1.0, candidate="openfoam.h5") as ref, \
                ref.predictions() as cand:
            same_clock = np.array_equal(cand.times, ref.times)
            finite = all(np.all(np.isfinite(run.read_frame(t, FIELDS)[name]))
                         for run in (ref, cand) for t in range(len(run.times)) for name in FIELDS)
            density = max(float(np.abs(cand.read_frame(t, ["density"])["density"] - 1.0).max())
                          for t in range(len(cand.times)))
            shape = (len(cand.times), cand.grid.shape, tuple(cand.fields))
            good = (same_clock and finite and density == 0.0 and shape == (21, (256, 256), tuple(FIELDS)))
            ok &= good
            print(f"{key}: frames {shape[0]}, grid {shape[1]}, fields {shape[2]}, clock equal to the "
                  f"reference's {same_clock} (steps {cand.times[0]:g} to {cand.times[-1]:g}), all finite "
                  f"{finite}, max |density - 1| {density:g}, ok {good}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
