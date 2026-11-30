#!/bin/bash
# Run kinet apps in up to four parallel lanes on one GPU node, one GPU per lane.
#
# The launch script of the 1000 x 600 cylinder rerun (supersonic_cylinder_fine/_work/run_job.sh)
# with one change: each line names a lane 0-3, the lanes run at once, each on its own GPU
# (CUDA_VISIBLE_DEVICES) with its own compile cache in the node's /tmp, and the lines of one lane
# run in order.
#
# Usage: sbatch <flags> run_lanes.sh RUNS_FILE
#   RUNS_FILE: one run per line, "<lane> <run name> <app> <hydra overrides...>", app = simulate or
#   coarse_grain; '#' starts a comment line.
# Submitted with: --account=m4790 --constraint=gpu --qos=debug --nodes=1 --ntasks=1
#   --cpus-per-task=128 --gpus-per-node=4 --time=...
set -uo pipefail
RUNS_FILE=$(realpath "${1:?runs file required}")
source /pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock/_work/env.sh
export OMP_NUM_THREADS=16 OMP_PLACES=threads OMP_PROC_BIND=spread
export MKL_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16 NUMEXPR_NUM_THREADS=16

echo "job ${SLURM_JOB_ID} on $(hostname) start $(date -Is)"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
echo "kinet $(git -C "$KINET_PROJECT" rev-parse HEAD) dirty=$(git -C "$KINET_PROJECT" status --short | wc -l)"
python -c "import torch; print('torch', torch.__version__, 'cuda', torch.version.cuda)"

run_lane() {
    local lane=$1
    set -f  # no globbing of overrides such as [1000,600]
    while read -r l name app overrides; do
        [ -z "${l}" ] && continue
        [[ "${l}" == \#* ]] && continue
        [ "${l}" != "${lane}" ] && continue
        rundir="$W/_work/${name}"
        mkdir -p "${rundir}"
        cd "${rundir}" || return 1
        # shellcheck disable=SC2086
        cmd=(python -m kinet.apps.${app} task=${app} ${overrides} distributed.is_distributed=false)
        [ "${app}" = simulate ] && cmd+=(distributed.is_slurm=true)
        printf '%q ' "${cmd[@]}" > command.txt; echo >> command.txt
        t0=$(date +%s.%N)
        # Node-local compile caches, one per lane: four processes (and other jobs) sharing one
        # inductor/triton cache on Lustre blocked on its file locks for over ten minutes.
        CUDA_VISIBLE_DEVICES=${lane} TORCHINDUCTOR_CACHE_DIR=/tmp/kinet_cache_${SLURM_JOB_ID}_${lane}/inductor \
            TRITON_CACHE_DIR=/tmp/kinet_cache_${SLURM_JOB_ID}_${lane}/triton "${cmd[@]}" > log.txt 2>&1
        rc=$?
        t1=$(date +%s.%N)
        echo "${name} ${app} lane=${lane} rc=${rc} wall_s=$(python -c "print(round(${t1}-${t0},2))") start=${t0} end=${t1}" | tee -a "$W/_work/job_${SLURM_JOB_ID}_runs.txt"
    done < "${RUNS_FILE}"
}
for lane in 0 1 2 3; do run_lane ${lane} & done
wait
echo "job end $(date -Is)"
