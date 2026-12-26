#!/bin/bash
# Figure 8a's `F1 (10-fold CV)` line on EMBER -- the single most expensive
# run in this repository.
#
# WHY 16 THREADS AND NOT 96. LightGBM is given num_threads=16 by
# Settings.ember_params, read off the model EMBER published. The four
# time-aware arms were all trained under that number, and LightGBM's
# `deterministic=True` only guarantees bit-exact results for a FIXED thread
# count -- the reduction order changes with the pool size. A 10-fold line
# computed at 96 threads would not be comparable with the curves it is drawn
# against. The environment variables below must agree with that 16, or the
# BLAS and OpenMP pools underneath will size themselves to the whole machine
# while LightGBM thinks it has a quarter of it.
#
# WHY NO GPU. Settings.ember_params has no `device` key, so LightGBM builds
# on CPU; CUDA_VISIBLE_DEVICES is cleared so nothing underneath quietly
# grabs the T4, which is shared.
#
# RUNTIME. Hours, not minutes -- ten fits on nine tenths of 1.5 million
# samples. Run `--probe` first and read the estimate it prints.
set -u
CS=/dis/soc/minhtq/workspace/tesseract/codespace
SCRIPT="$CS/experiments/fig08_tenfold_ember.py"
cd "$CS" || exit 1
[ -f "$SCRIPT" ] || { echo "missing: $SCRIPT" >&2; exit 1; }

export CUDA_VISIBLE_DEVICES=""
export TF_CPP_MIN_LOG_LEVEL=2
export OMP_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16 MKL_NUM_THREADS=16
export TF_NUM_INTRAOP_THREADS=16 TF_NUM_INTEROP_THREADS=2

echo "---- start $(date '+%F %T') ----"
"$CS/.venv/bin/python" -u "$SCRIPT" "$@"
rc=$?
echo "---- end rc=$rc $(date '+%F %T') ----"
exit $rc
