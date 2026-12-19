#!/usr/bin/env bash
# Same offline checks as F05 with an explicit interpreter on python3-only hosts.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
PYTHON="${PYTHON:-$(command -v python3 || command -v python)}"
trap 'echo "FAIL_VERIFICATION (F05 replay)" >&2' ERR
bash src/f06/check_inputs.sh
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
run() { "$PYTHON" -B -S -m "$@"; }
run unittest discover -s tests/f05 -v
run f05.inventory > "$out/inventory.json"
run f05.adapter > "$out/adapter.json"
run f05.analysis results/F05 "$out"
run f05.readback results/F05 "$out"
for file in inventory.json adapter.json gate.json attrition.csv screen.csv agreement.csv budgets.csv cases.csv witnesses.jsonl; do
    cmp "results/F05/$file" "$out/$file"
    echo "$file byte-identical"
done
run f05.exhibits "$out"
