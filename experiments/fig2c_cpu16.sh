#!/bin/bash
# Figure 2c — DeepDrebin over ALL 2,657,297 features (first layer: 531,459,400
# parameters).
#
# WHY THIS FILE IS IN THE REPOSITORY, not in a scratch directory
# --------------------------------------------------------------
# The thread counts below are part of the experiment's configuration, exactly
# like the seed. They fix the order of floating-point reductions, and the probe
# in `probe_thread_sensitivity.py` measured what that is worth for DeepDrebin:
# AUT(F1,48m) moves by 0.0120 across thread counts, ten times Drebin's 0.0012
# and half the CPU/GPU device gap. A run launched with different numbers is a
# different experiment.
#
# The first version of this launcher lived in a temporary directory. When the
# experiment scripts were renamed in refactor stage 6 it was not renamed with
# them, and a later re-run was started by retyping its variables from memory --
# with only OMP_NUM_THREADS of the three. TensorFlow does not read that variable
# for its intra-op pool, so the re-run spent nine hours computing a third
# configuration that matched neither the stored result nor the comparison, and
# answered nothing. Code that is not in the repository does not get refactored
# with it, and configuration that is not written down gets retyped wrong.
#
# WHY CPU, AND WHY ONLY 16 THREADS
# --------------------------------
# CPU: the T4 could offer TensorFlow 6,327 MB while this model needs ~6.6 GB
# (weights 1.98 + gradients 1.98 + a dense batch + scratch), and the card is
# shared with another user's long-running service.
# 16 threads: measured, not guessed -- 1007 ms/step at 16, 985 at 32, 934 at 64.
# Memory bandwidth is the bottleneck, not cores, so taking a quarter of the
# machine costs ~8% and leaves the box usable for everyone else.
set -u
CS=/dis/soc/minhtq/workspace/tesseract/codespace
SCRIPT="$CS/experiments/fig06_decay_and_tau.py"
cd "$CS" || exit 1
[ -f "$SCRIPT" ] || { echo "missing: $SCRIPT" >&2; exit 1; }

export CUDA_VISIBLE_DEVICES=""
export TF_CPP_MIN_LOG_LEVEL=2
export OMP_NUM_THREADS=16 TF_NUM_INTRAOP_THREADS=16 TF_NUM_INTEROP_THREADS=2

echo "---- start $(date '+%F %T') | reference duration 2h18 ----"
"$CS/.venv/bin/python" -u "$SCRIPT" --model deepdrebin
rc=$?
echo "---- end rc=$rc $(date '+%F %T') ----"
exit $rc
