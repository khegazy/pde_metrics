"""Convert the degraded isotropic reruns, and their realisation at the same stride, to the flat layout.

Research-grade (kept for reproducing the files of kinet_hit_re*_candidates;
docs/datasets/logs/decaying_isotropic_2d.md, sections 7 and 8). Run from the metrics repository's
.venv. For one Reynolds number, every complete run of candidates_driver.py under OUT/Re-<re>/<kind>/
is converted by fmeval.data.convert_kinet.convert_kinet_grouped to DEST/<key>/<kind>.h5, keeping the
realisation's frames 0, 50, ..., 1000 (every reference frame is solver step 10 F on 256^2, so a run
saved every s steps on grid N keeps every 500 N / (256 s)-th saved frame). The realisation's own
grouped tier is converted the same way to DEST/<key>/reference.h5. Each converted frame is then
compared with the rollout slot it came from, and reference.h5 with the realisation's full flat file
at stride 50; any difference stops the script. A file that already exists was converted and checked by
an earlier call and is skipped, so the script can be rerun as more runs finish.

Usage: python convert_candidates.py RE OUT DEST TIERS REALISATIONS
  TIERS: a format string giving each key's grouped 256^2 tier, e.g. .../{key}/tier256/rollout_coarse-256-256.h5
  REALISATIONS: the folder of the realisations' full flat files <key>.h5
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

from fmeval.data.convert_kinet import convert_kinet_grouped

STRIDE = 50  # reference frames between kept frames
FIELDS = ("density", "velocity", "vorticity")


def check(rollout: Path, flat: Path) -> int:
    """Compare every frame of a converted file with its source slot; return the frames compared."""
    with h5py.File(rollout, "r") as src, h5py.File(flat, "r") as dst:
        steps = dst["time_index"][:].astype(int)
        index = {int(s): i for i, s in enumerate(src["time/time_index"][:]) if np.isfinite(s)}
        for t, step in enumerate(steps):
            for name in FIELDS:
                want = (src[f"initial_conditions/observables/{name}"][:, :, 0] if t == 0
                        else src[f"observables/{name}"][:, :, index[step]])
                if not np.array_equal(dst[name][:, :, t], want):
                    raise SystemExit(f"{flat}: {name} differs from {rollout} at step {step}")
    return len(steps)


def main() -> None:
    re_key, out, dest, tiers, realisations = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], Path(sys.argv[5])
    keys = set()
    for summary in sorted((out / f"Re-{re_key}").glob("*/summary.json")):
        s = json.loads(summary.read_text())
        every = 500 * s["grid"] // (256 * s["save_every_n"])
        for key, rec in s["runs"].items():
            if not rec["reached_last_step"]:
                raise SystemExit(f"{rec['path']} did not reach its last step")
            target = dest / key / f"{rec['kind']}.h5"
            keys.add(key)
            if target.exists():
                continue
            convert_kinet_grouped(rec["path"], target, every=every)
            print(f"{target} every={every} frames={check(Path(rec['path']), target)} {target.stat().st_size}")
    for key in sorted(keys):
        tier, target = Path(tiers.format(key=key)), dest / key / "reference.h5"
        if target.exists():
            continue
        convert_kinet_grouped(tier, target, every=STRIDE)
        n = check(tier, target)
        with h5py.File(target, "r") as ref, h5py.File(realisations / f"{key}.h5", "r") as full:
            for name in FIELDS:
                if not np.array_equal(ref[name][:], full[name][:, :, ::STRIDE]):
                    raise SystemExit(f"{target}: {name} differs from {realisations / key}.h5 at stride {STRIDE}")
        print(f"{target} every={STRIDE} frames={n} {target.stat().st_size} equal to the realisation at stride {STRIDE}")


if __name__ == "__main__":
    main()
