#!/bin/bash
# Run ensemble_driver.py once per line of ARGS_FILE in one Slurm job, from a working directory on
# scratch (the shear-layer ensemble rerun on a fine grid, 2026-11-27). As run_ensemble_job.sh of
# BUILD_ORDER step 21, with the environment of env.sh beside this file (kinet origin/main worktree).
# Usage: sbatch --account=m4790 --constraint=gpu --qos=<debug|regular> --nodes=1 --ntasks=1 \
#   --cpus-per-task=32 --gpus-per-node=1 --time=<limit> run_ensemble_job.sh ARGS_FILE
set -uo pipefail
ARGS_FILE=${1:?args file required}
P=/pscratch/sd/k/khegazy/kinet_datasets/_provenance/shear_fine
source "$P/env.sh"
nplace="${SLURM_CPUS_PER_TASK:-32}"
export OMP_NUM_THREADS="${nplace}" OMP_PLACES=threads OMP_PROC_BIND=spread
wd=$W/_work/shear_fine/ensemble/job_${SLURM_JOB_ID}
mkdir -p "$wd" && cd "$wd" || exit 1
{
echo "job ${SLURM_JOB_ID} on $(hostname) start $(date -Is)"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
echo "kinet worktree $KINET_WORKTREE commit $(git -C "$KINET_WORKTREE" rev-parse HEAD)"
echo "kinet worktree status (empty means clean):"; git -C "$KINET_WORKTREE" status --short
python -B -c "import torch, h5py, numpy; print('torch', torch.__version__, 'cuda', torch.version.cuda, 'h5py', h5py.__version__, 'numpy', numpy.__version__)"
} 2>&1 | tee header.txt
status=0; i=0
while read -r line; do
    [ -z "${line}" ] && continue
    [[ "${line}" == \#* ]] && continue
    i=$((i + 1))
    # shellcheck disable=SC2086
    cmd=(python -u -B "$P/ensemble_driver.py" ${line})
    printf '%q ' "${cmd[@]}" > "command_${i}.txt"; echo >> "command_${i}.txt"
    t0=$(date +%s.%N)
    "${cmd[@]}" > "log_${i}.txt" 2>&1
    rc=$?
    t1=$(date +%s.%N)
    echo "invocation ${i} rc=${rc} wall_s=$(python -c "print(round(${t1}-${t0},2))") args: ${line}" | tee -a "$wd/invocations.txt"
    [ ${rc} -ne 0 ] && status=${rc}
done < "${ARGS_FILE}"
echo "job end $(date -Is)"
exit ${status}
