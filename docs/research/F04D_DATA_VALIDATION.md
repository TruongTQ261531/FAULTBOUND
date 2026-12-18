# Independent timed evidence and Closure extension

## What was observed

The unit is a pair of upstream changes, with verdicts measured on four production trees. In the strongest stratum the earlier production Python code really existed with both differences present. The suite, fixtures and non-production files are from the later repair. This supports historical co-occurrence of two **retrospectively testable repair effects**. It cannot establish two contemporaneous user-visible incidents, or two unique natural root causes. The second stratum combines changes in a production tree whose identity to that earlier revision failed. Keep those reconstructed combinations separate. Neither stratum was created by inserting synthetic mutation operators.

The [protocol](F04D_PROTOCOL.md) and [seven repository heads](../../results/F04_D/histories.json) were versioned at 5a92f60. The [pair list](../../results/F04_D/pairs.json) at 9661819 fixes A, B, parent, production digests and gap. Code and execution notes precede the ranking analysis. The [observations](../../results/F04_D/runs.json.gz) were locked at c9eeaf7, Closure at a9ce718, diagnostic effects at 7529c22. This is an internal freeze. Earlier study outcomes were known.

## Selection and attribution

1. [Mining](../../src/f04d/history.py) searched 1,231 production-touching first-parent changes across seven projects with caps and paths documented in code. The correction regex is applied to the commit message, including merge text. After message, test-path and size filters 210 candidates remained. Candidate pairs are tried by gap then recency through the cap. Failed reverse applications and noncommuting digests are counted together. This is a bounded screen. The counts do not describe all possible combinations.
2. Let A precede B. Take B as repaired baseline. Reverse production changes relative to each first parent, singly and in both orders. All four distinct production digests must exist and AB=BA. Hash ordered paths and SHA-256 file digests for production .py files, excluding tests. If AB matches the parent of A use historical, otherwise reconstructed. Intermediate unrelated changes can be present. No claim of equality for entire repository trees, dependencies or runtime. Upstream URLs are obtained by appending /commit/ and the recorded revision to each GitHub project.
3. [Execution](../../src/f04d/recover.py) checks each fresh export against its digest, runs the test directory with local package import, hash seed 0, pytest auto-load disabled, isolated temporary home and a 30 s cutoff per process. Three workers can run different cases concurrently. Retain the sorted intersection of full node IDs passing twice on the fixed version. A missing call, duplicate report, skip or setup/teardown problem for a retained ID invalidates that variant. Excluded baseline counts are in [coverage](../../results/F04_D/coverage.csv). Outcomes record IDs as SHA-256 digests in lexical order of the underlying names. The schedule permutation is stored separately. Fail lists index this universe. The frozen universe includes passes.
4. The single reversions must give nonempty disjoint sets F_A and F_B. Both joint executions must give exactly their union and leave a pass. All retained verdicts must repeat in each condition. Each failure's intervention label is determined by its single reversion. This checks the two repair contrasts at binary verdict resolution. It cannot rule out compensating interactions, multiple causes inside one patch, stateful tests or changes to the specification itself. No message, trace or name similarity is used.

For example, [marshmallow A](https://github.com/marshmallow-code/marshmallow/commit/252090c7c707166cf4fcfcdc73eb4376b7bbc4b7) corrects nested partial field prefixes and [B](https://github.com/marshmallow-code/marshmallow/commit/024b5d09e9f026f0f96d220e243be69346687ce0) changes Enum lookup. In marshmallow.2 there are 1,139 retained IDs. Both fixed runs have no failures. Reversing A gives index 397, reversing B gives 140,141,142 and reversing both gives exactly 140,141,142,397 in each execution. This is also one of the misleading endpoint agreements.

## Attrition

| Project | Split | Screened pairs | Historical eligible | Reconstructed eligible | Ineligible |
|---|---|---:|---:|---:|---|
| Click | held | 10 | 3 | 0 | 4 timeout, 2 unstable, 1 absent single signal |
| Jinja | held | 5 | 1 | 2 | 2 absent single signals |
| sqlparse | held | 10 | 8 | 0 | 1 incomplete, 1 shared trigger |
| marshmallow | held | 10 | 6 | 0 | 4 absent single signals |
| python-semver | held | 10 | 4 | 4 | 2 absent single signals |
| Pyflakes | development | 10 | 4 | 4 | 1 shared trigger, 1 absent single signal |
| pycodestyle | development | 10 | 0 | 2 | 8 incomplete |
| Total | accounting | 65 | 26 | 12 | 27 |

The 22 held-out historical pairs span five projects, 36 distinct patch IDs, 15,061 retained test positions, 328–1,147 per case and 2–18 failures. The six held-out reconstructions span two projects, 11 patch IDs, 3,389 positions and 3–23 failures. Reuse of patches and tests matters. Project splits separate the new study's development and evaluation cases, without establishing independent random draws of defects. The search favors adjacent small changes with tests, passing baselines and separable effects.

[Recovery notes](../../results/F04_D/recovery.txt) retain the initial collection problems. The marshmallow correction respects its mypy fixture exclusion and supplies a compatibility dependency. The pycodestyle tests use testing/ fixtures but execute from tests/. The four primary Click timeouts remain. Three of those cases passed under the separate upstream default without stress markers. None replace primary records. A subject filter requiring explicit correction tokens retains 13/22 historical and 1/6 reconstructed held-out cases. Some broad matches describe features, including python-semver.3. Even the narrower filter is a textual proxy. Do not count all 38 as independently verified natural defects.

Call-phase durations are observed per test, rounded to ns. Workloads model serial schedules with fixed costs and all retained passes. There was no experiment randomizing actual test execution order. The sum of eight process elapsed times per eligible held-out historical pair ranged from 6.08 to 51.76 s, median 16.25 s, including startup. Reconstructed median was 7.74 s. These are validation costs on this machine. They exclude finding and interpreting repairs. They cannot price an engineer's diagnostic answer.

## Closure recovery on 2026-12-18 UTC

[F04-C](F04C_INDEPENDENT_VALIDATION.md) retains the original missing records. [Access attempts](../../results/F04_D/access.json), [LFS response](../../results/F04_D/lfs.txt), [mirrors](../../results/F04_D/mirrors.json) and [public history](../../results/F04_D/supplementary_sources.json) document the new extension. The original repository at 1fbbd864811f9fcbfa319b6b9b01461b7722faca has no listed releases, tags or forks in the response. Its 57,875,353-byte source tarball contains 88 matching pointers, zero objects. The normal LFS batch request was denied to the integration. The media endpoint and Zenodo were unavailable. The COINSE replication code, FLITSR, GREClue and SURE leads did not supply a verified substitute. In particular, the inspected SURE tree had no tests.csv. No access controls were bypassed.

The public parent [e8962845](https://github.com/cpg-fault-localisation/d4j_multi_sfl/tree/e896284573a93390a8a17c7a5118bf60d893718d) predates the Fixed Closure change 3814a4b8. For every pinned path [recovery](../../src/f04d/closure.py) compares the old tree entry size, then the Git blob ID and full SHA-256 against the expected LFS object. Eighty-five sizes differ. Only three match all of these checks. For each, the pinned [COINSE labels](https://github.com/coinse/Defects4J-multifault/blob/1c7e7b1615eb5ed4b2b20a43173bdc3c8caa05a1/multiple_faults/Closure.json) pass the prior checksum. Require disjoint nonempty groups, unique test IDs after the existing normalization, exact trigger union, nonnegative timings, a pass, positive total duration and distinct trigger signatures.

| Version | Test IDs | Failed | Extra / missing | Eligible |
|---|---:|---:|---:|---|
| 7 | 7,683 | 17 | 0 / 0 | yes |
| 21 | 7,559 | 19 | 0 / 0 | yes |
| 75 | 6,844 | 32 | 0 / 0 | yes |

[All 88 outcomes](../../results/F04_D/closure.json) include expected hashes and old object metadata. The [companion scripts](https://github.com/cpg-fault-localisation/defects4j-mf/tree/515c9fcf57471226991a833c8bb08fa8462f884b) run defects4j_multi coverage. Its patch lines 23116–23131 specify the GZoltar Java agent, runTestMethods, line granularity, sfl and Barinel. Each recovered tar has the corresponding sfl/txt matrix, spectra, statistics, Barinel ranking and tests.csv with name, outcome, runtime and stacktrace columns. This corroborates the format and published workflow. No per-run manifest ties each archive to a particular JVM, exact instrumented checkout, JAR build or clock configuration. The exact artifact revision is verified, while those execution details remain unverified. Do not treat this join as new four-way repair evidence or pool it with earlier versions.

## Constructs kept distinct

Historical snapshots and reconstructed combinations above are observed retrospective interventions. F04-C's 30 held-out controlled injections remain their own cohort. The previously seen 141 timed transplants and these three additional transplants are cross-source reconstructions. Random stress inputs, earlier simulated mappings and the new reply corruptions are simulations. Only the two primary held-out history strata bear on independent repair-based replication in F04-D.

A subsequent [issue check](F04D_INTENT.md) found two distinct reports for 10 of the 13 explicit-subject historical pairs and retained the other three as unknown. This was a post-outcome provenance check. It does not alter the primary eligibility rule.
