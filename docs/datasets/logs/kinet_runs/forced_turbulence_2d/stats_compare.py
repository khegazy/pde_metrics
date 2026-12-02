"""Statistics of forced 2D kinet rollouts on a common physical clock and length, for grid comparison.

Prototype (analysis for one decision: BGK 1024^2, entropic 1024^2, entropic 2048^2).
Solver output only; nothing here trains or runs a machine-learning model.

Rollouts on different grids and clocks cannot be compared field by field once the flow has
decorrelated (and kinet's 2048^2 initial condition and forcing are other random draws), so
this compares statistics over a window of physical time. Units are those of the 1024^2 run:
length in its cells (the domain is L = 1024 whatever the grid, so the wavenumber of shell n
is 2 pi n / L), time in its steps. A run on a grid refined by r under acoustic scaling has the
same lattice velocity, so velocities need no conversion; its step labels are divided by r.

Per run, over the frames with physical step in [--t0, --t1] (every --every of them):

1. Energy E = <|u - <u>|^2>/2: mean, standard deviation over mean, means of the two halves.
   Enstrophy Z = <omega^2>/2 (spectral curl), rms speed and Mach number (c_s = 1/sqrt(3)),
   largest speed and local Mach number, density range, non-finite values.
2. Energy budget of the incompressible stationary balance eps_I = eps_alpha + eps_nu with
   eps_alpha = 2 alpha_drag E and eps_nu = 2 nu Z (standard derivation, the dataset page's
   Eq. 3). Where the rollout records the entropic path length alpha, also
   eps_nu_eff = 2 nu <r S:S>, r = (2 tau / alpha - 1/2) / (tau - 1/2) the local viscosity of the
   entropic BGK over the nominal one (kinet ``EntropicBGK.time_scale`` relaxes at 2 tau / alpha),
   and quantiles of |alpha - 2|.
3. Shell spectrum E(n) averaged over the window, slopes over 6-28 and 40-120, compensated
   spectra n^(5/3) E and n^3 E, the tail.
4. Spectral energy flux Pi(K) = -sum_{|n| <= K} Re[u_hat^* . (u . grad u)_hat] (incompressible
   form of the nonlinear transfer, no dealiasing; a diagnostic, so the aliasing error at the
   highest shells is accepted), mean over the window at K = 4, 8, 16, 24, 29, 32, 48, 64, 128, 256.
   Pi > 0 is a forward transfer.

Usage:
    python stats_compare.py --run NAME=PATH[,scale=R][,tau=T] [--run ...] --t0 50000 \
        --t1 220000 --every 2 --nu 0.00147802 --alpha 5e-5 --out PREFIX
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import h5py
import numpy as np

L_DOMAIN = 1024.0
FLUX_SHELLS = (4, 8, 16, 24, 29, 32, 48, 64, 128, 256)
TABLE_SHELLS = (1, 2, 3, 4, 6, 8, 12, 16, 20, 24, 28, 32, 36, 40, 48, 64, 80, 96, 120, 128,
                160, 192, 256, 320, 384, 448, 512, 640, 768, 896, 1024)


def parse_run(spec: str) -> tuple[str, Path, float, float | None, int | None]:
    """NAME=PATH[,scale=R][,tau=T][,every=K] -> (name, path, scale, tau, every); every overrides --every."""
    name, rest = spec.split("=", 1)
    parts = rest.split(",")
    opts = dict(p.split("=", 1) for p in parts[1:])
    tau = float(opts["tau"]) if "tau" in opts else None
    every = int(opts["every"]) if "every" in opts else None
    return name, Path(parts[0]), float(opts.get("scale", 1.0)), tau, every


def frame_stats(u: np.ndarray, r: np.ndarray, alpha: np.ndarray | None, tau: float | None) -> dict:
    """Statistics of one frame; u is (2, N, N) with axis 0 = x, r is (N, N)."""
    n_cells = u.shape[-1]
    uc = u - u.mean(axis=(1, 2), keepdims=True)
    k1 = 2 * math.pi * np.fft.fftfreq(n_cells, d=L_DOMAIN / n_cells)  # physical wavenumber
    kx, ky = k1[:, None], k1[None, :]
    index = np.fft.fftfreq(n_cells, d=1.0 / n_cells)
    radius = np.rint(np.hypot(index[:, None], index[None, :])).astype(int)
    uh = np.fft.fft2(uc, axes=(-2, -1))
    der = lambda fh, kk: np.fft.ifft2(1j * kk * fh).real  # noqa: E731
    dux_dx, dux_dy, duy_dx, duy_dy = der(uh[0], kx), der(uh[0], ky), der(uh[1], kx), der(uh[1], ky)
    omega = duy_dx - dux_dy
    strain2 = dux_dx**2 + duy_dy**2 + 0.5 * (dux_dy + duy_dx) ** 2
    norm = 1.0 / (n_cells * n_cells) ** 2
    spec = np.bincount(radius.ravel(), weights=0.5 * (np.abs(uh) ** 2).sum(axis=0).ravel() * norm,
                       minlength=n_cells)[: n_cells // 2 + 1]
    nl = np.stack([uc[0] * dux_dx + uc[1] * dux_dy, uc[0] * duy_dx + uc[1] * duy_dy])
    transfer = -(np.conj(uh) * np.fft.fft2(nl, axes=(-2, -1))).real.sum(axis=0) * norm
    t_shell = np.bincount(radius.ravel(), weights=transfer.ravel(), minlength=n_cells)[: n_cells // 2 + 1]
    speed = np.sqrt((u**2).sum(axis=0))
    out = {"E": 0.5 * float((uc**2).sum(axis=0).mean()), "Z": 0.5 * float((omega**2).mean()),
           "SS": float(strain2.mean()), "u_max": float(speed.max()), "rho_min": float(r.min()),
           "rho_max": float(r.max()), "spec": spec, "flux": -np.cumsum(t_shell),
           "nonfinite": int((~np.isfinite(u)).sum() + (~np.isfinite(r)).sum())}
    if alpha is not None and tau is not None:
        ratio = (2 * tau / alpha - 0.5) / (tau - 0.5)
        dev = np.abs(alpha - 2.0).ravel()
        out.update(SS_eff=float((ratio * strain2).mean()), alpha_q50=float(np.quantile(dev, 0.5)),
                   alpha_q99=float(np.quantile(dev, 0.99)), alpha_frac_1e2=float((dev > 1e-2).mean()),
                   alpha_frac_neg_nu=float((alpha > 4 * tau).mean()), alpha_min=float(alpha.min()),
                   alpha_max=float(alpha.max()))
    return out


def slope(n: np.ndarray, e: np.ndarray, lo: int, hi: int) -> float:
    """Least-squares slope of log E against log n over lo <= n <= hi."""
    sel = (n >= lo) & (n <= hi) & (e > 0)
    return float(np.polyfit(np.log(n[sel]), np.log(e[sel]), 1)[0])


def main() -> None:
    """Parse the arguments, read each rollout frame by frame, write PREFIX.txt and PREFIX.npz."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--run", action="append", required=True)
    p.add_argument("--t0", type=float, required=True)
    p.add_argument("--t1", type=float, required=True)
    p.add_argument("--every", type=int, default=1)
    p.add_argument("--nu", type=float, required=True, help="viscosity in 1024^2 lattice units")
    p.add_argument("--alpha", type=float, required=True, help="drag rate per 1024^2 step")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    lines = [f"window: physical (1024^2) steps {a.t0:.0f} to {a.t1:.0f}, every {a.every} saved frame; "
             f"nu = {a.nu:.6g}, drag alpha = {a.alpha:.3g}; units: 1024^2 cells and steps", ""]
    summary, spectra, fluxes = {}, {}, {}
    for spec in a.run:
        name, path, scale, tau, every = parse_run(spec)
        with h5py.File(path, "r") as f:
            labels = f["time/time"][:]
            slots = [s for s in np.flatnonzero(np.isfinite(labels)) if a.t0 <= labels[s] / scale <= a.t1][:: every or a.every]
            has_alpha = "mesoscopic/stability_scale" in f
            rows = []
            for s in slots:
                u = f["observables/velocity"][0, :, s]
                r = f["observables/density"][0, 0, s]
                al = f["mesoscopic/stability_scale"][0, 0, s] if has_alpha else None
                row = frame_stats(u, r, al, tau)
                row["step"] = labels[s] / scale
                rows.append(row)
        if not rows:
            raise SystemExit(f"{name}: no frames in the window")
        e = np.array([x["E"] for x in rows])
        half = len(rows) // 2
        n_index = np.arange(rows[0]["spec"].size)
        sp = np.mean([x["spec"] for x in rows], axis=0)
        fl = np.mean([x["flux"] for x in rows], axis=0)
        spectra[name], fluxes[name] = sp, fl
        z = float(np.mean([x["Z"] for x in rows]))
        eps_a, eps_nu = 2 * a.alpha * float(e.mean()), 2 * a.nu * z
        u_rms = math.sqrt(2 * float(e.mean()))
        d = {"frames": len(rows), "first": rows[0]["step"], "last": rows[-1]["step"],
             "nonfinite": sum(x["nonfinite"] for x in rows), "E": float(e.mean()),
             "E_std/mean": float(e.std() / e.mean()), "E_half1": float(e[:half].mean()),
             "E_half2": float(e[half:].mean()), "Z": z, "u_rms": u_rms, "Ma_rms": u_rms * math.sqrt(3),
             "u_max": max(x["u_max"] for x in rows), "Ma_max": max(x["u_max"] for x in rows) * math.sqrt(3),
             "rho_min": min(x["rho_min"] for x in rows), "rho_max": max(x["rho_max"] for x in rows),
             "eps_alpha": eps_a, "eps_nu(2nuZ)": eps_nu, "eps_I": eps_a + eps_nu,
             "drag_share": eps_a / (eps_a + eps_nu), "eps_nu(2nu<SS>)": 2 * a.nu * float(np.mean([x["SS"] for x in rows])),
             "slope_6_28": slope(n_index, sp, 6, 28), "slope_40_120": slope(n_index, sp, 40, 120),
             "peak_shell": int(np.argmax(sp[1:]) + 1), "E(512)/E(peak)": float(sp[512] / sp[1:].max()),
             "E_above_256/E": float(sp[257:].sum() / sp.sum())}
        if "SS_eff" in rows[0]:
            eps_eff = 2 * a.nu * float(np.mean([x["SS_eff"] for x in rows]))
            d.update({"eps_nu_eff(2nu<rSS>)": eps_eff, "drag_share_eff": eps_a / (eps_a + eps_eff),
                      "alpha |a-2| q50": float(np.mean([x["alpha_q50"] for x in rows])),
                      "alpha |a-2| q99": float(np.mean([x["alpha_q99"] for x in rows])),
                      "alpha frac |a-2|>1e-2": float(np.mean([x["alpha_frac_1e2"] for x in rows])),
                      "alpha frac alpha>4tau": float(np.mean([x["alpha_frac_neg_nu"] for x in rows])),
                      "alpha min": min(x["alpha_min"] for x in rows), "alpha max": max(x["alpha_max"] for x in rows)})
        summary[name] = d
    names = list(summary)
    keys = list(dict.fromkeys(k for n in names for k in summary[n]))
    lines.append("quantity | " + " | ".join(names))
    for k in keys:
        vals = [summary[n].get(k) for n in names]
        lines.append(f"{k} | " + " | ".join("-" if v is None else (f"{v:.5g}" if isinstance(v, float) else str(v)) for v in vals))
    lines += ["", "shell | " + " | ".join(f"E_{n}" for n in names) + " | " + " | ".join(f"n^(5/3)E_{n}" for n in names)
              + " | " + " | ".join(f"n^3E_{n}" for n in names)]
    for n in TABLE_SHELLS:
        if any(n < spectra[m].size for m in names):
            vals = [spectra[m][n] if n < spectra[m].size else float("nan") for m in names]
            lines.append(f"{n} | " + " | ".join(f"{v:.4e}" for v in vals) + " | "
                         + " | ".join(f"{v * n ** (5 / 3):.4e}" for v in vals) + " | "
                         + " | ".join(f"{v * n ** 3:.4e}" for v in vals))
    lines += ["", "flux Pi(K), window mean | " + " | ".join(names)]
    for k in FLUX_SHELLS:
        lines.append(f"{k} | " + " | ".join(f"{fluxes[m][k]:.4e}" if k < fluxes[m].size else "-" for m in names))
    Path(str(a.out) + ".txt").write_text("\n".join(lines) + "\n")
    np.savez(Path(str(a.out) + ".npz"), **{f"spectrum_{m}": spectra[m] for m in names},
             **{f"flux_{m}": fluxes[m] for m in names})
    print("\n".join(lines))


if __name__ == "__main__":
    main()
