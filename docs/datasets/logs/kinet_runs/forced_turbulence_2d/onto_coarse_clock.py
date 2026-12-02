"""Prototype, run-specific: put a kinet coarse-grained rollout on the clock of the coarse grid.

kinet's coarse graining with ``task.temporal_factor`` equal to the save interval writes a dense
time axis, one slot per saved frame, whose ``time/time`` still counts the fine run's steps and
whose ``discretization.temporal`` claims one step per slot. ``fmeval.data.convert_kinet`` reads
the grouped layout a solver writes on its own grid: solver step ``s`` in slot ``s - 1``, unsaved
slots NaN. This rewrites the first into the second for a fine run refined by ``FACTOR`` under
acoustic scaling (the time step shrinks with the cell), so fine step ``n`` is coarse step
``n / FACTOR``:

* ``observables/`` (density, velocity, vorticity: the fields the converter carries for this run)
  and ``time/`` get ``n_last / FACTOR`` slots; coarse frame ``k`` goes to the slot of coarse step
  ``time/time[k] / FACTOR``, every other slot stays unallocated with a NaN fill, and
  ``time/time_index`` and ``time/time`` hold the coarse step. ``time/time_convection`` is copied
  unchanged: it is the physical clock, the same on both grids.
* ``initial_conditions/`` is copied unchanged; the stability fields, the pressure gauge (which the
  converter drops for this run's ``fluctuation_referenced`` convention), ``geometry/`` and
  ``VTKHDF/`` (virtual datasets pointing at the deleted fine data) are not.
* Every root attribute is copied; ``discretization.temporal`` and the three step counts are
  rewritten to the coarse clock, and ``onto_coarse_clock_from`` names the source.

The output is checked against the source (every kept frame bit-identical, the physical clock
equal, the unsaved slots NaN) before the script returns.

Usage: python onto_coarse_clock.py <coarse rollout.h5> <output.h5>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

FACTOR = 2
FIELDS = ("density", "velocity", "vorticity")


def relabel(source: Path, output: Path) -> None:
    """Write ``source`` onto the coarse clock at ``output`` (which must not exist), then check it."""
    with h5py.File(source, "r") as src, h5py.File(output, "w-") as dst:
        fine_step = src["time/time"][:]
        if np.any(fine_step % FACTOR) or np.any(np.diff(fine_step) <= 0):
            raise ValueError(f"{source}: fine steps {fine_step[:3]}... are not increasing "
                             f"multiples of {FACTOR}")
        step = (fine_step // FACTOR).astype(int)
        n_slots = int(step[-1])
        slot = step - 1
        attrs = dict(src.attrs)
        disc = json.loads(attrs["discretization"])
        disc["temporal"].update(grid=n_slots, resolution=1.0, length=float(n_slots))
        attrs.update(discretization=json.dumps(disc), kinet_last_completed_step=n_slots,
                     kinet_rollout_total_pred_length=n_slots, kinet_segment_pred_length=n_slots,
                     onto_coarse_clock_from=str(source.resolve()))
        dst.attrs.update(attrs)
        src.copy(src["initial_conditions"], dst, name="initial_conditions")
        for name, values in (("time_index", step), ("time", step),
                             ("time_convection", src["time/time_convection"][:])):
            out = dst.create_dataset(f"time/{name}", shape=(n_slots,), dtype=np.float64,
                                     fillvalue=np.nan)
            out[slot] = values
        for field in FIELDS:
            ds = src[f"observables/{field}"]
            out = dst.create_dataset(f"observables/{field}", shape=(*ds.shape[:2], n_slots, *ds.shape[3:]),
                                     dtype=np.float64, chunks=(1, ds.shape[1], 1, *ds.shape[3:]),
                                     fillvalue=np.nan)
            out.attrs.update(ds.attrs)
            for k, s in enumerate(slot):
                out[:, :, int(s)] = ds[:, :, k]
    with h5py.File(source, "r") as src, h5py.File(output, "r") as dst:
        if not np.array_equal(dst["time/time_convection"][slot], src["time/time_convection"][:]):
            raise ValueError("the physical clock differs")
        if not np.isnan(dst["time/time_index"][0]) or dst["time/time_index"][slot[0]] != step[0]:
            raise ValueError("time_index is not on the coarse clock")
        for field in FIELDS:
            for k, s in enumerate(slot):
                if not np.array_equal(dst[f"observables/{field}"][:, :, int(s)],
                                      src[f"observables/{field}"][:, :, k]):
                    raise ValueError(f"{field}: frame {k} differs")
            if dst[f"observables/{field}"].id.get_num_chunks() != len(slot):
                raise ValueError(f"{field}: an unsaved slot was allocated")


if __name__ == "__main__":
    relabel(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"wrote {sys.argv[2]}")
