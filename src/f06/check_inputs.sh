#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
trap 'echo "FAIL_VERIFICATION (input checksum)" >&2' ERR
for cohort in F04_D F04_E F05; do
    sha256sum --check --quiet "results/$cohort/SHA256SUMS"
    echo "$cohort verified"
done
awk '$2=="results/F04_C/join.json" {print; n++} END {if(n!=1)exit 1}' results/F04_C/SHA256SUMS | sha256sum --check -
