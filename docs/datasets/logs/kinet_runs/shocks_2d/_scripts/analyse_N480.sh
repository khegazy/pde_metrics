#!/bin/bash
# The checks of the 1920 x 480 run (kinet's .venv): check_dmr.py on the native field and on its
# 480 x 120 coarse-grained tier, the comparisons with the coarser runs at matching times, the
# dip locations, then the thinned summaries. Outputs as text under the provenance checks folder.
set -euo pipefail
W=/pscratch/sd/k/khegazy/kinet_datasets
WS=$W/_work/shocks_2d/dmr_fine
source $WS/env.sh
P=$W/_provenance/shocks_2d/dmr_fine/checks
I=$W/shocks_2d/double_mach_reflection/double_mach_reflection/default/3de3ca96/tiers
OLD=$W/shocks_2d/double_mach_reflection/double_mach_reflection/default/a90f3f06/tiers/full/rollout.h5
D=/global/cfs/cdirs/m4790/Data/kinet/double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2
R=/global/u2/k/khegazy/projects/metrics/fluid_metrics/docs/datasets/logs/kinet_runs/shocks_2d
python -B $R/_scripts/check_dmr.py $I/480-120/rollout.h5 > $P/check_dmr_N480_cg480x120.txt 2>&1 &
python -B $R/_scripts/check_dmr.py $I/full/rollout.h5 > $P/check_dmr_N480_full1920x480.txt 2>&1 &
python -B $WS/compare_dmr.py $OLD $I/480-120/rollout.h5 > $P/compare_N120_vs_N480cg_480x120.txt 2>&1 &
python -B $WS/compare_dmr.py $D/N240_coarse-480-120.h5 $I/480-120/rollout.h5 > $P/compare_N240cg_vs_N480cg_480x120.txt 2>&1 &
python -B $WS/compare_dmr.py $I/full/rollout.h5 > $P/diagnostics_N480_full1920x480.txt 2>&1 &
python -B $WS/dip_locations.py $I/full/rollout.h5 > $P/dip_locations_N480_full1920x480.txt 2>&1 &
wait
echo analyses done
