"""Write the PolymathicAI Well-format copy of a flat kinet shear-layer file that `well_re5e4` reads.

Research-grade record (2026-11-27). The Well copy of the old `kinet_re5e4` file was made by a
tool that is no longer in kinet, so this script writes a new one in the layout of the old copy,
`D2Q9_shape-256-256_T-10000_H-dc804f_well-format.h5`, as read by `fmeval/data/well.py`:
float32; `dimensions/{time,x,y}` with x and y the cell indices; periodic boundary groups for x
and y; `t0_fields/{density,vorticity}` as (1, T, X, Y); `t1_fields/velocity` as (1, T, X, Y, 2),
channel last. The old copy also held `pressure` and `temperature`. They are left out here: the
weakly compressible physics stores a gauge pressure, which no reader may turn into a pressure,
and the temperature is a constant. Every frame of the source is copied, in source order.

Usage: python write_well_copy.py FLAT.h5 WELL.h5   (WELL.h5 must not exist)
"""

from __future__ import annotations

import sys
from pathlib import Path

import h5py
import numpy as np


def main(source: str, destination: str) -> None:
    dst_path = Path(destination)
    if dst_path.exists():
        raise FileExistsError(f"{dst_path} exists; this script never overwrites a file.")
    partial = dst_path.with_name(dst_path.name + ".partial")
    with h5py.File(source, "r") as src, h5py.File(partial, "w-") as dst:
        _, _, n_t, nx, ny = src["velocity"].shape
        dst.attrs.update(dataset_name="sys_Re-5e4_Ma-1en1", grid_type="cartesian",
                         n_spatial_dims=np.int64(2), n_trajectories=np.int64(1),
                         simulation_parameters=np.array([], dtype=float))
        dims = dst.create_group("dimensions")
        dims.attrs["spatial_dims"] = np.array(["x", "y"], dtype=object)
        for name, data, varying in (("time", src["time"][:], True),
                                    ("x", np.arange(nx, dtype=float), False),
                                    ("y", np.arange(ny, dtype=float), False)):
            dims.create_dataset(name, data=data).attrs.update(sample_varying=False,
                                                              time_varying=varying)
        for axis, n in (("x", nx), ("y", ny)):
            g = dst.create_group(f"boundary_conditions/{axis}_periodic")
            g.attrs.update(associated_dims=np.array([axis], dtype=object),
                           associated_fields=np.array([], dtype=float), bc_type="PERIODIC",
                           sample_varying=False, time_varying=False)
            g.create_dataset("mask", data=np.zeros(n, dtype=np.int8))
        dst.create_group("scalars").attrs["field_names"] = np.array([], dtype=float)
        dst.create_group("t2_fields").attrs["field_names"] = np.array([], dtype=float)
        layout = {"t0_fields": ["density", "vorticity"], "t1_fields": ["velocity"]}
        out = {}
        for group, names in layout.items():
            g = dst.create_group(group)
            g.attrs["field_names"] = np.array(names, dtype=object)
            for name in names:
                shape = (1, n_t, nx, ny) + ((2,) if group == "t1_fields" else ())
                out[name] = g.create_dataset(name, shape=shape, dtype=np.float32)
                out[name].attrs.update(dim_varying=np.array([True, True]),
                                       sample_varying=True, time_varying=True)
        for t in range(n_t):
            out["density"][0, t] = src["density"][0, 0, t]
            out["vorticity"][0, t] = src["vorticity"][0, 0, t]
            out["velocity"][0, t] = np.moveaxis(src["velocity"][0, :, t], 0, -1)
    partial.rename(dst_path)
    print(dst_path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
