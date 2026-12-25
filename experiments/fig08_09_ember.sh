#!/bin/sh
# Launcher for the EMBER case study (Figures 8a, 9a).
#
# LightGBM reads its thread count from `num_threads` in the parameter dict,
# but numpy and OpenBLAS still read theirs from the environment at import,
# and this run materialises a 14 GB matrix out of a memmap. The machine is
# shared, so both are pinned here rather than left at the 96-core default.
#
# TF_* are pinned although nothing here imports TensorFlow: the rule in
# tests/test_script_conventions.py is "pin every pool or none", and a
# launcher that pins a subset is the bug that rule exists for (Error 4).
set -u
CS=/dis/soc/minhtq/workspace/tesseract/codespace
SCRIPT="$CS/experiments/fig08_09_ember.py"
cd "$CS" || exit 1
[ -f "$SCRIPT" ] || { echo "missing: $SCRIPT" >&2; exit 1; }

export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16 MKL_NUM_THREADS=16
export TF_NUM_INTRAOP_THREADS=16 TF_NUM_INTEROP_THREADS=2

echo "---- start $(date '+%F %T') | 16 threads, CPU only ----"
"$CS/.venv/bin/python" -u "$SCRIPT" "$@"
rc=$?
echo "---- end rc=$rc $(date '+%F %T') ----"
exit $rc
