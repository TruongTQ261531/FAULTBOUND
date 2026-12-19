# Reproducing F05

Run from the repository root. Paths below are relative to that root. The archive contains the historical evidence used by the checks. It is an internal review copy and contains repository identifiers.

## Replay the locked observations offline

Use Linux with Bash, GNU coreutils and CPython 3.12 (tested on 3.12.14). No package install, network, upstream checkout or Git history is necessary.

```sh
bash src/f05/reproduce.sh
```

The script verifies the F04-D, F04-E and F05 manifests, runs unit and integration tests, rebuilds the historical inventory and the pre-holdout adapter receipt, then computes the new comparisons into a temporary directory. The independent reader checks the saved schedules by maintaining a line-to-test index. It recomputes midpoint times, reference scores, signs, transcript prefixes, original-ID memberships, all relations and endpoint values. It reconstructs the two summary tables from the cases. Nine deterministic files must match byte for byte. The offline script additionally reconstructs seven tables and checks their inclusion in the manuscript. Raw calls, elapsed times and the pilot are fixed inputs. A fresh online run will have new measurements.

To inspect intermediate outputs without changing the archive, use an empty directory.

```sh
export PYTHONPATH=src
dest=$(mktemp -d)
python -B -S -m f05.analysis results/F05 "$dest"
python -B -S -m f05.readback results/F05 "$dest"
```

The F05 manifest protects the archived inputs. A missing input file in this archive fails the integrity check. For a fresh analysis the gate distinguishes insufficient accrual from failed numerical or witness checks. A nonzero verification exit is a reason to stop. Gate C is always HOLD.

## Follow a single comparison

* Find its project, earlier and later fixes, reverse-application digests, prior production digest and provenance in `results/F05/pairs.json`. Each project key is a GitHub owner/repository pair. Its source revision and directory layout are in `projects.json`. A name ending in .0 indicates the first pair in the mining order.
* In `runs.json.gz`, `ids` stores SHA-256 of UTF-8 pytest node IDs in **original lexical node-ID order**. Suite indices are zero-based. The order arrays record observed invocations restricted to retained calls. They describe local runs. `runs.fixed`, `runs.A`, `runs.B` and `runs.AB` each have two calls per retained test on eligible pairs. Each record has call durations in ns, failing suite indices and invocation order. `coverage[i]` indexes the local `lines` array of production path and line pairs. `trace_order` belongs to the separate trace.
* Match `cases.csv` on case, timing and budget. Timing 0 combines the two plain observations. Timings 1 and 2 reuse the trace with the corresponding single fixed and joint observation. These are repeated measurements. Here A_score refers to Additional Coverage and B_score to QTF. The letters A and B in the patch ledger instead name the earlier and later commits. A positive difference favours Additional Coverage. The one, singletons and win fields are signed. A zero guess means neither common strict sign was available. A zero win includes both unresolved and proved ties. Read outcome to distinguish them.
* In `witnesses.jsonl` pick the same case and timing. The two orders are permutations of suite indices. Failure index j designates suite index `failures_in_suite[j]` with digest `failure_ids[j]`. Each step includes original-index questions, contracted groups, edges **between group indices**, and lower and upper partitions **on failure indices**, in that order. Evaluate each partition using the two coordinate arrays and D. Its blocks must cover the full failure list exactly once. Multiple partitions may attain a bound.
* `screen.csv` is the case ledger. `attrition.csv` counts final exclusions and repeated patch slots within project and stratum. `agreement.csv` and `budgets.csv` include all projects, including zeros, and one ALL row per stratum and timing setting at each applicable budget. Requests are cumulative counts actually asked. Repeated rows after stopping add no requests. `gate.json` records primary accrual separately from all verified states.

## Collect new observations online

Use an isolated disposable Linux environment without secrets. This phase downloads third-party code and runs pytest on historical revisions. It needs Python venv, pip, Git, GNU timeout, the Python package index and GitHub. Start with a path that does not exist.

```sh
bash src/f05/collect_online.sh /tmp/f05-new
```

The wrapper builds two pinned environments, repeats the adapter check, acquires the ten pinned repositories and compares the pair manifest before running tests. It uses the unchanged F04-D history filters in a child process with a new in-memory layout. New upstream tags may affect SCM metadata. Inspect the version strings recorded in `setup.json`. One correction pass handles fixed collection failures in the identified project profiles. No test, verdict, coverage, or ranking rule is patched. The humanize build metadata is generated after verifying each export. The standalone script records first-pass data and diagnostics in its working directory. The review package retains initial.json.gz, the original attempts and versions in setup.json, a before/after receipt in collection.json and selected pytest errors in diagnostics.csv. The diagnostic is the first pytest error visible in each retained 1200-byte tail. Profiles describe attempted remedies, which sometimes left collection errors unresolved. Per-attempt arrays are phase, elapsed ns, invocation count and error. A zero invocation count on a failed worker means no usable report was returned.

Acquisition has 240 s per repository including mining. Each plain test process has 30 s, each trace 60 s. Total collection has 2400 s including acquisition. Setup of the two reusable Python environments is separate. Stop on a failed acquisition, a changed pair manifest or a truncated run and document missing inputs. Preserve an independently frozen copy of any new data before applying the offline commands to a new result directory. Never overwrite the original measurements or compare newly observed times bytewise.

For the optional pilot replay, clone pyflakes and pycodestyle into a separate directory using the F04-D remote names in `results/F04_D/histories.json`. Run `PYTHONPATH=src /tmp/f05-new/env/bin/python -m f05.collect /path/to/clones /tmp/pilot-new.json`. The pilot reads the first two immutable F04-D pairs per project. It is independent of the new-project confirmation.
