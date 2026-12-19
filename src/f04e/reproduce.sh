#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
out=$(realpath -m "${1:?pass a nonexistent output directory outside the checkout}")
case "$out/" in "$PWD/"*) exit 2;; esac
mkdir "$out"
export HYPOTHESIS_STORAGE_DIRECTORY="$out/hypothesis" TMPDIR="$out"
python -c 'assert __debug__'
sha256sum --quiet -c results/F04_D/SHA256SUMS
if test -f results/F04_E/SHA256SUMS; then sha256sum --quiet -c results/F04_E/SHA256SUMS; fi
python -m f04d.verify > "$out/history.txt"
python reference/F04E/check_f04d_partition.py > "$out/inherited.json"
python -m f04e.audit > "$out/formulas.json"
python -m unittest discover -s tests/f04e -v 2>&1 | tee "$out/tests.txt"
python -m f04e.histories "$out" > "$out/histories.txt"
python -m f04e.benchmark "$out" | tee "$out/benchmark.txt"
python -m f04e.supplement "$out"
python -m f04e.local "$out"
python -m f04e.scale "$out" | tee "$out/scale.txt"
python -m f04e.verify "$out"
