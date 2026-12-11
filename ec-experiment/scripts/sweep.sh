#!/usr/bin/env bash
# Runs the arms of the EC experiment one after the other: RUNS runs of each arm, interleaved so that a
# drift of the machine over the hours of the sweep does not land on one arm.
#
#   sweep.sh [arm ...]            (default: A B32 C D)
#
# Environment: RUNS (default 3), FIRST (number of the first run, default 1), and everything run.sh reads.
# A run that fails is tried once more, then skipped.
set -uo pipefail

# The script runs from a function, so that bash reads all of it first: editing the file during a run is then harmless.
main() {

HERE=$(cd "$(dirname "$0")" && pwd)
RUNS=${RUNS:-3}
FIRST=${FIRST:-1}
if [ "$#" -gt 0 ]; then ARMS=("$@"); else ARMS=(A B32 C D); fi

for run in $(seq "$FIRST" $((FIRST + RUNS - 1))); do
  for arm in "${ARMS[@]}"; do
    for attempt in 1 2; do
      echo "[$(date -u +%FT%TZ)] sweep: arm $arm run $run (attempt $attempt)"
      if "$HERE/run.sh" "$arm" "run$run"; then
        break
      fi
      echo "[$(date -u +%FT%TZ)] sweep: arm $arm run $run failed"
    done
  done
done
echo "[$(date -u +%FT%TZ)] sweep: done"
}

main "$@"; exit
