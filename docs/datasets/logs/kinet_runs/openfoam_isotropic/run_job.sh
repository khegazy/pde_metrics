#!/bin/bash
#SBATCH --account=m4790
#SBATCH --constraint=gpu
#SBATCH --nodes=1
#SBATCH --gpus-per-node=1
#SBATCH --ntasks-per-node=64
#SBATCH --cpus-per-task=2
#SBATCH --job-name=of_hit
#SBATCH --output=/pscratch/sd/k/khegazy/kinet_datasets/openfoam_isotropic/logs/slurm-%j.out
# OpenFOAM reruns of isotropic realisations, one after another on one node's 64 CPU cores (OpenFOAM is
# CPU-only; the GPU node is the allocation the account has, and its GPU is idle). For each key:
#   1. run_case.sh: the case on CELLS^2 from the realisation's 512^2 step-0 velocity, to step END of
#      the 256^2 grid (default 10000, frame 1000; a convergence run on a finer grid may stop at 5500,
#      frame 550, the last evaluated frame), U, p and phi written every 100 steps (every 10th frame), then the
#      kinet grouped rollout OUT/Re-RE/KIND/KEY/rollout.h5 and its OUT/Re-RE/KIND/summary.json;
#   2. with CONVERT=1 only: kinet's coarse graining to 256^2 (block mean, temporal_factor 1, so every
#      written time and its step-of-the-256^2-grid clock are kept), fmeval.data.convert_kinet keeping
#      frames 0, 50, ..., 1000 (--every 5) into DEST/KEY/openfoam.h5, a new file on CFS, and
#      roundtrip_check.py of that file against the case.
# A case that exists is continued from its last written time, so a job cut off by its limit is resumed
# by submitting it again. The fine output is deleted afterwards, by hand, once its checks are saved.
# Usage: sbatch --qos=regular --time=HH:MM:SS --export=ALL,RE=25k,KIND=grid512,CELLS=512,DELTAT=0.625,NP=64,CONVERT=1[,OPTS=--p-reltol 0][,END=5500][,CHUNK=700] \
#   run_job.sh KEY [KEY ...]
# OPTS are passed to foam_case.py setup; CHUNK (run_case.sh) splits a run longer than one job.
set -uo pipefail
HERE=/pscratch/sd/k/khegazy/kinet_datasets/_provenance/openfoam_isotropic/kinet_runs/openfoam_isotropic
source "$HERE/env.sh"
DATA=/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids
OUT=$W/openfoam_isotropic
DEST=$DATA/sys_Re-${RE}_Ma-1en1_sim512_candidates
REYNOLDS=$(python -c "import sys; sys.path.insert(0, '$HERE/../isotropic_candidates'); from candidates_driver import REFERENCES; print(REFERENCES['$RE'][0])" 2>/dev/null | tail -1)
wd=$W/_work/openfoam_isotropic/job_${SLURM_JOB_ID}
mkdir -p "$wd" && cd "$wd" || exit 1
echo "job ${SLURM_JOB_ID} on $(hostname) start $(date -Is) Re ${RE} (${REYNOLDS}) kind ${KIND} cells ${CELLS} deltaT ${DELTAT} np ${NP} end ${END:-10000} convert ${CONVERT} opts '${OPTS:-}'"
status=0
for key in "$@"; do
    run=$OUT/Re-$RE/$KIND/$key
    t0=$(date +%s)
    # shellcheck disable=SC2086
    bash "$HERE/run_case.sh" "$DATA/sys_Re-${RE}_Ma-1en1_sim512_step0/$key.h5" "$OUT/Re-$RE/$KIND/cases/$key" \
        "$run/rollout.h5" "$KIND" "$REYNOLDS" "$CELLS" "$DELTAT" 100 "${END:-10000}" "$NP" ${OPTS:-} < /dev/null > "case_$key.txt" 2>&1
    rc=$?; t1=$(date +%s)
    echo "$key run+rollout rc=$rc wall_s=$((t1 - t0)) $(grep -E 'Foam np [0-9]+ wall_s' "case_$key.txt" | tail -1)"
    if [ $rc -ne 0 ]; then status=$rc; continue; fi
    [ "$CONVERT" = 1 ] || continue
    mkdir -p "cg_$key" && (cd "cg_$key" && python -m kinet.apps.coarse_grain \
        case=homogeneous_isotropic_turbulence/Re-50k_Ma-1en1 task=coarse_grain \
        "++task.targets_spatial=[256,256]" "++task.input_file=$run/rollout.h5" ++task.tier_layout=flat \
        "++task.output_dir=$run/tier256" ++task.scheduler=threads ++task.temporal_factor=1 \
        "++case.discretization.spatial.grid=[$CELLS,$CELLS]" ++case.discretization.temporal.grid=10000 \
        "++case.physics.parameters.reynolds=$REYNOLDS" ++launch.device=cpu "++paths.data_root=$run/_cg_root" \
        > log.txt 2>&1)
    rc=$?; t2=$(date +%s)
    echo "$key coarse_grain rc=$rc wall_s=$((t2 - t1))"
    if [ $rc -ne 0 ]; then status=$rc; continue; fi
    "$FM_PY" -B -m fmeval.data.convert_kinet "$run/tier256/rollout_coarse-256-256.h5" "$DEST/$key/openfoam.h5" --every 5 \
        > "convert_$key.txt" 2>&1 && python "$HERE/roundtrip_check.py" "$OUT/Re-$RE/$KIND/cases/$key" "$DEST/$key/openfoam.h5" \
        > "roundtrip_$key.txt" 2>&1
    rc=$?; t3=$(date +%s)
    echo "$key convert+roundtrip rc=$rc wall_s=$((t3 - t2)) bytes=$(stat -c %s "$DEST/$key/openfoam.h5" 2>/dev/null) $(tail -1 "roundtrip_$key.txt")"
    [ $rc -ne 0 ] && status=$rc
done
echo "job end $(date -Is)"
exit ${status}
