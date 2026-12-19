#!/usr/bin/env bash
# Recompute scientific outputs without pip, network, upstream tests or new timings.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONPATH=src
export PYTHONDONTWRITEBYTECODE=1
export PYTHONHASHSEED=0
data=results/F05
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
for phase in F04_D F04_E F05; do
    sha256sum --check --quiet "results/$phase/SHA256SUMS"
    echo "$phase hashes verified"
done
python -B -S -m unittest discover -s tests/f05 -v
python -B -S -m f05.inventory > "$out/inventory.json"
python -B -S -m f05.adapter > "$out/adapter.json"
python -B -S -m f05.analysis "$data" "$out"
python -B -S -m f05.readback "$data" "$out"
for file in inventory.json adapter.json gate.json attrition.csv screen.csv agreement.csv budgets.csv cases.csv witnesses.jsonl; do
    cmp "$data/$file" "$out/$file"
    echo "$file byte-identical"
done
python -B -S -m f05.exhibits "$out"
