#!/bin/sh
set -eu
if [ "$#" -ne 2 ]; then
    echo "Usage: ./reproduce.sh EVAL_CACHE DeepSense_beam_codebook.zip" >&2
    exit 2
fi
cache=$(cd "$1" && pwd)
responses=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1
unset PYTHONPATH
python -m bench.data "$cache" "$tmp/probes.npy"
python render.py "$responses" "$tmp/table" --table
python select.py "$tmp/table" "$tmp/probes.npy" "$tmp/predictions.npz"
python score.py "$cache" "$tmp/predictions.npz" --check-anchor
