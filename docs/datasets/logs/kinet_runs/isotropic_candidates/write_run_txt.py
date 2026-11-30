"""Write <P>/job_<id>/RUN.txt for one job of candidates_driver.py runs, and copy its configs.

Research-grade helper, adapted from _provenance/shear_layer_ensemble/write_run_txt.py.
Usage: python write_run_txt.py JOB_ID ARGS_FILE "SBATCH LINE"
P (the provenance folder, default _provenance/isotropic_candidates), KINET_PROJECT (the kinet tree
run) and ENV_SH (the environment script) are read from the environment, as the job scripts take
them. Reads the job's working directory (_work/<P name>/job_<id>/), the summary.json that
candidates_driver.py wrote for each kind, and sacct. ARGS_FILE holds the driver's arguments, one
invocation per line; for a run_realisations_job.sh job, which calls the driver once per key and logs
each step in its Slurm output, it is one line naming the kind, the keys and --out. Copies each kind's
composed configuration to configs/Re-<re>_<kind>.json and kinet's saved config.yaml beside it (into the
job's folder when P is not the step-20 folder, since one kind there runs with several save cadences). Exits
non-zero if a run of the job did not reach its last step (the record is written either way).
"""

import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

W = Path("/pscratch/sd/k/khegazy/kinet_datasets")
P = Path(os.environ.get("P", W / "_provenance/isotropic_candidates"))
K = os.environ.get("KINET_PROJECT", "/global/u2/k/khegazy/projects/pde/kinet")
ENV_SH = os.environ.get("ENV_SH", "/pscratch/sd/k/khegazy/kinet_datasets/_work/env.sh")
job, args_file, sbatch = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
wd = W / "_work" / P.name / f"job_{job}"
slurm_out = W / "_work" / P.name / f"slurm_{job}.out"
dst = P / f"job_{job}"
dst.mkdir(parents=True, exist_ok=True)
configs = P / "configs" if P.name == "isotropic_candidates" else dst
configs.mkdir(exist_ok=True)


def sh(cmd: str) -> str:
    """Run a shell command and return its stripped stdout."""
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()


lines = [f"# Isotropic candidates job {job}",
         f"slurm_job_id: {job}",
         "sacct: " + sh(f"sacct -j {job} -X -n -P -o JobID,JobName,Partition,QOS,Account,Submit,Start,End,Elapsed,State,ExitCode,NodeList"),
         f"sbatch_exact (from {W}/_work/{P.name}): {sbatch}",
         f"args_file: {args_file} (copied here)",
         f"kinet: {sh(f'git -C {K} rev-parse HEAD')} branch {sh(f'git -C {K} branch --show-current')}; "
         f"uncommitted changes: {sh(f'git -C {K} status --short') or 'none'}",
         "torch: " + sh("/global/u2/k/khegazy/projects/pde/kinet/.venv/bin/python -c 'import torch; print(torch.__version__)'"),
         f"environment: source {ENV_SH}   # kinet .venv unchanged, KINET_PROJECT, caches on scratch",
         f"working_directory: {wd}"]
if (wd / "invocations.txt").exists():
    lines += ["invocations (rc and wall time from run_candidates_job.sh):"]
    lines += ["  " + x for x in (wd / "invocations.txt").read_text().splitlines()]
else:
    lines += ["steps (rc and wall time from the Slurm output of run_realisations_job.sh):"]
    lines += ["  " + x for x in slurm_out.read_text().splitlines()]
all_ok = True
for i, raw in enumerate([x for x in args_file.read_text().splitlines() if x.strip() and not x.startswith("#")], 1):
    a = shlex.split(raw)
    re_key, kinds, out = a[a.index("--re") + 1], a[a.index("--kinds") + 1].split(","), Path(a[a.index("--out") + 1])
    keys = a[a.index("--keys") + 1].split(",") if "--keys" in a else None  # a shared folder holds other jobs' runs too
    command = wd / f"command_{i}.txt"
    lines += [f"invocation {i}:", "  command: " + (command.read_text().strip() if command.exists() else raw)]
    for kind in kinds:
        kdir = out / f"Re-{re_key}" / kind
        sp = kdir / "summary.json"
        if not sp.exists():
            lines.append(f"  kind {kind}: no summary.json (not started)")
            all_ok = False
            continue
        s = json.loads(sp.read_text())
        shutil.copy(kdir / "composed_config.json", configs / f"Re-{re_key}_{kind}.json")
        first = next(iter(s["runs"].values()))
        cfg = Path(first["path"]).parent / "config.yaml"
        if cfg.exists():
            shutil.copy(cfg, configs / f"Re-{re_key}_{kind}_config.yaml")
        lines += [f"  kind {kind}: grid {s['grid']}^2, Re {s['reynolds']:g} (reference {s['reynolds_reference']:g} x {s['reynolds_factor']}), "
                  f"collision {s['collision']}, steps {s['steps']}, io.save_every_n {s['save_every_n']}; device {s['device']}; "
                  f"kinet commit recorded by the driver {s['kinet_commit']}; simulator build {s['build_s']} s",
                  f"    composed config: {configs.name}/Re-{re_key}_{kind}.json; overrides: {' '.join(s['overrides'])}",
                  "    runs (reference key | stop_reason | status | last saved step | saved frames | reached | IC max diff rho, u | rollout wall s | bytes | path | error):"]
        for key, r in s["runs"].items():
            if keys is not None and key not in keys:
                continue
            all_ok &= bool(r["reached_last_step"])
            lines.append(f"      {key} | {r.get('stop_reason')} | {r.get('kinet_rollout_status')} | {r.get('last_saved_step')} | "
                         f"{r.get('saved_frames')} | {r['reached_last_step']} | {r.get('ic_max_abs_density_diff')}, "
                         f"{r.get('ic_max_abs_velocity_diff')} | {r['rollout_wall_s']} | {r.get('bytes')} | {r['path']} | {r.get('error')}")
lines.append(f"every run reached its last step: {all_ok}")
lines.append("checkpoints: the driver deletes <run>/sim_checkpoints after each run; remaining: "
             + (sh(f"find {out} -name sim_checkpoints") or "none"))
shutil.copy(args_file, dst / args_file.name)
shutil.copy(slurm_out, dst / f"slurm_{job}.out")
for f in sorted(wd.glob("log_*.txt")) + sorted(wd.glob("sim_*.txt")):
    # keep the log without its per-100-step progress lines (they are most of its size)
    kept = [x for x in f.read_text().splitlines() if "accepted step=" not in x]
    (dst / f.name).write_text("\n".join(kept) + "\n")
(dst / "RUN.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
if not all_ok:
    sys.exit(f"job {job} has a run that did not reach its last step")
