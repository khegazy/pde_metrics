"""Compare kinet rollouts of the forced 2D case frame by frame against a reference rollout.

Prototype (analysis for one decision: BGK against entropic BGK on kinet_forced_re40k).
Solver output only; nothing here trains or runs a machine-learning model.

For every saved step common to the reference and a run, it reads one frame at a time and
reports, for the run:

1. Stability: number of non-finite values, density range, largest speed.
2. Energy E = <|u - <u>|^2>/2 and enstrophy Z = <omega^2>/2 (spectral curl), as in
   ``check_forced.py`` beside this folder's parent.
3. The relative L2 difference ||u_run - u_ref|| / ||u_ref|| of the velocity, and the same of
   the density fluctuation, plus the decorrelation spectrum of the velocity difference
   D(n) / (E_run(n) + E_ref(n)) on integer shells (0 = identical, 1 = uncorrelated).
4. Where the run records the entropic path length ``mesoscopic/stability_scale`` (alpha):
   quantiles of |alpha - 2|, the fractions of cells beyond 1e-6, 1e-4, 1e-3, 1e-2, the range,
   the local effective viscosity it implies, and the viscous dissipation with it.
   The entropic BGK relaxes at 2 tau / alpha (kinet ``collisions/entropic/entropic.py``,
   ``time_scale``), so its local kinematic viscosity is c_s^2 (2 tau / alpha - 1/2) with
   c_s^2 = 1/3 and tau = 1/2 + 3 nu, and alpha > 4 tau gives a negative viscosity. The
   dissipation with it is 2 <nu_eff S:S> with S the strain rate of the saved velocity, against
   2 nu <S:S> (= 2 nu Z on a periodic incompressible field) for the nominal viscosity.
   Reasoning, not a kinet output: the alpha recorded at a saved step is taken as the one the
   collision of that step used.
5. The shell spectrum averaged over the steps >= --t-start for the reference and each run,
   with their ratio, and the tail from shell 256 to 512.

Usage:
    python compare_runs.py --ref REF.h5 --run NAME=RUN.h5 [--run ...] --nu 0.00147802 \
        --out PREFIX [--t-start 0] [--every 1]
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import h5py
import numpy as np

QUANTILES = (0.5, 0.9, 0.99, 0.9999)
THRESHOLDS = (1e-6, 1e-4, 1e-3, 1e-2)


def shell_index(n_cells: int) -> np.ndarray:
    """Integer shell |n| (rounded) of every Fourier index of an n_cells^2 periodic grid."""
    index = np.fft.fftfreq(n_cells, d=1.0 / n_cells)
    return np.rint(np.hypot(index[:, None], index[None, :])).astype(int)


def shell_spectrum(u: np.ndarray, radius: np.ndarray) -> np.ndarray:
    """E(n) = sum over the shell of |u_hat|^2 / 2, normalised so sum_n E(n) = <|u|^2>/2."""
    n_cells = u.shape[-1]
    u_hat = np.fft.fft2(u, axes=(-2, -1)) / (n_cells * n_cells)
    density = 0.5 * (np.abs(u_hat) ** 2).sum(axis=0)
    return np.bincount(radius.ravel(), weights=density.ravel(), minlength=n_cells)[: n_cells // 2 + 1]


def gradients(u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Spectral vorticity and S:S of a periodic (2, N, N) velocity, axis 0 = x (unit cells)."""
    n_cells = u.shape[-1]
    k = 2 * math.pi * np.fft.fftfreq(n_cells)
    kx, ky = k[:, None], k[None, :]
    ux_hat, uy_hat = np.fft.fft2(u[0]), np.fft.fft2(u[1])
    d = lambda f_hat, kk: np.fft.ifft2(1j * kk * f_hat).real  # noqa: E731
    dux_dx, dux_dy, duy_dx, duy_dy = d(ux_hat, kx), d(ux_hat, ky), d(uy_hat, kx), d(uy_hat, ky)
    omega = duy_dx - dux_dy
    strain2 = dux_dx**2 + duy_dy**2 + 0.5 * (dux_dy + duy_dx) ** 2
    return omega, strain2


def saved_slots(f: h5py.File) -> dict[int, int]:
    """Map saved step -> slot index along the time axis of a grouped rollout."""
    steps = f["time/time"][:]
    slots = np.flatnonzero(np.isfinite(steps))
    return {int(round(steps[s])): int(s) for s in slots}


def slope(n: np.ndarray, e: np.ndarray, lo: int, hi: int) -> float:
    """Least-squares slope of log E against log n over lo <= n <= hi."""
    sel = (n >= lo) & (n <= hi) & (e > 0)
    return float(np.polyfit(np.log(n[sel]), np.log(e[sel]), 1)[0])


def main() -> None:
    """Parse the arguments, compare frame by frame, and write PREFIX.txt and PREFIX.npz."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--ref", type=Path, required=True)
    p.add_argument("--ref-name", default="bgk")
    p.add_argument("--run", action="append", required=True, help="NAME=PATH, repeatable")
    p.add_argument("--nu", type=float, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--t-start", type=float, default=0.0)
    p.add_argument("--every", type=int, default=1)
    a = p.parse_args()
    if a.nu <= 0 or a.every < 1:
        raise SystemExit("--nu must be positive and --every at least 1")
    runs = dict(item.split("=", 1) for item in a.run)
    tau = 0.5 + 3.0 * a.nu  # D2Q9, c_s^2 = 1/3: nu = c_s^2 (tau - 1/2)

    ref = h5py.File(a.ref, "r")
    handles = {name: h5py.File(path, "r") for name, path in runs.items()}
    ref_slots = saved_slots(ref)
    common = sorted(set(ref_slots).intersection(*[saved_slots(h).keys() for h in handles.values()]))
    common = common[:: a.every]
    n_cells = ref["observables/velocity"].shape[-1]
    radius = shell_index(n_cells)
    n_index = np.arange(n_cells // 2 + 1)
    names = [a.ref_name, *runs]
    spec_sum = {name: np.zeros(n_cells // 2 + 1) for name in names}
    spec_count = 0
    lines = [f"reference {a.ref_name}: {a.ref}"] + [f"run {k}: {v}" for k, v in runs.items()]
    lines += [f"nu = {a.nu:.6g}, tau = {tau:.8f}, 4 tau = {4 * tau:.6f} (alpha above it: negative viscosity)",
              f"common saved steps: {len(common)} (every {a.every}), {common[0]} .. {common[-1]}", ""]
    table: dict[str, list[dict]] = {name: [] for name in names}
    decor: dict[str, dict[int, np.ndarray]] = {name: {} for name in runs}
    for step in common:
        u_ref = ref["observables/velocity"][0, :, ref_slots[step]]
        r_ref = ref["observables/density"][0, 0, ref_slots[step]]
        fields = {a.ref_name: (u_ref, r_ref, None)}
        for name, h in handles.items():
            s = saved_slots(h)[step]
            alpha = h["mesoscopic/stability_scale"][0, 0, s] if "mesoscopic/stability_scale" in h else None
            fields[name] = (h["observables/velocity"][0, :, s], h["observables/density"][0, 0, s], alpha)
        e_ref = None
        for name, (u, r, alpha) in fields.items():
            nonfinite = int((~np.isfinite(u)).sum() + (~np.isfinite(r)).sum())
            row = {"step": step, "nonfinite": nonfinite}
            if nonfinite == 0:
                uc = u - u.mean(axis=(1, 2), keepdims=True)
                omega, strain2 = gradients(uc)
                e_n = shell_spectrum(uc, radius)
                row.update(E=0.5 * float((uc**2).sum(axis=0).mean()), Z=0.5 * float((omega**2).mean()),
                           u_max=float(np.sqrt((u**2).sum(axis=0)).max()),
                           rho_min=float(r.min()), rho_max=float(r.max()),
                           diss_nominal=2 * a.nu * float(strain2.mean()))
                if name == a.ref_name:
                    e_ref = e_n
                else:
                    du = u - u_ref
                    row["rel_l2_u"] = float(np.sqrt((du**2).sum() / (u_ref**2).sum()))
                    dr, drr = r - r.mean(), r_ref - r_ref.mean()
                    row["rel_l2_drho"] = float(np.sqrt(((dr - drr) ** 2).sum() / (drr**2).sum()))
                    diff_n = shell_spectrum(du - du.mean(axis=(1, 2), keepdims=True), radius)
                    decor[name][step] = diff_n / np.maximum(e_n + e_ref, 1e-300)
                if alpha is not None and np.isfinite(alpha).all():
                    dev = np.abs(alpha - 2.0).ravel()
                    nu_eff = (2 * tau / alpha - 0.5) / 3.0
                    row.update(alpha_min=float(alpha.min()), alpha_max=float(alpha.max()),
                               alpha_mean_dev=float(dev.mean()),
                               **{f"q{q}": float(np.quantile(dev, q)) for q in QUANTILES},
                               **{f"frac>{t:g}": float((dev > t).mean()) for t in THRESHOLDS},
                               frac_negative_nu=float((alpha > 4 * tau).mean()),
                               nu_eff_min=float(nu_eff.min()), nu_eff_max=float(nu_eff.max()),
                               diss_effective=2 * float((nu_eff * strain2).mean()))
                if step >= a.t_start:
                    spec_sum[name] += e_n
            table[name].append(row)
        if step >= a.t_start:
            spec_count += 1

    for name in names:
        lines.append(f"== {name}: step nonfinite E Z u_max rho_min rho_max diss_nominal(2nu<S:S>)"
                     + ("" if name == a.ref_name else " rel_l2_u rel_l2_drho"))
        for row in table[name]:
            if row["nonfinite"]:
                lines.append(f"{row['step']} NONFINITE {row['nonfinite']}")
                continue
            extra = "" if name == a.ref_name else f" {row['rel_l2_u']:.4e} {row['rel_l2_drho']:.4e}"
            lines.append(f"{row['step']} 0 {row['E']:.5e} {row['Z']:.5e} {row['u_max']:.4e} "
                         f"{row['rho_min']:.5f} {row['rho_max']:.5f} {row['diss_nominal']:.4e}{extra}")
        rows_alpha = [r for r in table[name] if "alpha_min" in r]
        if rows_alpha:
            lines.append(f"-- {name} alpha: step min max mean|a-2| q50 q90 q99 q99.99 "
                         + " ".join(f"frac>{t:g}" for t in THRESHOLDS)
                         + " frac(alpha>4tau) nu_eff_min nu_eff_max diss_eff/diss_nominal")
            for r in rows_alpha:
                lines.append(f"{r['step']} {r['alpha_min']:.6f} {r['alpha_max']:.6f} {r['alpha_mean_dev']:.3e} "
                             + " ".join(f"{r[f'q{q}']:.3e}" for q in QUANTILES) + " "
                             + " ".join(f"{r[f'frac>{t:g}']:.4e}" for t in THRESHOLDS)
                             + f" {r['frac_negative_nu']:.3e} {r['nu_eff_min']:.4e} {r['nu_eff_max']:.4e}"
                             f" {r['diss_effective'] / r['diss_nominal']:.5f}")
        lines.append("")

    for name in runs:
        good = sorted(decor[name])
        if not good:
            continue
        lines.append(f"== decorrelation spectrum {name} vs {a.ref_name}: D(n)/(E_run(n)+E_ref(n)) "
                     "at shells 2 4 8 16 32 64 128 256 512")
        for step in good[:: max(1, len(good) // 10)] + ([good[-1]] if len(good) > 1 else []):
            v = decor[name][step]
            lines.append(f"{step} " + " ".join(f"{v[n]:.3e}" for n in (2, 4, 8, 16, 32, 64, 128, 256, 512)))
        lines.append("")

    if spec_count:
        spec = {name: spec_sum[name] / spec_count for name in names}
        lines.append(f"== spectra averaged over steps >= {a.t_start:.0f} ({spec_count} frames)")
        for name in names:
            s = spec[name]
            peak = int(np.argmax(s[1:]) + 1)
            lines.append(f"{name}: peak shell {peak}, E(peak) {s[peak]:.4e}; E(512)/E(peak) {s[512] / s[peak]:.3e}; "
                         f"min over 256..512 at shell {256 + int(np.argmin(s[256:513]))}; "
                         f"slope 6-28 {slope(n_index, s, 6, 28):.3f}; slope 40-120 {slope(n_index, s, 40, 120):.3f}; "
                         f"slope 256-400 {slope(n_index, s, 256, 400):.3f}; slope 448-512 {slope(n_index, s, 448, 512):.3f}; "
                         f"energy above shell 256 {s[257:].sum():.4e} ({s[257:].sum() / s.sum():.3e} of total)")
        lines.append("shell " + " ".join(f"E_{name}" for name in names) + " "
                     + " ".join(f"ratio_{name}/{a.ref_name}" for name in runs))
        for n in list(range(1, 65)) + list(range(80, 513, 16)):
            lines.append(f"{n} " + " ".join(f"{spec[name][n]:.5e}" for name in names) + " "
                         + " ".join(f"{spec[name][n] / spec[a.ref_name][n]:.4f}" for name in runs))
        np.savez(Path(str(a.out) + ".npz"), shells=n_index, **{f"spectrum_{k}": v for k, v in spec.items()})
    Path(str(a.out) + ".txt").write_text("\n".join(lines) + "\n")
    print(f"wrote {a.out}.txt")


if __name__ == "__main__":
    main()
