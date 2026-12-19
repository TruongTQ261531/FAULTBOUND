#!/usr/bin/env bash
# Use an empty working directory. This phase executes upstream tests.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONPATH=src
base=${1:?pass a new output directory}
mkdir "$base"
base=$(cd "$base" && pwd)
export TMPDIR="$base/tmp"
mkdir -p "$TMPDIR" "$base/repos"
python -m venv "$base/env"
python -m venv "$base/retry"
py="$base/env/bin/python"
fix="$base/retry/bin/python"
"$py" -m pip install -r src/f05/requirements.txt
"$fix" -m pip install -r src/f05/repair-requirements.txt
"$py" -m pip check
"$fix" -m pip check
cp results/F05/{projects,adapter}.json "$base/"
"$py" -m f05.adapter | cmp - "$base/adapter.json"
date +%s > "$base/start"
remaining() { echo $((2400 + $(cat "$base/start") - $(date +%s))); }
timeout 2400 "$py" -m f05.mine "$base/repos" "$base/pairs.json" > "$base/mine.log" 2>&1
cmp results/F05/pairs.json "$base/pairs.json"
sha256sum "$base/pairs.json" > "$base/mined.sha256"
timeout "$(remaining)" "$py" -m f05.screen "$base/repos" "$base" "$base/start" > "$base/screen.log" 2>&1
cp "$base/runs.json.gz" "$base/initial.json.gz"
date +%s > "$base/start-repair"
timeout "$(remaining)" "$fix" -m f05.repair "$base/repos" "$base" "$base/start" > "$base/repair.log" 2>&1
date +%s > "$base/end"
"$py" -m f05.receipt "$base" > "$base/collection.json"
"$py" -m f05.diagnostics "$base" > "$base/diagnostics.csv"
echo "New observations in $base. Review attrition and freeze separately before analysing."
