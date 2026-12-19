#!/usr/bin/env bash
# Offline replay. Abort on the first verification failure, including a changed file set.
set -eEuo pipefail
cd "$(dirname "$0")/../.."
export LC_ALL=C PYTHONUTF8=1 PYTHONHASHSEED=0 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
export PYTHON="${PYTHON:-$(command -v python3 || command -v python)}"
gate=1
trap 'echo "FAIL_VERIFICATION at Gate $gate" >&2' ERR
data=results/F06
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
out="$tmp/$data"
mkdir -p "$out"
run() { "$PYTHON" -B -S -m "$@"; }
check_tests() { run unittest discover -s tests/f06 -p "$1" -v; }
match() {
    for file in "$@"; do
        cmp "$data/$file" "$out/$file"
        echo "$file byte-identical"
    done
}
"$PYTHON" -V
bash src/f06/check_inputs.sh
sha256sum --check --quiet "$data/SHA256SUMS"
bash src/f06/replay_f05.sh
check_tests test_edge.py
run f06.gate1 "$out"
match baseline.csv baseline.jsonl gate1.json

gate=2
check_tests test_schedules.py
run f06.gate2 "$out"
match cases.csv cross_cells.csv examples.json gate2.json projects.csv summary.csv traces.jsonl transition_counts.csv transitions.csv

gate=3
check_tests test_screen_cert.py
run f06.gate3 "$out"
match control_summary.csv controls.csv controls.jsonl fallback.csv gate3.json screen.csv screen_cases.csv

gate=4
check_tests test_means.py
run f06.gate4 "$out"
match means.csv project_means.csv gate4.json
# Rebuild relative paths and hashes using regenerated results and the verified source files.
find "$data" -type f ! -name SHA256SUMS -printf '%P\n' | sort > "$tmp/files"
find "$out" -type f -printf '%P\n' | sort | cmp "$tmp/files" -
{
    find src/f06 tests/f06 -type f -name '*.py' -o -type f -name '*.sh'
    printf '%s\n' docs/research/F06_*.md
    sed 's|^|results/F06/|' "$tmp/files"
} | sort | while read -r file; do
    case "$file" in
        results/F06/*) (cd "$tmp" && sha256sum "$file") ;;
        *) sha256sum "$file" ;;
    esac
done > "$tmp/manifest"
cmp "$data/SHA256SUMS" "$tmp/manifest"
echo 'Gate 4 PASS. All deterministic files and manifest byte-identical. Gate C HOLD.'
