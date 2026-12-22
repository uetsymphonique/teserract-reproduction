#!/usr/bin/env bash
# Usage:  source activate.sh
conda activate /dis/soc/minhtq/workspace/tesseract/codespace/.venv
export TF_CPP_MIN_LOG_LEVEL=2        # silence TF's CUDA registration spam
export TESSERACT_DATA=/dis/soc/minhtq/workspace/tesseract/midterm-project
