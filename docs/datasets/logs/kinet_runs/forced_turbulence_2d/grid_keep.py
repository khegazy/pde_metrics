"""What the 512 and 256 analysis grids keep of the stored forced-turbulence files (frames 35-55)."""
import math
import sys

import h5py
import numpy as np


def stats(u):
    n = u.shape[-1]
    k1 = 2 * math.pi * np.fft.fftfreq(n, d=1024.0 / n)
    kx, ky = k1[:, None], k1[None, :]
    uc = u - u.mean(axis=(1, 2), keepdims=True)
    uh = np.fft.fft2(uc, axes=(-2, -1))
    wh = 1j * kx * uh[1] - 1j * ky * uh[0]
    w = np.fft.ifft2(wh).real
    gx, gy = np.fft.ifft2(1j * kx * wh).real, np.fft.ifft2(1j * ky * wh).real
    idx = np.fft.fftfreq(n, d=1.0 / n)
    r = np.rint(np.hypot(idx[:, None], idx[None, :])).astype(int)
    spec = np.bincount(r.ravel(), weights=0.5 * (np.abs(uh) ** 2).sum(0).ravel() / n**4, minlength=n)[: n // 2 + 1]
    return 0.5 * (uc**2).sum(0).mean(), 0.5 * (w**2).mean(), 0.5 * (gx**2 + gy**2).mean(), spec


def slope(s, lo, hi):
    n = np.arange(s.size)
    sel = (n >= lo) & (n <= hi)
    return np.polyfit(np.log(n[sel]), np.log(s[sel]), 1)[0]


for path in sys.argv[1:]:
    f = h5py.File(path, "r")
    acc = {N: [] for N in (1024, 512, 256)}
    for i in range(35, 56):
        u = f["velocity"][0, :, i]
        for N in acc:
            b = 1024 // N
            acc[N].append(stats(u.reshape(2, N, b, N, b).mean(axis=(2, 4))))
    ref = acc[1024]
    E0, Z0, P0 = (np.mean([x[j] for x in ref]) for j in range(3))
    S0 = np.mean([x[3] for x in ref], axis=0)
    print(path)
    for N, rows in acc.items():
        E, Z, P = (np.mean([x[j] for x in rows]) for j in range(3))
        S = np.mean([x[3] for x in rows], axis=0)
        keep = " ".join(f"{S[n] / S0[n]:.3f}" for n in (32, 40, 64, 96, 120, 128))
        print(f"  {N}: E {E / E0:.3f} Z {Z / Z0:.3f} P {P / P0:.3f} shells32,40,64,96,120,128 {keep} "
              f"slope6-28 {slope(S, 6, 28):.3f} slope40-120 {slope(S, 40, 120):.3f}")
