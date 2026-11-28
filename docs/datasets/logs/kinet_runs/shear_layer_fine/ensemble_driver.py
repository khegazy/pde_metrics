"""Run a perturbed-initial-condition ensemble of the kinet Re 5e4 shear layer on a fine grid.

Research-grade record of the ensemble rerun of 2026-11-27, adapted from the driver of
BUILD_ORDER.md step 21 (docs/datasets/logs/kinet_runs/shear_layer_ensemble/ensemble_driver.py;
dataset_specs/01_physical_ensemble.md, Option B). Solver simulations only; nothing here trains
or runs a machine-learning model. Steps, the start and the save cadence are given on the clock
of the stored 256^2 dataset; a run on N^2 cells takes f = N / 256 solver steps per such step
(acoustic scaling).

What it does, in one Python process so start-up and torch.compile are paid once:

1. Step the case's own initial condition (kinet's `run_initialize`, as `kinet.apps.simulate`
   starts a fresh run) for f * S solver steps on N^2 cells without writing a rollout, so the
   start state, populations included, is that of the fine reference run at step S of the 256
   clock. That single state (density, velocity, F) is written to `--state-dir` and read back by
   later invocations of the same start, so the spin-up is paid once per start; the file is
   deleted once the ensemble is done. When `--reference` names the stored 256^2 reference file,
   the state's block mean is compared with its frame S and a departure above 1e-12 of the
   largest velocity is refused; without it the comparison is left to ensemble_checks.py
   (`validate --states`), which reads the kept state.
2. For each member draw a seeded, solenoidal, band-limited velocity perturbation du: the curl
   of a random stream function psi whose Fourier coefficients are white noise divided by |k| on
   the integer-wavenumber shell 1 <= |k| <= kmax (so du's coefficients are white Gaussian
   vectors projected perpendicular to k, spec 01, Sect. 5.1), rescaled to
   rms(du) = amplitude * u_rms, with u_rms = sqrt(<|u - <u>|^2>) of the start frame.
3. Enter it keeping the non-equilibrium part of the start state (spec 01, Sect. 5.1, route (i)):
       F_member = F + Feq(rho, u + du) - Feq(rho, u),
   with Feq kinet's own (entropic) equilibrium of the composed run.
4. Step it with kinet's library route (build_simulator -> initial_state -> simulator(...),
   00_how_to_use_kinet.md, Section 6a), writing a grouped rollout of macroscopic observables
   every f * save_every solver steps.
5. Refuse a run that did not reach its last step; delete any simulation checkpoint; stamp the
   provenance of the member (start step, seed, amplitude, reference file) as root attributes.
6. Coarse-grain the rollout to 256^2 with kinet's block mean (`coarse_grain_data`, temporal
   factor f * save_every with the window's last step, so each coarse frame is one saved step,
   read one window at a time), uncompressed; check that the coarse file holds every saved step
   on the fine run's clock and that its last frame is the block mean of the fine one; and delete
   the fine rollout. kinet's coarse graining reads every slot of a thinned rollout, saved or not,
   so it costs about as long as the member took to run; it runs in two worker processes on the
   node's CPUs while the GPU steps the next member, and a member waits until at most two fine
   rollouts are still being coarse-grained.

Usage (from a working directory on scratch, KINET_PROJECT set; see env.sh):
    python ensemble_driver.py --grid 1024 --start 2000 --members 0-16 --amplitude 1e-3 \
        --steps 5000 --save-every 10 --state-dir DIR --out DIR [--reference FLAT_256.h5] [--control 100]
"""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import Future, ProcessPoolExecutor, wait
from pathlib import Path

import h5py
import numpy as np
import torch

import kinet
from kinet.config.components.io import IOConfig
from kinet.data.coarse_graining.config import CoarseGrainConfig
from kinet.data.coarse_graining.pipeline import coarse_grain_data
from kinet.initialization.loader import run_initialize
from kinet.initialization.state import initial_state
from kinet.logging import KinetProcessLog
from kinet.runtime.distributed.process import single_process_config
from kinet.runtime.hydra.compose import compose_run_config
from kinet.runtime.hydra.simulate_save_config import simulate_save_config
from kinet.simulation.access import kinetic_solver_of
from kinet.simulation.rollout_control import RolloutControl

BASE = 256            # the grid and clock of the stored dataset
SEED_BASE = 20261127  # as the step-21 driver; seeds are SeedSequence([SEED_BASE, start, member])


def overrides(grid: int, steps: int, save_every: int, data_root: str, device: str) -> list[str]:
    """Hydra overrides of the fine reference run (docs/datasets/logs/kinet_runs/README.md):
    the shipped shear-layer case on grid^2 with Re 5e4 and `use_static_weights=false` as the
    archived run had; macroscopic observables only, no VTKHDF copy."""
    return [
        "case=doubly_periodic/shear_layer",
        f"++case.discretization.spatial.grid=[{grid},{grid}]",
        f"++case.discretization.temporal.grid={steps}",
        "++case.physics.parameters.reynolds=50000",
        "++case.lattice.use_static_weights=false",
        f"++io.save_every_n={save_every}",
        "++io.record_populations=false",
        "++io.record_equilibria=false",
        "++io.viz.vtkhdf_sidecar=false",
        f"++launch.device={device}",
        f"++launch.compile={'true' if device == 'cuda' else 'false'}",
        "task=simulate",
        f"++paths.data_root={data_root}",
    ]


def solenoidal_perturbation(n: int, kmax: float, seed: list[int], target_rms: float
                            ) -> tuple[np.ndarray, dict]:
    """Return du (2, n, n), the spectral curl of a random band-limited stream function.

    psi_hat = xi / |k| on 1 <= |k| <= kmax (integer mode numbers), xi the FFT of real white
    noise, so psi is real; du_x = d psi/dy, du_y = -d psi/dx (axis 0 is x, as in kinet's
    velocity channel 0). The result is rescaled to rms sqrt(<du_x^2 + du_y^2>) = target_rms.
    """
    rng = np.random.default_rng(np.random.SeedSequence(seed))
    m = np.fft.fftfreq(n, d=1.0 / n)                      # integer mode numbers
    kx, ky = np.meshgrid(m, m, indexing="ij")
    kmag = np.hypot(kx, ky)
    band = (kmag >= 1.0) & (kmag <= kmax)
    psi_hat = np.where(band, np.fft.fft2(rng.standard_normal((n, n))) / np.where(band, kmag, 1.0), 0.0)
    du_hat = np.stack([1j * ky * psi_hat, -1j * kx * psi_hat])
    du = np.fft.ifft2(du_hat).real
    du *= target_rms / np.sqrt(np.mean(np.sum(du**2, axis=0)))
    # Checks at the boundary: rms, spectral divergence, energy outside the band.
    dh = np.fft.fft2(du)
    div = np.fft.ifft2(1j * kx * dh[0] + 1j * ky * dh[1]).real
    vort = np.fft.ifft2(1j * kx * dh[1] - 1j * ky * dh[0]).real
    e = np.sum(np.abs(dh) ** 2, axis=0)
    checks = {
        "rms": float(np.sqrt(np.mean(np.sum(du**2, axis=0)))),
        "spectral_divergence_over_vorticity": float(np.abs(div).max() / np.abs(vort).max()),
        "energy_fraction_outside_band": float(e[~band].sum() / e.sum()),
    }
    if abs(checks["rms"] / target_rms - 1.0) > 1e-12 or checks["spectral_divergence_over_vorticity"] > 1e-12:
        raise RuntimeError(f"perturbation failed its checks: {checks}")
    return du, checks


def block(a: np.ndarray, r: int) -> np.ndarray:
    """Mean over r x r blocks of the last two axes (kinet's box coarse-graining)."""
    *lead, nx, ny = a.shape
    return a.reshape(*lead, nx // r, r, ny // r, r).mean(axis=(-3, -1))


def coarse_grain_member(h5: str, save_fine: int, n_frames: int, keep_fine: bool) -> dict:
    """Coarse-grain one fine member rollout to 256^2 beside it, check it, delete the fine file.

    Runs in a worker process. Returns what is recorded for the member; raises if the coarse
    file does not hold `n_frames` frames ending at the fine run's last saved time, or if its
    last frame is not the block mean of the fine run's last saved frame to 1e-13.
    """
    t0 = time.time()
    fine = Path(h5)
    cg = CoarseGrainConfig(input_file=fine, output_dir=fine.parent, tier_layout="flat",
                           targets_spatial=[BASE, BASE], temporal_factor=save_fine,
                           time_method="last", scheduler="threads", chunks={"T": save_fine},
                           ignore_datasets=["stability_scale", "momentum_time_scale", "pressure"],
                           io=IOConfig(backend="hdf5", compression=None, async_writer=False))
    coarse_grain_data(cg)
    coarse = Path(cg.output_file_path)
    with h5py.File(coarse, "r") as fc, h5py.File(fine, "r") as fh:
        last_slot = n_frames * save_fine - 1
        n_coarse = int(np.isfinite(fc["time/time_index"][:]).sum())
        shape = fc["observables/velocity"].shape
        dt_last = float(fc["time/time_convection"][-1]) - float(fh["time/time_convection"][last_slot])
        fine_u = fh["observables/velocity"][0, :, last_slot]
        # The entropic relaxation factor alpha (2 is plain BGK) at every 10th saved frame, read
        # before the fine file goes: it stays near 2 only with kinet's entropic equilibrium.
        alpha = [fh["mesoscopic/stability_scale"][0, 0, k * save_fine - 1]
                 for k in range(1, n_frames + 1, 10)]
        alpha_range = [float(min(x.min() for x in alpha)), float(max(x.max() for x in alpha))]
        dev = float(np.abs(fc["observables/velocity"][0, :, -1] - block(fine_u, fine_u.shape[-1] // BASE)).max()
                    / np.abs(fine_u).max())
    rec = {"coarse_path": str(coarse), "coarse_bytes": coarse.stat().st_size,
           "coarse_frames": n_coarse, "coarse_shape": list(shape),
           "coarse_last_time_minus_fine": dt_last, "coarse_last_frame_block_mean_departure": dev,
           "alpha_range_every_10th_saved_frame": alpha_range,
           "coarse_grain_wall_s": round(time.time() - t0, 2)}
    if n_coarse != n_frames or shape[-1] != BASE or abs(dt_last) > 1e-12 or dev > 1e-13:
        raise RuntimeError(f"{fine}: the coarse file is not every saved step on {BASE}^2: {rec}")
    if not keep_fine:
        fine.unlink()
        rec["fine_deleted"] = True
    return rec


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--grid", type=int, required=True, help="cells per side of the fine run")
    p.add_argument("--start", type=int, required=True, help="start, in steps of the 256 clock")
    p.add_argument("--members", default="0-16", help="member indices, 'a-b', 'a,b,c' or 'none'")
    p.add_argument("--amplitude", type=float, default=1e-3, help="rms(du) / u_rms of the start frame")
    p.add_argument("--extra", action="append", default=[], help="'member:amplitude', a run with that member's seed at another amplitude")
    p.add_argument("--control", type=int, default=0, help="also run du = 0 for this many steps (validation)")
    p.add_argument("--steps", type=int, default=5000, help="steps of the 256 clock")
    p.add_argument("--save-every", type=int, default=10, help="steps of the 256 clock")
    p.add_argument("--kmax", type=float, default=16.0)
    p.add_argument("--reference", default=None, help="flat 256^2 file of the fine reference run")
    p.add_argument("--state-dir", required=True, help="where the start state of each start is kept")
    p.add_argument("--keep-fine", action="store_true", help="keep each fine rollout")
    p.add_argument("--out", required=True)
    p.add_argument("--device", default="cuda")
    a = p.parse_args()
    f = a.grid // BASE
    if f * BASE != a.grid:
        raise ValueError(f"--grid {a.grid} is not a multiple of {BASE}")
    save_fine = f * a.save_every

    members = ([] if a.members == "none" else
               list(range(int(a.members.split("-")[0]), int(a.members.split("-")[1]) + 1))
               if "-" in a.members else [int(x) for x in a.members.split(",")])
    runs = [(f"member_{i:02d}_amp{a.amplitude:.0e}", i, a.amplitude, a.steps) for i in members]
    runs += [(f"member_{int(e.split(':')[0]):02d}_amp{float(e.split(':')[1]):.0e}", int(e.split(":")[0]),
              float(e.split(":")[1]), a.steps) for e in a.extra]
    if a.control:
        runs.insert(0, ("control_amp0", -1, 0.0, a.control))
    out = Path(a.out) / f"start_{a.start:05d}"
    out.mkdir(parents=True, exist_ok=True)
    log = KinetProcessLog("ensemble")

    run = compose_run_config(overrides(a.grid, f * max(r[3] for r in runs), save_fine,
                                       str(out / "_kinet_data_root"), a.device))
    simulator = kinet.build_simulator(run, logger=log, process_config=single_process_config(device=a.device),
                                      compile=bool(run.launch.compile))
    simulator.eval()
    solver = kinetic_solver_of(simulator)
    c_new = solver.lattice.velocities.cpu().numpy().astype(int)
    dev, dt = solver.lattice.velocities.device, torch.float64
    record_policy = type(solver).default_record_policy(simulator.context)

    # 1. The start state: the case's initial condition stepped f * S steps, kept as one state.
    n = a.grid
    state = Path(a.state_dir) / f"start_state_N{n}_step{a.start:05d}.npz"
    t0 = time.time()
    if state.exists():
        with np.load(state) as z:
            rho, u, F = z["density"], z["velocity"], z["F"]
    else:
        initial = run_initialize(solver, run, None)
        ref_fields = initial.fields
        if a.start:
            with torch.no_grad():
                simulator(ref_fields, control=RolloutControl(
                    pred_length=f * a.start, rollout_total_pred_length=f * a.start,
                    population_corrector=initial.population_corrector, record_policy=record_policy))
        rho = ref_fields.observables["density"].detach().cpu().numpy().reshape(n, n)
        # The carrier holds vector fields channel first, (1, C, X, Y), as the populations are.
        u = ref_fields.observables["velocity"].detach().cpu().numpy()
        F = ref_fields.dists["F"].detach().cpu().numpy()
        if u.shape != (1, 2, n, n) or F.shape != (1, len(c_new), n, n):
            raise RuntimeError(f"unexpected carrier layout: velocity {u.shape}, F {F.shape}")
        u, F = u[0], F[0]
        state.parent.mkdir(parents=True, exist_ok=True)
        np.savez(state.with_suffix(".partial.npz"), density=rho, velocity=u, F=F)
        state.with_suffix(".partial.npz").rename(state)
    spinup_wall = time.time() - t0
    u_rms = float(np.sqrt(np.mean(np.sum((u - u.mean(axis=(1, 2), keepdims=True)) ** 2, axis=0))))
    consistency = {
        "start_state": str(state), "spinup_steps": f * a.start, "spinup_wall_s": round(spinup_wall, 2),
        "max_abs_u": float(np.abs(u).max()),
        "max_abs_u_minus_moment_of_F": float(np.abs(np.einsum("qd,qxy->dxy", c_new, F) / F.sum(0) - u).max()),
    }
    if a.reference is not None:
        with h5py.File(a.reference, "r") as fr:
            if int(fr["time_index"][a.start]) != a.start:
                raise RuntimeError("reference frame index is not the step of the 256 clock")
            ref_rho, ref_u = fr["density"][0, 0, a.start], fr["velocity"][0, :, a.start]
        consistency["max_abs_block_rho_minus_reference"] = float(np.abs(block(rho, f) - ref_rho).max())
        consistency["max_abs_block_u_minus_reference"] = float(np.abs(block(u, f) - ref_u).max())
    log.info("start-state consistency: %s", consistency)
    if (consistency.get("max_abs_block_u_minus_reference", 0.0) > 1e-12 * consistency["max_abs_u"]
            or consistency.get("max_abs_block_rho_minus_reference", 0.0) > 1e-12
            or consistency["max_abs_u_minus_moment_of_F"] > 1e-13):
        raise RuntimeError(f"the start state is not the reference's: {consistency}")

    def carrier(vel: np.ndarray):
        """kinet's initial carrier painted with (rho, vel) and kinet's equilibrium of it."""
        def macros(x, y):
            return {"density": torch.as_tensor(rho, dtype=dt, device=dev),
                    "velocity": torch.as_tensor(np.moveaxis(vel, 0, -1).copy(), dtype=dt, device=dev),
                    "temperature": 1.0 / 3.0}  # weakly compressible: T = c_s^2 = 1/3 (lattice units)
        fields = initial_state(simulator, run, macros)
        solver.compute_equilibrium_populations(fields)
        return fields, fields.dists.pop("Feq")[0].cpu().numpy()

    _, Feq_base = carrier(u)
    kinet_commit = subprocess.run(["git", "-C", os.environ["KINET_PROJECT"], "rev-parse", "HEAD"],
                                  capture_output=True, text=True, check=True).stdout.strip()
    (out / "composed_config.json").write_text(json.dumps(simulate_save_config(run), indent=1, default=str))
    summary = {"grid": a.grid, "start_step_256": a.start, "reference": a.reference, "u_rms": u_rms,
               "kmax": a.kmax, "save_every_256": a.save_every, "kinet_commit": kinet_commit,
               "consistency": consistency,
               "device": torch.cuda.get_device_name() if a.device == "cuda" else "cpu", "runs": []}

    workers = ProcessPoolExecutor(max_workers=2, mp_context=multiprocessing.get_context("spawn"))
    pending: dict[str, Future] = {}
    for name, member, amp, steps in runs:
        while sum(not job.done() for job in pending.values()) >= 2:
            wait(list(pending.values()), return_when="FIRST_COMPLETED")
        seed = [SEED_BASE, a.start, member]
        if amp > 0:
            du, checks = solenoidal_perturbation(n, a.kmax, seed, amp * u_rms)
        else:
            du, checks = np.zeros_like(u), {"rms": 0.0}
        fields, Feq_pert = carrier(u + du)
        F_member = F + Feq_pert - Feq_base
        mom_err = float(np.abs(np.einsum("qd,qxy->dxy", c_new, F_member) / F_member.sum(0) - (u + du)).max())
        rho_err = float(np.abs(F_member.sum(0) - rho).max())
        if mom_err > 1e-13 or rho_err > 1e-13:
            raise RuntimeError(f"{name}: perturbed populations do not carry (rho, u + du): {mom_err}, {rho_err}")
        fields.dists["F"] = torch.as_tensor(F_member[None], dtype=dt, device=dev)
        run_dir = out / name
        if run_dir.exists():
            shutil.rmtree(run_dir)
        run_dir.mkdir(parents=True)
        h5 = run_dir / "rollout.h5"
        control = RolloutControl(pred_length=f * steps, save_results=True, record_forecast=True,
                                 save_dir=str(run_dir), save_config=simulate_save_config(run),
                                 output_path=str(h5), rollout_total_pred_length=f * steps,
                                 record_policy=record_policy)
        t0 = time.time()
        with torch.no_grad():
            simulator(fields, control=control)
        wall = time.time() - t0
        stats = solver.rollout_stats
        ckpt = run_dir / "sim_checkpoints"
        if ckpt.exists():
            shutil.rmtree(ckpt)
        with h5py.File(h5, "r+") as fh:
            s = fh["time/time"][:]
            last = int(s[np.isfinite(s)][-1])
            status = str(fh.attrs["kinet_rollout_status"])
            fh.attrs.update({"ensemble_reference_file": str(a.reference), "ensemble_start_step": a.start,
                             "ensemble_grid": a.grid, "ensemble_member": member,
                             "ensemble_seed": json.dumps(seed), "ensemble_amplitude_over_u_rms": amp,
                             "ensemble_start_u_rms": u_rms, "ensemble_kmax": a.kmax,
                             "ensemble_driver": os.path.abspath(__file__)})
        ok = stats.stop_reason == "completed" and status == "complete" and last == f * steps
        rec = {"name": name, "member": member, "seed": seed, "amplitude": amp, "steps_256": steps,
               "stop_reason": stats.stop_reason, "accepted_steps": stats.accepted_steps,
               "kinet_rollout_status": status, "last_saved_step": last, "reached_last_step": ok,
               "rollout_wall_s": round(wall, 2), "fine_path": str(h5), "fine_bytes": h5.stat().st_size,
               "perturbation_checks": checks, "momentum_err": mom_err, "density_err": rho_err}
        if not ok:
            summary["runs"].append(rec)
            (out / "summary.json").write_text(json.dumps(summary, indent=1))
            raise RuntimeError(f"{name} did not reach its last step: {rec}")
        # 6. Coarse-grain to the stored grid, check, delete the fine rollout, in a worker.
        pending[name] = workers.submit(coarse_grain_member, str(h5), save_fine, steps // a.save_every,
                                       a.keep_fine)
        summary["runs"].append(rec)
        log.info("RUN %s", json.dumps(rec))
        (out / "summary.json").write_text(json.dumps(summary, indent=1))
    failed = []
    for rec in summary["runs"]:
        try:
            rec.update(pending[rec["name"]].result())
        except Exception as err:  # recorded in the summary, then raised below
            rec["coarse_grain_error"] = repr(err)
            failed.append(rec["name"])
        log.info("COARSE %s", json.dumps(rec))
    workers.shutdown()
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    if failed:
        raise RuntimeError(f"coarse-graining failed for {failed}; see {out / 'summary.json'}")


if __name__ == "__main__":
    sys.exit(main())
