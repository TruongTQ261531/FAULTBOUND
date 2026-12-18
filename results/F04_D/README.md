# F04-D reproduction receipt

Start with a full Git history containing 6d32450008d3eaf1695578a1a762964684083004 and e150622, original line endings, Linux and CPython 3.12.14. Commands run from the repository root with assertions enabled. The [version record](environment.json) includes the solver and both upstream testing environments. Threshold and interval code use standard-library arithmetic. The complete audit uses OR-Tools 9.14.6206. [Status](../../F04D_STATUS.md) · [decision](../../docs/research/F04D_FINAL_SCIENTIFIC_DECISION.md).

## Offline check after installing dependencies

~~~bash
set -e
sha256sum --check --quiet results/F04_D/SHA256SUMS
python -m venv .venv-d
. .venv-d/bin/activate
python -m pip install -r src/f04c/requirements.txt
python -m pip check
export PYTHONPATH=src
python -m unittest discover -s tests/f04d -v
python -m f04d.verify
~~~

[Tests](tests.txt) and [replay](replay.txt) record separate checks. The verifier reads B-era navigation files from e150622 and the superseded C NEXT_ACTIONS from 6d32450. It checks 171 earlier, 70 B and 57 C manifest entries, then validates pair identities, intervention relationships, Closure pins, issue cross-references, exact outputs and timing summaries. It regenerates the primary and secondary effects, all trial paths and bounded minimum certificates in a temporary directory. Exact bytes must agree. It does not rerun original ML experiments or remeasure costs. The D manifest covers D documents, code, tests, results, status and updated navigation excluding the manifest itself.

## Data dictionary

| Files | Interpretation |
|---|---|
| [histories](histories.json), [pairs](pairs.json), [mining](mining.txt) | Heads, patch and prior IDs, source digests, first-parent gap, screen counts |
| [coverage](coverage.csv), [recovery](recovery.txt), [runs](runs.json.gz) | 65 primary and three secondary attempts. IDs are SHA-256 of node names in original lexical order. For fixed, A, B, AB each retained run has per-ID call ns, failing zero-based indices and process elapsed ns. Excluded attempts can contain only a partial record. |
| [Closure](closure.json), [LFS](lfs.txt), [mirrors](mirrors.json) | Every original missing version, byte identity tests, separate derived coordinates and access failures |
| [intent records](intent.json), [issue assessments](intent_review.csv) | Post-outcome secondary check. Short SHAs are unambiguous within the 22 distinct patches. The review records project issue numbers. |
| [effects](effects.csv), [transcripts](utility.csv.gz) | Timing 0 uses twice the median, 1 and 2 use individual repetitions. Clean budgets 0–3 carry stops forward. Disturbance rows record budget 3 only, 20 per case per condition. Sign +1 means A, −1 B, 0 no strict decision. Bounds and truth are rational strings. Aggregate sign columns count strict decisions. Width columns are means. Gains are additional strict proportion or width reduction compared to the named baseline. |
| [minimum](minimum.json), [log](diagnosis.txt) | Post-outcome minimum sets for the primary held-out cases. Empty list means no evidence needed. Null means no certificate within three. Answers index sorted failing IDs, labels follow from single interventions. Counterworlds are full vectors of block numbers. |
| [benchmark](benchmark.csv), [summary](bench_summary.csv), [log](benchmark.txt), [supplement](supplement/) | Raw elapsed and phase times in ns, traced Python peak bytes, status, exact score or trajectory, medians and nearest-rank P95. Family/task/method rows with censored runs retain their denominators. No pooling between stages. |
| [access](access.json), [sources](sources.json), [additional search](supplementary_sources.json), [primary files](primary_sources.json) | URLs, hashes or access failures. Mutable endpoints can differ on a later date. Source text and archives remain upstream. |

## New measurements and optional online collection

Use new directories. Benchmark observations, upstream issue text, and network availability are variable. Compare scientific outputs only under a matching input freeze. The separate supplement was added after the main grid. Replaying the two timing runs can take several minutes.

~~~bash
set -e
export PYTHONPATH=src
O=$(mktemp -d)
echo "$O"
python -m f04d.utility "$O/analysis"
python -m f04d.diagnosis "$O/minimum.json"
python -m f04d.benchmark "$O/bench"
python -m f04d.benchmark "$O/supplement" --supplement
python -m f04d.access "$O/access.json"
python -m f04d.closure "$O/closure.json"
cmp "$O/closure.json" results/F04_D/closure.json
~~~

The Closure extension was re-fetched and compared byte-for-byte. The unavailable LFS attempt used a shallow public Git clone with checkout disabled and git lfs fetch --include='closure/*' origin 1fbbd864811f9fcbfa319b6b9b01461b7722faca. It is unnecessary for the historical-blob replay.

The following optional reconstruction executes public upstream test code. Use a disposable unprivileged environment without credentials. Allow network for downloads, keep timing jobs separate from benchmarks and retain the fresh results separately. The collector uses the committed pairs and skips jobs already present in its output directory. Three workers each run fresh pytest processes. No external labels or API tokens are required. The default Click sensitivity is intentionally separate. An external API denial can prevent issue or archive retrieval without blocking the offline checks.

~~~bash
set -e
python -m f04d.history "$O/repos" "$O/pairs.json"
cmp "$O/pairs.json" results/F04_D/pairs.json
python -m f04d.intent "$O/repos" "$O/intent.json"
python -m venv "$O/runner"
python -m venv "$O/legacy"
"$O/runner/bin/python" -m pip install -r src/f04d/history-requirements.txt
"$O/legacy/bin/python" -m pip install -r src/f04d/history-requirements.txt setuptools==80.9.0
"$O/runner/bin/python" -B src/f04d/recover.py "$O/repos" "$O/primary" click jinja sqlparse python-semver pycodestyle pyflakes
"$O/legacy/bin/python" -B src/f04d/recover.py "$O/repos" "$O/primary" marshmallow
D_CLICK_DEFAULT=1 "$O/runner/bin/python" -B src/f04d/recover.py "$O/repos" "$O/secondary" click
mkdir "$O/observed"
python -m f04d.bundle "$O/primary" "$O/secondary" "$O/observed"
~~~

Use [data validation](../../docs/research/F04D_DATA_VALIDATION.md) to interpret eligibility and [utility](../../docs/research/F04D_PRACTICAL_UTILITY.md) to interpret secondary screens. The replay intentionally reads the committed input panel. To evaluate fresh times, work on a separate disposable copy with its own versioned results. Avoid reclassifying the prior panels.
