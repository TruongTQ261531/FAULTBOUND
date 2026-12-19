# F04-E artifact receipt

[Scientific status](../../F04E_STATUS.md) · [Analysis](../../docs/research/F04E_VALIDATION.md) · [Theorem](../../docs/research/F04E_THEORY.md) · [Protocol](../../docs/research/F04E_PROTOCOL.md) · [SHA256SUMS](SHA256SUMS)

## Offline scientific rerun

Use the full Git history with original line endings. Some earlier checks read superseded files directly from their commits. Use Linux and CPython 3.12.14 with assertions enabled. The package installation requires access to a Python package index or a local wheel cache. No upstream dataset, third-party PDF, secret or network service is needed after setup. Start at the checkout root. Use fresh external directories.

~~~bash
set -eu
sha256sum --check --quiet results/F04_E/SHA256SUMS
python -m venv ../f04e-env
source ../f04e-env/bin/activate
python -m pip install -r src/f04e/requirements.txt
python -m pip check
bash src/f04e/reproduce.sh ../f04e-recheck
PYTHONPATH=src python -B -m f04e.figure ../f04e-recheck
cmp results/F04_E/evidence.svg ../f04e-recheck/evidence.svg
~~~

[Runner](../../src/f04e/reproduce.sh) checks earlier pins and re-evaluates D's archived observations, the supplied oracle, source formulas, property suite, signed history bounds and synthetic experiments. It sets a private output directory. Timings are single-process and include Linux alarms. The comparator requires equal scientific fields including exit categories. A timeout on a slower machine can change the category. Report the difference and examine the cell. It never turns a timeout into a success. Fresh clock readings, memory observations and trace-only timeouts are excluded. The archived summary is separately regenerated from archived rows. The figure reads the **archived** times. It is a deterministic visualization of the reported results.

The [clean rerun log](reproduction.txt) was generated from a separate checkout of bf888e0 in a clean virtual environment. All computation and comparison modules were frozen there. The final figure and reporting files were added afterwards. The initial trial of the main harness was also run at 0351dda before the scaling extension. See [environment](environment.json) and [pins](../../src/f04e/requirements.txt). The E checksum covers only the new package and excludes itself. The 58 D entries and its inherited checks remain intact. No historical file has been overwritten.

## Data dictionary

| Records | Content |
|---|---|
| [Supplied checker](../../reference/F04E/check_f04d_partition.py), [review](../../reference/F04E/FAULTBOUND_F04D_Theorem_Review_VI.md), [inherited](inherited.json) | The pasted Vietnamese review is archived without reformatting under the requested filename. The original checker was executed unchanged. |
| [Sources](sources.json), [access](access.txt), [search](search.jsonl) | Digests for the three user-supplied PDFs and inspected public files, initial HTTP status and GitHub search snapshots. The query log gives kind, query, total at retrieval and up to 15 hits. Mutable search services cannot establish exhaustive priority. The PDFs are not redistributed. |
| [Formula checks](formulas.json), [tests](tests.txt), [D replay](history.txt) | Source-level counterexamples and repaired comparisons, final property and exhaustive tests, previous archived validations. |
| [Histories](histories.csv), [counts](histories.txt) | Cases, intervention sign, one-block and singleton signs, strict decision (zero means abstain), rational full bounds, SAME-only and capped signs, cited issue and subject flags, hindsight size and fallback calls. Timing zero uses medians. The two other timings reuse cases. |
| [Main runs](bench.csv), [summary](summary.csv), [log](benchmark.txt) | Per-task elapsed ns, answer, status, trial-zero traced peak bytes on successful calls and optional guard statistics. Threshold uses integer H at 1/3, interval uses two rational values separated by a vertical bar. E statistics give maximal h, nominal slots before power-of-two padding, reduced span and packed width over attempted calls. D_over_method is the median ratio on matched successes. |
| [Grid](grid.csv), [local](local.csv), [scale](scale.csv), [RSS](scale.txt) | Exploratory frozen-input compression checks, preprocessing timings with five samples per setup, and a separate three-trial-per-size APFD threshold comparison with small numerical span. |
| [Figure](evidence.svg) | Left shows all 22 historical median cases. Right shows the separate low-span timing family with ratios on a base-two logarithmic axis. |

## Minimal API

~~~python
from f04e.solver import evidence, interval, kernel
a, b = (1, 2, 5, 3), (1, 4, 2, 3)
edges = {(0, 2), (0, 3)}
lo, hi, left, right = interval(a, b, 5, edges, mode="auto")
assert hi > 0
assert evidence(a, b, 5, [((0, 2), "DIFFERENT"), ((0, 3), "DIFFERENT")])[:2] == (lo, hi)
witness = kernel(a, b, edges, p=0, q=1, local=True)

# Equal, very large integer costs reproduce the same normalized interval.
from f04d.solver import interval as fractional_loop
from f04e import grid
cost = 2**120
def times(ranks):
    return tuple((2*r - 1)*cost for r in ranks)
res = fractional_loop(times(a), times(b), 10*cost, edges, solve=grid.kernel)
assert res[:2] == (lo, hi)
~~~

Use PYTHONPATH=src. Coordinates include only failures, while D includes all tests. Threshold units are coordinates. Callers must align IDs and verdicts. Evidence uses zero-based original failure IDs. A supplied cover for evidence refers to contracted IDs. Low-level kernels accept canonical edges i<j. Default guards are h≤16 and one million bits per packed entry. They do not bound total memory. Use a smaller core or digit limit on constrained hardware. Setting a guard to None disables it. The automatic mode switches to D only on digit overflow. An oversized core raises Limit. Direct mode uses the same labelled problem without bit packing. [grid.kernel](../../src/f04e/grid.py) returns an optimizer, whose value must be evaluated in original units.
