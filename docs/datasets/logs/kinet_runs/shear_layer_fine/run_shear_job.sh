#!/bin/bash
# Run kinet apps one after another in one Slurm job, for the shear-layer grid-convergence and
# fine-reference runs (2026-11-27). As run_kinet_job.sh of the earlier batches (single rank, the
# simulate line of kinet's slurm_scripts/submit_perlmutter.sh), with the code from the worktree
# of kinet origin/main named in env.sh beside this file, and with any kinet app per line, so a
# simulation and the coarse-graining of its rollout run in the same job. kinet's walltime guard
# exits 0 when it stops early, so the caller checks the last saved step, not the exit code.
#
# Usage: sbatch --account=m4790 --constraint=gpu --qos=<debug|regular> --nodes=1 --ntasks=1 \
#   --cpus-per-task=32 --gpus-per-node=1 --time=<limit> run_shear_job.sh RUNS_FILE
#   RUNS_FILE: one run per line, "<run name> <app> <hydra overrides...>", <app> one of
#   simulate, coarse_grain, or "sh" followed by a shell command (a check or a deletion).
set -uo pipefail
RUNS_FILE=${1:?runs file required}
P=/pscratch/sd/k/khegazy/kinet_datasets/_provenance/shear_fine
source "$P/env.sh"
nplace="${SLURM_CPUS_PER_TASK:-32}"
export OMP_NUM_THREADS="${nplace}" OMP_PLACES=threads OMP_PROC_BIND=spread
export MKL_NUM_THREADS="${nplace}" OPENBLAS_NUM_THREADS="${nplace}" NUMEXPR_NUM_THREADS="${nplace}"
job=${SLURM_JOB_ID:-none}
{
echo "job ${job} on $(hostname) start $(date -Is)"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
echo "kinet worktree $KINET_WORKTREE commit $(git -C "$KINET_WORKTREE" rev-parse HEAD)"
echo "kinet worktree status (empty means clean):"; git -C "$KINET_WORKTREE" status --short
python -B -c "import kinet, torch, h5py, numpy; print('kinet.__file__', kinet.__file__); print('torch', torch.__version__, 'cuda', torch.version.cuda, 'h5py', h5py.__version__, 'numpy', numpy.__version__)"
} 2>&1 | tee -a "$W/_work/shear_fine/job_${job}_header.txt"
set -f  # no globbing of overrides such as [1024,1024]
status=0
while read -r name app rest; do
    [ -z "${name}" ] && continue
    [[ "${name}" == \#* ]] && continue
    rundir="$W/_work/shear_fine/${name}"
    mkdir -p "${rundir}" && cd "${rundir}" || exit 1
    if [ "${app}" = "sh" ]; then
        cmd=(bash -c "${rest}")
    else
        # shellcheck disable=SC2086
        cmd=(python -m "kinet.apps.${app}" "task=${app}" ${rest}
             distributed.is_distributed=false distributed.is_slurm=true)
    fi
    printf '%q ' "${cmd[@]}" >> "command_${app}_${job}.txt"; echo >> "command_${app}_${job}.txt"
    t0=$(date +%s.%N)
    "${cmd[@]}" >> "log_${app}_${job}.txt" 2>&1
    rc=$?
    t1=$(date +%s.%N)
    echo "${name} ${app} job=${job} rc=${rc} wall_s=$(python -c "print(round(${t1}-${t0},2))") start=$(date -d @${t0%.*} -Is)" | tee -a "$W/_work/shear_fine/runs.txt"
    grep -E "stop_reason|Resuming|Traceback|Error" "log_${app}_${job}.txt" | tail -3
    [ ${rc} -ne 0 ] && status=${rc}
done < "${RUNS_FILE}"
echo "job end $(date -Is)"
exit ${status}
