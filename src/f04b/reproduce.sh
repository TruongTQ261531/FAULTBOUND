#!/usr/bin/env bash
# Run from the repository root. All external inputs and new reports stay outside git.
set -euo pipefail
umask 077
export PYTHONPATH=src
root=$(realpath -m "${1:?supply a fresh private folder outside the checkout}")
case "$root/" in "$PWD/"*) echo "Use an external directory" >&2; exit 1;; esac
mkdir "$root"
export F04B_OUTPUT="$root/results"
mkdir "$F04B_OUTPUT"
sha256sum --check --quiet ARTIFACTS.sha256
python -B -m f04b.fetch "$root"
python -B -m unittest discover -s tests/f04b -v
"${PY313:-/usr/bin/python3.13}" -I -B src/f04b/inject.py "$root/inject"
python -B -m f04b.run "$root"
python -B -m f04b.analyze
python -B -m f04b.transplant "$root"
python -B -m f04b.probes
python -B -m f04b.robust
python -B -m f04b.continue_guard
python -B -m f04b.secondary
python -B -m f04b.repeats
python -B -m f04b.sign_audit "$root"
python -B -m f04b.sensitivity
python -B -m f04b.plot
for file in sign_audit.csv dependence.csv runs.csv.gz tree.csv critical.csv critical_paths.csv caps.csv guard.csv guard_continue.csv curves.csv contrasts.csv strata.csv repeats.csv secondary.csv.gz secondary_curves.csv transplant.csv.gz transplant_curves.csv transplant.json external.json; do
    cmp "$F04B_OUTPUT/$file" "results/F04_B/$file"
    echo "Identical: $file"
done

# Fonts, rasterizers and library builds can change image bytes.
if cmp -s "$F04B_OUTPUT/budget.png" results/F04_B/budget.png; then
    echo "Identical: budget.png"
else
    echo "Figure bytes differ. Compare the verified source curves." >&2
fi
