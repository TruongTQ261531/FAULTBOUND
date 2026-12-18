# F04-C | Reproduction receipt

Use Linux, CPython 3.12.14 and a full Git clone with original line endings and history through e150622. Run from the repository root with assertions enabled. [Environment](environment.json) and [dependency pins](../../src/f04c/requirements.txt). The exact solver itself uses the standard library. The complete checks include OR-Tools. Installation from these pins, pip check, the ten tests and the offline replay were exercised in a fresh virtual environment.

~~~bash
set -e
sha256sum -c --quiet results/F04_C/SHA256SUMS
python -m venv .venv
. .venv/bin/activate
python -m pip install -r src/f04c/requirements.txt
python -m pip check
export PYTHONPATH=src
python -m unittest discover -s tests/f04c -v
python -m f04c.verify
~~~

[Tests](exact.txt) · [Replay](replay.txt) · [Star check](star_audit.txt) · [Status](../../F04C_STATUS.md) · [Decision](../../docs/research/F04C_SCIENTIFIC_DECISION.md). The replay verifies the 171 historical and 70 F04-B pins. It reads the original README and NEXT_ACTIONS from Git for those two historical hashes. It compares matched benchmark outputs, rechecks the stars independently and regenerates seven policy analysis files in a temporary directory for exact byte comparison. It does not reproduce wall times. The SHA256SUMS list covers this package, code, tests, documents and current navigation files excluding itself.

## Regenerate from recorded data or remeasure separately

Use the same shell and a fresh output directory. Timings are observations. Do not compare new timings byte-for-byte or silently replace the locked inputs.

~~~bash
O=$(mktemp -d)
echo "$O"
python -m f04c.evaluate results/F04_C "$O"
cp results/F04_C/join.json "$O/"
python -m f04c.timed "$O"
python -m f04c.bench "$O/main"
python -m f04c.star_audit "$O/main"
python -m f04c.bench "$O/extra" --extra
python -m f04c.assignment_bench "$O/assignment"
~~~

* [Benchmark report](../../docs/research/F04C_BENCHMARK.md). bench.csv is one row per case, task and method. Times and component columns use ns. Empty metrics denote unscheduled or unavailable measurements. Threshold output is the scaled integer residual, interval output uses exact fractions, sessions include pairs and bounds. The summary ratios use matched successes only. The extra directory isolates the implicit selector. In assignment/ the cell is m-r, with m outside columns.
* [Intervention protocol](../../docs/research/F04C_PROTOCOL.md). sources.json provides pinned source URLs. ids.json stores hash IDs in lexical order, second schedule permutation, baseline calls and candidate sites. panel.json stores kept single-site runs by index, joint runs, exclusions and elapsed ns. The audit lists first-run kills by stable index. A trial ends when either the pair limit or available combinations are exhausted. collection.txt is the collection log. cohort.csv reports exclusions.
* [Independent results](../../docs/research/F04C_INDEPENDENT_VALIDATION.md). policies.csv.gz stores each path, signed truth, bounds, requests, modeled cost and diagnostics. Log entries encode two single-digit failure indices then S/D/U. Mode 0–2 is a joint timing replicate. cap=0 is exact. half=1 truncates at half the modeled all-ID cost. The column before records the sign immediately before terminal rechecking. policy_summary.csv separates development, held-out and sensitivity results. effects.csv uses paired.csv for the clean B=3 contrast.
* [Timed extension](../../docs/research/F04C_TIMED_EXTENSION.md). natural.json reports the GitHub tree screen. join.json records all version dispositions, hashes for processed archives, derived coordinates and component labels for accepted cases. timed.csv and timed_summary.csv are separate exploratory results. Do not pool with the controlled panel. [Literature access](literature.txt) accompanies the [equivalence review](../../docs/research/F04C_EQUIVALENCE_AUDIT.md).

### Live data collection

These optional commands download external files. The first executes public subject source and test code including mutations. Use a disposable isolated Linux environment without credentials, with sufficient CPU, disk and memory. Process timeouts are not a security sandbox. Run with the pinned dependencies above. Respect the upstream package, Defects4J and benchmark terms. No upstream archives, test source or failure traces are included.

~~~bash
F=$(mktemp -d)
python -B src/f04c/collect.py "$F/injected"
python -m f04c.evaluate "$F/injected" "$F/analysis"
python -m f04c.transplant "$F/cache" "$F/transplanted"
python -m f04c.timed "$F/transplanted"
~~~

Live runs can change runtimes, eligibility, network access and seeds' effective ID sets. Compare sorted ID hashes and trial dispositions before comparing effects. At the recorded run GitHub LFS media was inaccessible for Closure. The offline check needs neither that service nor PyPI once dependencies are installed. The archival F03-A ML replay remains FAIL_REPLAY.
