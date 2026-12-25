#!/bin/sh
# Launcher for the EMBER preparation pass.
#
# It exists for the same reason `fig2c_cpu16.sh` does (Error 4): the thread
# pools are read once, at import, so they cannot be set from inside the
# Python script they govern. Here the parallelism is 16 WORKER PROCESSES, so
# every per-process pool must be pinned to 1 — otherwise each of the 16
# workers opens its own BLAS pool sized to all 96 cores.
#
# TF_* are pinned too although nothing here imports TensorFlow: the rule
# enforced by tests/test_script_conventions.py is "pin every pool or none",
# and a launcher that pins a subset is exactly the bug that rule exists for.
set -u
CS=/dis/soc/minhtq/workspace/tesseract/codespace
SCRIPT="$CS/experiments/ember_prepare.py"
cd "$CS" || exit 1
[ -f "$SCRIPT" ] || { echo "missing: $SCRIPT" >&2; exit 1; }

export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export TF_NUM_INTRAOP_THREADS=1 TF_NUM_INTEROP_THREADS=1

echo "---- start $(date '+%F %T') | 16 workers x 1 thread ----"
"$CS/.venv/bin/python" -u "$SCRIPT" --workers 16 "$@"
rc=$?
echo "---- end rc=$rc $(date '+%F %T') ----"
exit $rc
