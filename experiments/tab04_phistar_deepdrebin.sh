#!/bin/bash
# Table 4, the phi = phi*_F1 column for DeepDrebin -- the last 12 traceability cells
# that are neither blocked by the paper nor by missing data.
#
# WHY A LAUNCHER AND NOT A BARE COMMAND
# -------------------------------------
# `probe_thread_sensitivity.py` measured AUT(F1,48m) moving by 0.0120 across
# thread counts for DeepDrebin -- ten times Drebin's 0.0012, and larger than
# the CPU/GPU device gap (0.0037-0.0083). The thread counts are therefore part
# of the experiment's configuration, exactly like the seed, and a run started
# with different numbers answers a different question. Writing them in a shell
# history instead of a file is how the Figure 2c re-run lost nine hours.
#
# WHY CPU AND 16 THREADS
# ----------------------
# This matches `fig2c_cpu16.sh` and the stored `exp01-deepdrebin-full` run,
# which is the only DeepDrebin result whose provenance block records a device
# at all. The T4 is shared and currently holds ~8.0 GB of another user's
# service, so CPU is also the considerate choice.
#
# KNOWN LIMITATION, STATED UP FRONT
# ---------------------------------
# The sigma-hat half of Table 4 (`exp07-deepdrebin-*`, 2026-12-20) was run
# BEFORE the provenance block recorded device or thread counts. Its device is
# therefore unknown. The 12 cells produced here are directly comparable with
# the PAPER, but the script's "phi* is better at no extra cost" check compares
# them against those older runs across an unknown device/thread boundary whose
# worth is up to 0.0120 AUT. Treat that specific comparison as indicative only
# until the sigma-hat half is re-run under this same launcher.
set -u
CS=/dis/soc/minhtq/workspace/tesseract/codespace
SCRIPT="$CS/experiments/tab04_costs.py"
cd "$CS" || exit 1
[ -f "$SCRIPT" ] || { echo "missing: $SCRIPT" >&2; exit 1; }

export CUDA_VISIBLE_DEVICES=""
export TF_CPP_MIN_LOG_LEVEL=2
export OMP_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16 MKL_NUM_THREADS=16
export TF_NUM_INTRAOP_THREADS=16 TF_NUM_INTEROP_THREADS=2

echo "---- start $(date '+%F %T') | drebin reference: 6 cells ----"
"$CS/.venv/bin/python" -u "$SCRIPT" --part phistar --model deepdrebin "$@"
rc=$?
echo "---- end rc=$rc $(date '+%F %T') ----"
exit $rc
