"""Independent checks of each converted 1024^2 realisation before its 512^2 file is deleted.

For key K at Re R: (a) the stored step-0 field equals the archived 256^2 step 0 Fourier-interpolated
to 1024^2 (the driver's own function); (b) frame 0 of the converted file equals the 4x4 block mean
of the stored step-0 field; (c) the converted file is close to the superseded 512^2 file at frame
150 (relative L2 of velocity), which bounds a gross pipeline error. Prints one line per key.
"""
import sys
import h5py
import numpy as np

sys.path.insert(0, "/pscratch/sd/k/khegazy/kinet_datasets/_provenance/isotropic_1024")
from candidates_driver import fourier_interpolate, block_average  # noqa: E402

D = "/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids"
for arg in sys.argv[1:]:
    re_, key = arg.split(":")
    with h5py.File(f"{D}/sys_Re-{re_}_Ma-1en1/{key}.h5", "r") as f:
        rho0, u0 = f["density"][0, 0, 0], f["velocity"][0, :, 0]
    with h5py.File(f"{D}/sys_Re-{re_}_Ma-1en1_sim1024_step0/{key}.h5", "r") as f:
        rs, us = f["initial_conditions/observables/density"][0, 0, 0], f["initial_conditions/observables/velocity"][0, :, 0]
    with h5py.File(f"{D}/sys_Re-{re_}_Ma-1en1_sim1024/{key}.h5", "r") as f:
        r0, v0 = f["density"][0, 0, 0], f["velocity"][0, :, 0]
        v150 = f["velocity"][0, :, 150]
        last_ok = bool(np.isfinite(f["velocity"][0, :, 1000]).all())
    a = max(np.abs(fourier_interpolate(rho0, 4) - rs).max(), np.abs(fourier_interpolate(u0, 4) - us).max())
    b = max(np.abs(block_average(rs, 4) - r0).max(), np.abs(block_average(us, 4) - v0).max())
    with h5py.File(f"{D}/sys_Re-{re_}_Ma-1en1_sim512/{key}.h5", "r") as f:
        w150 = f["velocity"][0, :, 150]
    c = np.linalg.norm(v150 - w150) / np.linalg.norm(w150)
    ok = a < 1e-12 and b < 1e-12 and c < 0.01 and last_ok
    print(f"{re_} {key}: step0 vs interpolated archive {a:.1e}; frame 0 vs 4x4 mean of step0 {b:.1e}; "
          f"d_u(1024, 512) at frame 150 {c:.2e}; frame 1000 finite {last_ok}; ok {ok}")
