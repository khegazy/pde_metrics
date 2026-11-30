#!/bin/bash
# Rerun isotropic realisations on a fine grid and store them on the 256^2 grid, one realisation at a
# time, in one Slurm job: the Re 5e4 tool chain of kinet_runs/README.md ("Decaying isotropic
# turbulence"), with candidates_driver.py in place of the seeded simulate app so that each run starts
# from its realisation's stored step-0 fields.
#
# For each key: simulate on grid N, every N/256 steps (candidates_driver.py, kind gridN); coarse-grain
# to 256^2 with kinet's block mean, temporal factor N/256, time_method last (kinet.apps.coarse_grain);
# keep coarse steps 1, 10, ..., 10000 (thin_every10.py); keep the step-0 fields on grid N; convert to
# the flat layout (fmeval.data.convert_kinet); check the converted file; then delete the grid-N rollout
# (Kareem, 2026-11-27: fine-grid output is deleted once downsampled; the archived configuration
# regenerates it). A key whose converted file already exists is skipped. The GPU simulates the next
# key while the CPU post-processes earlier ones in the background; at most MAXPOST (default 2) are
# post-processed at once, so at most MAXPOST + 1 grid-N rollouts exist at a time. The simulation
# leaves out kinet's vorticity, which the coarse graining recomputes from the coarse velocity. A key
# whose complete grid-N rollout is already in OUT (its job ended while post-processing it) is
# post-processed without simulating it again; its partial coarse output is removed first. The coarse
# graining reads whole frames (task.chunks): kinet writes one frame per HDF5 chunk, and its default
# dask chunks of 256 cells would read each chunk once per 256 x 256 block.
#
# Usage: sbatch --account=m4790 --constraint=gpu --qos=regular --nodes=1 --ntasks=1 \
#   --cpus-per-task=32 --gpus-per-node=1 --time=HH:MM:SS --export=ALL,P=<folder>,ENV_SH=<env.sh> \
#   run_realisations_job.sh RE GRID OUT DEST STEP0 KEY [KEY ...]
#   RE: 12p5k, 25k or 50k; GRID: 512 or 1024; OUT: scratch root of the raw runs; DEST: CFS folder of the
#   converted files; STEP0: CFS folder of the grid-N step-0 fields. FM_ROOT (default the main checkout)
#   is the metrics repository whose fmeval converts and checks.
set -uo pipefail
RE=$1 GRID=$2 OUT=$3 DEST=$4 STEP0=$5
shift 5
P=${P:?P must name the folder holding candidates_driver.py}
source "${ENV_SH:?ENV_SH must name the environment script}"
FM_PY=/global/u2/k/khegazy/projects/metrics/fluid_metrics/.venv/bin/python
FM_ROOT=${FM_ROOT:-/global/u2/k/khegazy/projects/metrics/fluid_metrics}
MAXPOST=${MAXPOST:-2}
FACTOR=$((GRID / 256))
REYNOLDS=$(python -c "import sys; sys.path.insert(0, '$P'); from candidates_driver import REFERENCES; print(REFERENCES['$RE'][0])" 2>/dev/null | tail -1)
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-32}" OMP_PLACES=threads OMP_PROC_BIND=spread
wd=$W/_work/$(basename "$P")/job_${SLURM_JOB_ID}
mkdir -p "$wd" "$DEST" "$STEP0" && cd "$wd" || exit 1
echo "job ${SLURM_JOB_ID} on $(hostname) start $(date -Is) Re ${RE} (${REYNOLDS}) grid ${GRID}"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
echo "kinet $(git -C "$KINET_PROJECT" rev-parse HEAD) dirty=$(git -C "$KINET_PROJECT" status --short | wc -l)"
post() {  # coarse-grain, thin, keep step 0, convert, check, delete the grid-N rollout of key $1
    local key=$1 run=$OUT/Re-$RE/grid$GRID/$1 rc t1 t2 t3 t4 tier fine_bytes
    t1=$(date +%s)
    mkdir -p "cg_$key" && (cd "cg_$key" && python -m kinet.apps.coarse_grain \
        case=homogeneous_isotropic_turbulence/Re-50k_Ma-1en1 task=coarse_grain \
        "++task.targets_spatial=[256,256]" "++task.input_file=$run/rollout.h5" ++task.tier_layout=flat \
        "++task.output_dir=$run/tier256" ++task.scheduler=threads "++task.chunks={X0:$GRID,X1:$GRID}" \
        "++case.discretization.spatial.grid=[$GRID,$GRID]" "++case.discretization.temporal.grid=$((10000 * FACTOR))" \
        "++case.physics.parameters.reynolds=$REYNOLDS" ++launch.device=cpu "++paths.data_root=$run/_cg_root" \
        > log.txt 2>&1)
    rc=$?; t2=$(date +%s)
    echo "$key coarse_grain rc=$rc wall_s=$((t2 - t1))"
    [ $rc -ne 0 ] && return $rc
    tier=$run/tier256/rollout_coarse-256-256.h5
    python -B "$P/thin_every10.py" "$tier" > "thin_$key.txt" 2>&1
    rc=$?; t3=$(date +%s)
    echo "$key thin rc=$rc wall_s=$((t3 - t2))"
    [ $rc -ne 0 ] && return $rc
    python -B -c "import h5py, sys
with h5py.File(sys.argv[1], 'r') as s, h5py.File(sys.argv[2], 'w-') as d:
    d.attrs.update(s.attrs)
    s.copy('initial_conditions', d)" "$run/rollout.h5" "$STEP0/$key.h5"
    rc=$?
    echo "$key step0 rc=$rc bytes=$(stat -c %s "$STEP0/$key.h5" 2>/dev/null)"
    [ $rc -ne 0 ] && return $rc
    PYTHONPATH=$FM_ROOT "$FM_PY" -B -m fmeval.data.convert_kinet "$tier" "$DEST/$key.h5" > "convert_$key.txt" 2>&1
    rc=$?
    PYTHONPATH=$FM_ROOT "$FM_PY" -B -c "import sys, numpy as np
from fmeval.data.kinet_raw import KinetRawTrajectory
import h5py
with h5py.File(sys.argv[1], 'r') as f:
    n = f['time'].shape[0]
    bad = [name for name in ('density', 'velocity', 'vorticity')
           if not all(np.isfinite(f[name][:, :, i]).all() for i in range(n))]
    steps = f['time_index'][:]
KinetRawTrajectory(sys.argv[1]).close()
ok = n == 1001 and not bad and np.array_equal(steps, np.arange(0, 10001, 10))
print(f'frames {n} nonfinite {bad} steps_ok {np.array_equal(steps, np.arange(0, 10001, 10))} ok {ok}')
sys.exit(0 if ok else 4)" "$DEST/$key.h5" >> "convert_$key.txt" 2>&1
    rc=$((rc + $?)); t4=$(date +%s)
    echo "$key convert+check rc=$rc wall_s=$((t4 - t3)) $(tail -1 "convert_$key.txt")"
    [ $rc -ne 0 ] && return $rc
    fine_bytes=$(stat -c %s "$run/rollout.h5")
    rm -f "$run/rollout.h5" "$run/rollout.vtkhdf"
    echo "$key deleted $run/rollout.h5 (and its hard link rollout.vtkhdf) bytes=$fine_bytes; kept $tier"
}

status=0
for key in "$@"; do
    if [ -e "$DEST/$key.h5" ]; then echo "$key: $DEST/$key.h5 exists, skipped"; continue; fi
    while [ "$(jobs -rp | wc -l)" -ge "$MAXPOST" ]; do wait -n; done
    if python -c "import json, sys; r = json.load(open(sys.argv[1]))['runs'].get(sys.argv[2], {})
sys.exit(0 if r.get('reached_last_step') else 1)" "$OUT/Re-$RE/grid$GRID/summary.json" "$key" 2>/dev/null \
            && [ -e "$OUT/Re-$RE/grid$GRID/$key/rollout.h5" ]; then
        echo "$key: complete grid-$GRID rollout found (a job that ended before post-processing it), not resimulated"
        rm -rf "$OUT/Re-$RE/grid$GRID/$key/tier256" "cg_$key" "$STEP0/$key.h5" "$DEST/$key.h5.partial"
        (post "$key"; echo $? > "post_$key.rc") &
        continue
    fi
    t0=$(date +%s)
    python -u -B "$P/candidates_driver.py" --re "$RE" --kinds "grid$GRID" --keys "$key" \
        --save-every "$FACTOR" --no-vorticity --out "$OUT" --force > "sim_$key.txt" 2>&1
    rc=$?; t1=$(date +%s)
    echo "$key simulate rc=$rc wall_s=$((t1 - t0))"
    if [ $rc -ne 0 ]; then status=$rc; continue; fi
    (post "$key"; echo $? > "post_$key.rc") &
done
wait
for f in post_*.rc; do [ -e "$f" ] && [ "$(cat "$f")" != 0 ] && status=$(cat "$f"); done
echo "job end $(date -Is)"
exit ${status}
