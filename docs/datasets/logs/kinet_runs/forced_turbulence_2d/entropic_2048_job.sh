#!/bin/bash
# The 2048^2 entropic run of the forced 2D case, its checks, its coarse graining to 1024^2 and the
# removal of the 2048^2 rollout, in one GPU job.
#
# 1. ../run_forced_job.sh unchanged (simulation, header and command records).
# 2. Only if the rollout is complete (kinet's walltime guard exits 0 when it stops early, so the
#    last saved step is checked, not the exit code): the checks that need the 2048^2 field, saved
#    as text (../check_forced.py on the fine clock, stats_compare.py on the physical clock),
#    and the run record (../collect_run.sh, which reads the rollout).
# 3. kinet's coarse graining to 1024^2 (block mean, temporal factor = save interval with
#    time_method=last, so every saved step is kept and no unsaved slot is read), then a
#    verification of the coarse file (it opens, holds one frame per saved step after step 1,
#    each frame finite, and its first frame equals the block mean of the fine one), and the
#    checks of the coarse file.
# 4. Only if all of that passed: delete the 2048^2 rollout (rollout.h5 and its hard link
#    rollout.vtkhdf) and the run's sim_checkpoints, by explicit path, listing sizes first.
# Usage: sbatch ... entropic_2048_job.sh RUN_NAME DATA_ROOT SAVE_EVERY OVERRIDES...
set -uo pipefail
name=${1:?run name}; data_root=${2:?data root}; save_every=${3:?save interval}; shift 3
P=/pscratch/sd/k/khegazy/kinet_datasets/_provenance/forced_turbulence
C=$P/entropic_comparison
BGK=/pscratch/sd/k/khegazy/kinet_datasets/forced_turbulence/homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d/7a817df3/tiers/full/rollout.h5
NU_FINE=0.00295604   # 2048^2 lattice viscosity, (tau - 1/2)/3 with tau - 1/2 = 2 x 0.00443406
TAU_FINE=0.50886812
NU_PHYS=0.00147802   # the same viscosity in 1024^2 cells and steps
bash "$P/run_forced_job.sh" "$name" "$data_root" "$@"
source "$P/env.sh"
log="$W/_work/forced_turbulence/$name/log_${SLURM_JOB_ID:-none}.txt"
h5=$(grep -o "Updated manifest for [^ ]*rollout.h5" "$log" | tail -1 | sed 's/Updated manifest for //')
[ -n "$h5" ] || { echo "no rollout recorded in $log"; exit 1; }
complete=$(python -B -c "
import sys, h5py, numpy as np
f = h5py.File(sys.argv[1], 'r'); s = f['time/time'][:]; s = s[np.isfinite(s)]
print(int(f.attrs['kinet_rollout_status'] == 'complete' and int(s[-1]) == int(f.attrs['kinet_rollout_total_pred_length'])))" "$h5")
echo "rollout $h5 complete=$complete $(date -Is)"
[ "$complete" = 1 ] || { echo "rollout incomplete: resubmit the same line to resume; nothing deleted"; exit 2; }

ok=1
python -B "$P/check_forced.py" "$h5" --alpha 2.5e-5 --nu $NU_FINE --out "$C/checks/${name}_fine" \
    --t-start 100000 --every 1 --inv-lo 6 --inv-hi 28 --dir-lo 40 --dir-hi 120 || ok=0
python -B "$C/stats_compare.py" --run "fine2048=$h5,scale=2,tau=$TAU_FINE" --run "bgk1024=$BGK" \
    --t0 50000 --t1 220000 --every 2 --nu $NU_PHYS --alpha 5e-5 --out "$C/checks/${name}_fine_stats" || ok=0
python -B "$C/stats_compare.py" --run "fine2048=$h5,scale=2,tau=$TAU_FINE" --run "bgk1024=$BGK" \
    --t0 140000 --t1 220000 --every 4 --nu $NU_PHYS --alpha 5e-5 --out "$C/checks/${name}_fine_stats_evaluated" || ok=0
bash "$P/collect_run.sh" "$name" "${SLURM_JOB_ID:-none}" "see $C/sbatch_2048.txt" || ok=0

ident=$(dirname "$(dirname "$(dirname "$h5")")")
cg="$data_root/coarse_grained_1024"
mkdir -p "$cg"
echo "coarse graining start $(date -Is)"
python -m kinet.apps.coarse_grain task=coarse_grain case=homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d \
    task.input_file="$h5" task.output_dir="$cg" task.tier_layout=flat '++task.targets_spatial=[1024,1024]' \
    task.temporal_factor=$save_every task.time_method=last distributed.is_distributed=false \
    > "$W/_work/forced_turbulence/$name/coarse_grain_${SLURM_JOB_ID:-none}.log" 2>&1 || ok=0
coarse="$cg/rollout_coarse-1024-1024.h5"
echo "coarse graining end $(date -Is)"
python -B - "$h5" "$coarse" > "$C/checks/${name}_coarse_verify.txt" <<'EOF' || ok=0
import sys, h5py, numpy as np
fine, coarse = h5py.File(sys.argv[1], "r"), h5py.File(sys.argv[2], "r")
fs = fine["time/time"][:]; saved = fs[np.isfinite(fs)]; saved = saved[saved > 1]
cs = coarse["time/time"][:]
print("fine saved steps after step 1:", saved.size, saved[0], saved[-1])
print("coarse frames:", cs.size, cs[0], cs[-1], "convective clock", coarse["time/time_convection"][0], coarse["time/time_convection"][-1])
assert cs.size == saved.size and np.array_equal(cs, saved), "coarse frames are not the saved fine steps"
bad = 0
for k in range(cs.size):
    for name in ("observables/velocity", "observables/density", "observables/vorticity"):
        bad += int((~np.isfinite(coarse[name][0, :, k])).sum())
print("non-finite values in coarse velocity, density, vorticity:", bad)
assert bad == 0
i = int(np.flatnonzero(fs == cs[0])[0])
u = fine["observables/velocity"][0, :, i]
bm = u.reshape(2, u.shape[-2] // 2, 2, u.shape[-1] // 2, 2).mean(axis=(2, 4))
err = float(np.abs(coarse["observables/velocity"][0, :, 0] - bm).max())
print("max |coarse frame 0 - block mean of fine|:", err)
assert err < 1e-12
print("VERIFIED")
EOF
cat "$C/checks/${name}_coarse_verify.txt"
python -B "$P/check_forced.py" "$coarse" --alpha 2.5e-5 --nu 0.00073901 --out "$C/checks/${name}_coarse1024" \
    --t-start 100000 --every 1 --inv-lo 6 --inv-hi 28 --dir-lo 40 --dir-hi 120 || ok=0
grep -q VERIFIED "$C/checks/${name}_coarse_verify.txt" || ok=0

if [ "$ok" = 1 ]; then
    echo "deleting the 2048^2 raw output of $name:"
    ls -la "$ident/tiers/full/rollout.h5" "$ident/tiers/full/rollout.vtkhdf" 2>&1
    [ -d "$ident/sim_checkpoints" ] && ls -la "$ident/sim_checkpoints"
    rm -f "$ident/tiers/full/rollout.h5" "$ident/tiers/full/rollout.vtkhdf"
    [ -d "$ident/sim_checkpoints" ] && rm -rf "$ident/sim_checkpoints"
    echo "deleted $(date -Is)"
else
    echo "a check, the record or the coarse graining failed: the 2048^2 rollout is kept"
fi
echo "job end $(date -Is)"
