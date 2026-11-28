#!/bin/bash
# Copy one finished kinet simulate run of the shear-layer fine-grid work into
# _provenance/shear_fine/runs/<run name>/: config.yaml, manifest.yaml, the resolved_config.yaml
# and run_provenance.yaml of every job that ran it, and RUN.txt with the commands, the jobs'
# sacct lines, the device, the rollout and its last-step check. Text only.
# Usage: collect_shear_run.sh RUN_NAME
set -euo pipefail
name=${1:?run name}
P=/pscratch/sd/k/khegazy/kinet_datasets/_provenance/shear_fine
source "$P/env.sh"
run=$W/_work/shear_fine/$name
out=$P/runs/$name
mkdir -p "$out"
h5=$(grep -ho "Updated manifest for [^ ]*rollout.h5" "$run"/log_simulate_*.txt | tail -1 | sed 's/Updated manifest for //')
[ -n "$h5" ] || { echo "no rollout recorded for $name" >&2; exit 1; }
ident=$(dirname "$(dirname "$(dirname "$h5")")")
cp "$ident/config.yaml" "$ident/manifest.yaml" "$out/"
for hyd in "$run"/outputs/*/*/simulate/job_*; do
    stamp=$(basename "$hyd")
    cp "$hyd/resolved_config.yaml" "$out/resolved_config_${stamp}.yaml"
    cp "$hyd/run_provenance.yaml" "$out/run_provenance_${stamp}.yaml"
done
{
    echo "# Run $name"
    echo "rollout: $h5"
    echo "rollout_bytes: $(stat -c %s "$h5")"
    echo "last_step_check: $(python -B -c "import sys,h5py,numpy as np; f=h5py.File(sys.argv[1],'r'); a=f.attrs; s=f['time/time_index'][:]; fin=s[np.isfinite(s)]; print('kinet_rollout_status=%s kinet_last_completed_step=%s total_pred_length=%s last_saved_step=%d saved_frames=%d reached_last_step=%s' % (a['kinet_rollout_status'], a.get('kinet_last_completed_step'), a.get('kinet_rollout_total_pred_length'), fin[-1], fin.size, a['kinet_rollout_status']=='complete' and int(fin[-1])==int(a.get('kinet_rollout_total_pred_length'))))" "$h5")"
    echo "kinet: worktree $KINET_WORKTREE (detached, origin/main) commit $(git -C "$KINET_WORKTREE" rev-parse HEAD); uncommitted changes: $(git -C "$KINET_WORKTREE" status --short | wc -l) files"
    echo "environment: source $P/env.sh   # kinet .venv unchanged, worktree first on PYTHONPATH, caches on scratch"
    echo "working_directory: $run"
    echo "launch: sbatch --account=m4790 --constraint=gpu --qos=<debug|regular> --nodes=1 --ntasks=1 --cpus-per-task=32 --gpus-per-node=1 --time=<limit> $P/run_shear_job.sh <runs file>"
    for cmd in "$run"/command_simulate_*.txt; do
        job=$(basename "$cmd" .txt | sed 's/command_simulate_//')
        echo "job $job:"
        echo "  sacct: $(sacct -j "$job" -X -n -P -o JobID,JobName,Partition,QOS,Submit,Start,End,Elapsed,State,ExitCode,NodeList)"
        echo "  in_job: $(grep "^$name simulate job=$job " "$W/_work/shear_fine/runs.txt" || true)"
        echo "  header: $(grep -h "NVIDIA\|^torch" "$W/_work/shear_fine/job_${job}_header.txt" | sort -u | tr "\n" " ")"
        echo "  stop: $(grep -h "Rollout finished\|stop_reason=shutdown\|Resuming" "$run/log_simulate_${job}.txt" | tail -2 | sort -u | tr "\n" " ")"
        echo "  command: $(cat "$cmd")"
    done
} > "$out/RUN.txt"
echo "collected $name -> $out"
