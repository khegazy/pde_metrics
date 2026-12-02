#!/bin/bash
# Written to run as a Slurm job (a GPU node's CPU cores; the GPU unused) or by hand.
# Stage the OpenFOAM candidate files of the Re 2.5e4 realisations from their 512^2 rollouts: the
# conversion half of run_job.sh with CONVERT=1, into a staging folder in the candidates' layout instead
# of CFS. kinet's coarse graining writes every one of the 10000 time slots densely (NaN where nothing
# was saved) and recomputes vorticity on all of them, about 21 GB and too slow for a login node.
# Usage: sbatch --account=m4790 --constraint=gpu --qos=debug --nodes=1 --gpus-per-node=1 --time=00:30:00 \
#   --output=<log> stage_candidates.sh STAGE KEY [KEY ...]
# For each key:
#   1. kinet's coarse graining to 256^2, block mean, temporal_factor 1 (every written time and the
#      step-of-the-256^2-grid clock kept), into OUT/Re-25k/grid512/KEY/tier256/;
#   2. fmeval.data.convert_kinet keeping frames 0, 50, ..., 1000 (--every 5), the frames every kinet
#      candidate file holds, into STAGE/KEY/openfoam.h5;
#   3. roundtrip_check.py of that file against the OpenFOAM case it came from.
set -uo pipefail
HERE=/pscratch/sd/k/khegazy/kinet_datasets/_provenance/openfoam_isotropic/kinet_runs/openfoam_isotropic
source "$HERE/env.sh"
STAGE=$1
shift
OUT=$W/openfoam_isotropic/Re-25k/grid512
wd=$W/_work/openfoam_isotropic/stage_$(date +%Y%m%d_%H%M%S)
mkdir -p "$wd" "$STAGE"
status=0
for key in "$@"; do
    run=$OUT/$key
    t0=$(date +%s)
    mkdir -p "$wd/cg_$key" && (cd "$wd/cg_$key" && python -m kinet.apps.coarse_grain \
        case=homogeneous_isotropic_turbulence/Re-50k_Ma-1en1 task=coarse_grain \
        "++task.targets_spatial=[256,256]" "++task.input_file=$run/rollout.h5" ++task.tier_layout=flat \
        "++task.output_dir=$run/tier256" ++task.scheduler=threads ++task.temporal_factor=1 \
        "++case.discretization.spatial.grid=[512,512]" ++case.discretization.temporal.grid=10000 \
        ++case.physics.parameters.reynolds=25000.0 ++launch.device=cpu "++paths.data_root=$run/_cg_root" \
        > log.txt 2>&1)
    rc=$?; t1=$(date +%s)
    echo "$key coarse_grain rc=$rc wall_s=$((t1 - t0))"
    if [ $rc -ne 0 ]; then status=$rc; continue; fi
    "$FM_PY" -B -m fmeval.data.convert_kinet "$run/tier256/rollout_coarse-256-256.h5" "$STAGE/$key/openfoam.h5" \
        --every 5 > "$wd/convert_$key.txt" 2>&1 \
        && python "$HERE/roundtrip_check.py" "$OUT/cases/$key" "$STAGE/$key/openfoam.h5" > "$wd/roundtrip_$key.txt" 2>&1
    rc=$?; t2=$(date +%s)
    echo "$key convert+roundtrip rc=$rc wall_s=$((t2 - t1)) bytes=$(stat -c %s "$STAGE/$key/openfoam.h5" 2>/dev/null) $(tail -n 1 "$wd/roundtrip_$key.txt")"
    [ $rc -ne 0 ] && status=$rc
done
echo "working folder $wd"
exit $status
