# FAULTBOUND F04-B | Adaptive fault evidence

**Research package complete. Submission on hold.** The strongest result concerns checking an uncertain ranking with mixed evidence. The adaptive query heuristic shows no consistent improvement over leverage alone. High originality remains unestablished. Read the [scientific decision](docs/research/F04B_SCIENTIFIC_DECISION.md) and [next experiments](NEXT_ACTIONS.md).

At ten truthful unit-cost requests, adaptive certifies 446/872 ABB assignments versus 452 for leverage and 403 for uniform. The 872 observations come from 436 real cycles under two simulated mappings. The independent panels use APFD on different constructs. They provide no field validation of APFDc. A separate audit of 2,699 abstentions across adaptive and leverage recovered 25 strict decisions without new answers. Most remaining uncertainty would require additional evidence or a changed model.

![Certification curves](results/F04_B/budget.png)

| Question | Evidence |
|---|---|
| What was frozen? | [Primary protocol](docs/research/F04B_PROTOCOL.md) at 3172281 and [exploratory extension](docs/research/F04B_EXTENSION.md) at 98cca54 |
| What is new or shared? | [Prior art](docs/research/F04B_NOVELTY_MATRIX.md) and [reviewer challenge](docs/research/F04B_REVIEWER_CHALLENGE.md) |
| What is proved? | [Mixed verification, counterexamples and complexity](docs/research/F04B_THEORY.md) |
| What was measured? | [Data and provenance](docs/research/F04B_DATA_EVIDENCE.md) and [baseline definitions](docs/research/F04B_BASELINES.md) |
| What worked and what failed? | [Empirical results](docs/research/F04B_EMPIRICAL_RESULTS.md) and [ablation](docs/research/F04B_ABLATION.md) |
| How can it be checked? | [Code](src/f04b), [tests](tests/f04b), [results and reproduction](results/F04_B/README.md), [checksums](results/F04_B/SHA256SUMS) |

Base ae8d57c0ad6d8381329666d64a0580aef33cd267. Historical receipts and 171 pins preserved. F03-A remains [FAIL_REPLAY](results/F03_A/F03_A_RECEIPT.md). The three ActiveMQ stages use archived local refit comparisons. No earlier study was repeated wholesale. No policy was trained, no diagnostic assignment was inferred from aggregate scores and no external raw benchmark was added.
