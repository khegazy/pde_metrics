#!/bin/bash
# The full 220 000-step entropic-BGK run of the forced 2D case, then its checks, in one GPU job.
#
# Runs ../run_forced_job.sh unchanged (the simulation, its header and command records), then, on
# the same node, the check the BGK dataset run received (../check_forced.py with the arguments
# of checks/final_220000.txt) and compare_runs.py against the BGK dataset rollout. The checks
# read the 22 GB rollout, which is why they run here and not on a login node.
# Usage: sbatch ... entropic_full_job.sh RUN_NAME DATA_ROOT OVERRIDES...
set -uo pipefail
name=${1:?run name}; data_root=${2:?data root}
P=/pscratch/sd/k/khegazy/kinet_datasets/_provenance/forced_turbulence
C=$P/entropic_comparison
BGK=/pscratch/sd/k/khegazy/kinet_datasets/forced_turbulence/homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d/7a817df3/tiers/full/rollout.h5
NU=0.00147802
bash "$P/run_forced_job.sh" "$@"
rc=$?
source "$P/env.sh"
log="$W/_work/forced_turbulence/$name/log_${SLURM_JOB_ID:-none}.txt"
h5=$(grep -o "Updated manifest for [^ ]*rollout.h5" "$log" | tail -1 | sed 's/Updated manifest for //')
if [ -z "$h5" ]; then echo "no rollout recorded in $log"; exit 1; fi
echo "checks on $h5 start $(date -Is)"
python -B "$P/check_forced.py" "$h5" --alpha 5e-5 --nu $NU --out "$C/checks/$name" \
    --t-start 50000 --every 2 --inv-lo 6 --inv-hi 28 --dir-lo 40 --dir-hi 120
python -B "$C/compare_runs.py" --ref "$BGK" --run "entropic=$h5" --nu $NU \
    --out "$C/checks/${name}_vs_bgk_final_220000" --t-start 50000 --every 2
echo "checks end $(date -Is)"
exit $rc
