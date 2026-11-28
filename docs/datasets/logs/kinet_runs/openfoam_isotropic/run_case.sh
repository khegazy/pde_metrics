#!/bin/bash
# Build, initialise and run one OpenFOAM rerun of an isotropic realisation, then write its kinet
# grouped rollout. A case that already exists is continued from its last written time (pisoFoam's
# startFrom latestTime), so a job cut off by its time limit is resumed by running this again.
# Usage: bash run_case.sh STEP0 CASE ROLLOUT KIND REYNOLDS CELLS DELTAT WRITE_EVERY END NP [setup options]
#   STEP0     the realisation's 512^2 step-0 file (sys_Re-<Re>_Ma-1en1_sim512_step0/<key>.h5)
#   CASE      the OpenFOAM case folder to create or continue
#   ROLLOUT   the grouped rollout to write when the run reaches END ("-": do not write one)
#   KIND      the kind recorded in the rollout and its summary.json (e.g. grid512)
#   DELTAT, WRITE_EVERY, END   in solver steps of the 256^2 grid (frame F is step 10 F)
#   NP        MPI ranks (the image's mpirun on one node, decomposed n x n); 1 runs serially
# CHUNK (environment, optional): advance at most this many steps of the 256^2 grid in this call, so
# that a run longer than a debug job ends each job cleanly at a written time (endTime is set to the
# smaller of END and the last written time plus CHUNK); the rollout is written once END is reached.
# Python runs in kinet's environment (env.sh); OpenFOAM in the Shifter image $OF_IMAGE.
set -euo pipefail
STEP0=$1 CASE=$2 ROLLOUT=$3 KIND=$4 REYNOLDS=$5 CELLS=$6 DELTAT=$7 WRITE_EVERY=$8 END=$9 NP=${10}
shift 10
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
of() { shifter --image="$OF_IMAGE" bash -c "$OF_ENV; cd $CASE && $1"; }
if [ ! -e "$CASE/case_parameters.json" ]; then
    mkdir -p "$(dirname "$CASE")"
    python "$HERE/foam_case.py" setup "$STEP0" "$CASE" --reynolds "$REYNOLDS" --cells "$CELLS" \
        --deltat "$DELTAT" --write-every "$WRITE_EVERY" --end "$END" "$@"
    of "blockMesh > log.blockMesh 2>&1 && checkMesh > log.checkMesh 2>&1 && postProcess -func writeCellCentres -time 0 > log.writeCellCentres 2>&1"
    python "$HERE/foam_case.py" initial "$STEP0" "$CASE"
    if [ "$NP" -gt 1 ]; then
        n=$(python -c "import math; n = math.isqrt($NP); assert n * n == $NP, 'NP must be a square'; print(n)")
        printf 'FoamFile { version 2.0; format ascii; class dictionary; object decomposeParDict; }\nnumberOfSubdomains %s;\nmethod simple;\ncoeffs { n (%s %s 1); }\n' "$NP" "$n" "$n" > "$CASE/system/decomposeParDict"
        of "decomposePar > log.decomposePar 2>&1"
        python "$HERE/foam_case.py" coupled "$CASE"
    fi
fi
if [ -n "${CHUNK:-}" ]; then
    latest=$(ls "$CASE/$([ "$NP" -gt 1 ] && echo processor0)" | grep -E '^[0-9.]+$' | sort -g | tail -1)
    stop=$(python -c "print(min($END, round($latest + $CHUNK)))")
    of "foamDictionary -entry endTime -set $stop system/controlDict > /dev/null"
    echo "chunk: from $latest to $stop of $END"
fi
app=$(of "foamDictionary -entry application -value system/controlDict")
start=$(date +%s.%N)
if [ "$NP" -gt 1 ]; then
    of "mpirun -np $NP --bind-to core $app -parallel >> log.pisoFoam 2>&1"
    # Only U is reconstructed: the rollout reads nothing else, and a restart reads the processor
    # folders. A reconstruction cut off by a job's time limit leaves its newest time folder partial,
    # and -newTimes would skip it; the processor folders still hold that time, so it is written again.
    last=$(ls "$CASE" | grep -E '^[0-9.]+$' | grep -vx 0 | sort -g | tail -1 || true)
    if [ -n "$last" ]; then rm -rf "${CASE:?}/$last"; fi
    of "reconstructPar -newTimes -fields '(U)' >> log.reconstructPar 2>&1"
else
    of "$app >> log.pisoFoam 2>&1"
fi
end=$(date +%s.%N)
echo "$app np $NP wall_s $(python -c "print(round($end - $start, 1))") $(date -Is)" | tee -a "$CASE/wall_time.txt"
if [ "$ROLLOUT" != "-" ] && [ "$(of "foamDictionary -entry endTime -value system/controlDict")" = "$END" ]; then
    python "$HERE/foam_case.py" rollout "$STEP0" "$CASE" "$ROLLOUT" --kind "$KIND"
fi
