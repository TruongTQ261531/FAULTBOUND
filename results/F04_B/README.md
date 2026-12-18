# F04-B reproduction and data dictionary

Read the [research status](../../F04B_STATUS.md), [results](../../docs/research/F04B_EMPIRICAL_RESULTS.md) and [usage terms](../../docs/research/F04B_DATA_EVIDENCE.md). All paths below assume the repository root and a checkout with the original line endings. The original ARTIFACTS.sha256 covers the 171 historical inputs and artifacts. This directory's SHA256SUMS covers the new package, including code and documentation, excluding itself.

## Recheck

Use GNU/Linux, Bash, coreutils, curl, CPython 3.12.14 for analysis and CPython 3.13.5 with its standard test support package for injections. See [versions](environment.json). No GPU, model training or private service is required. Use an isolated environment without credentials for running downloaded upstream Python test code. The script uses four processes and expects a fresh, nonexistent directory with an existing parent outside the checkout.

```bash
set -eu
sha256sum --check --quiet ARTIFACTS.sha256
sha256sum --check --quiet results/F04_B/SHA256SUMS
python -m venv /tmp/f04b-env
source /tmp/f04b-env/bin/activate
python -m pip install -r src/f04b/requirements.txt
PYTHONPATH=src python -B -m unittest discover -s tests/f04b -v
PY313=/usr/bin/python3.13 bash src/f04b/reproduce.sh /tmp/f04b-private
```

The [runner](../../src/f04b/reproduce.sh) gives each module command in order. It fetches only the 22 SHA-256-pinned [files](inputs.lock.json). External files, internal mappings, regenerated outputs and any logs belong in private storage. The runner sets F04B_OUTPUT for all modules. Running modules individually without this variable writes to results/F04_B. Keep assertions enabled. The trial checks 19 deterministic data files with cmp and checks the plot separately. Elapsed times, memory use, console output, fonts, compression libraries, platform-specific upstream tests or timeouts may differ. Investigate mismatches before inferring scientific differences. No third-party raw inputs or subprocess error excerpts are bundled.

The main seed is 40427. Assignment, pair-selection, missingness and corruption streams include case and model identifiers. Additional ABB draws append a draw index. External indexing and ordering use different SHA-256 prefixes. Bootstrap contrasts use 4,000 paired cluster draws. See [protocol](../../docs/research/F04B_PROTOCOL.md) and [policies](../../docs/research/F04B_BASELINES.md).

## Artifact index

| Files | Interpretation |
|---|---|
| runs.csv.gz, secondary.csv.gz, transplant.csv.gz | Case, assignment, regime, policy and budget 0–10. Respect repeated measures. Secondary ABB is two-bin only. Transplantation is exploratory. |
| curves.csv, secondary_curves.csv, transplant_curves.csv, budget.png | Means by budget. Small-tree policies have smaller denominators. Panel subsets overlap. |
| contrasts.csv, strata.csv, dependence.csv, repeats.csv, transplant.txt | Paired effects, subgroup summaries, cluster sensitivity, additional mapping draws and exploratory estimates. |
| critical.csv, critical_paths.csv | PR-1012 conditional rational extrema and simulated diagnostic paths. Zero-based failure IDs. |
| tree.csv, probes.txt, kernel.csv, caps.csv | Exact small decision costs, counterexamples, threshold timing samples and endpoint-cap audit. |
| guard.csv, guard_continue.csv, sign_audit.csv | Noisy transcript repair and clean abstention audits. In the latter, = denotes SAME and ! denotes DIFFERENT. An empty transcript costs zero. |
| external.json, transplant.json | Source hashes, selection, exclusions and aggregate intervention results. |
| search*.txt, literature.txt, access.txt | Targeted search snapshots, repository pins and network limits. |
| run.log, timing.csv, secondary.txt, tests.txt, reproduction.txt | Original run timings, validation and clean rerun comparisons. |

m counts failing executions and n is suite size when known. ABB n=0 means unknown. Truth and sign refer to the evaluated mapping, including simulations. Decision +1 means A, −1 means B, zero means abstain. Correct, false and abstain are exclusive indicators over **all** cases. Queries count SAME, DIFFERENT and UNKNOWN, including failed requests. In curves.csv issued_cost is conditional mean requests among correct decisions, including initial wins. A blank denotes an undefined mean. The saved decimal endpoints have ten-place rounding. The actual decisions use exact arithmetic. Exact marks attainment of both bounds for the current solve, subject to the evidence permitted by that method. Safe002 is directional reversal exclusion when initial endpoint scenarios agree. Forced_correct evaluates an uncertified direction chosen from the saved decimal midpoint. See the [mathematical definitions](../../docs/research/F04B_THEORY.md).
