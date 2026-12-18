# Supplementary upstream intent check

This is a post-outcome audit of the 13 held-out historical pairs with both explicit subject tokens. Fix this rule before consulting their external issue content. Do not change the primary cohort or acquisition comparison.

For every distinct patch, search its full Git message for same-project #number references, and retrieve the associated pull request via the public GitHub commit endpoint. Inspect those GitHub issue records and, one hop only, local issue references in a linked pull request body. Exclude cross-project references where identifiable. Consider the first ten unique local references per body. Record retrieval failures, unrelated and ambiguous links. A corroborating signal requires a separate issue with a bug/defect/regression label or an explicit description of erroneous existing behavior, expected versus actual output, or reproducible failure. A patch title alone, a pull request alone, a feature request or absence of a link cannot qualify. Check that the issue concerns the actual behavior changed by the patch. Record the supporting issue and short rationale for each positive. Count a pair only if both patches have corroboration from distinct issues. Lack of corroboration means unknown. This rubric tests upstream defect intent only. It does not establish independence of authors, unique causes, deployment incidence or unbiased sampling.

## Findings after rubric commit 9b684cc

[Issue links and body hashes](../../results/F04_D/intent.json) · [Patch decisions](../../results/F04_D/intent_review.csv) · [Retrieval](../../src/f04d/intent.py). The 13 pairs reuse 22 distinct upstream patches. Nineteen have separate reports of erroneous behavior consistent with the code changes. Three have pull requests only under this search. None of those three are treated as verified or disproved. Two examples warrant caution. Click 1101 describes Python 2 double echo and the intervention runs on Python 3. sqlparse 532 shows inconsistent output while expressing uncertainty about the ideal representation. The annotations concern intent, without assigning test labels from prose.

| Case | Separate issue A | Separate issue B | Status |
|---|---:|---:|---|
| click.6 | 2894 | 2906 | both |
| click.9 | 1101 | 1849 | both |
| jinja.0 | 768 | 295 | both |
| sqlparse.2 | 332 | — | unknown |
| sqlparse.3 | 773 | 332 | both |
| sqlparse.4 | 812 | 809 | both |
| sqlparse.5 | 782 | 532 | both |
| sqlparse.6 | 784 | 782 | both |
| sqlparse.9 | 745 | 762 | both |
| marshmallow.2 | — | — | unknown |
| marshmallow.3 | 2869 | — | unknown |
| marshmallow.4 | 2900 | 2869 | both |
| marshmallow.6 | 2891 | 2868 | both |

Ten pairs across four projects meet the rubric. They have eight free strict certificates and nine by three truthful requests. One misleading agreement survives, jinja.0. Its [context issue](https://github.com/pallets/jinja/issues/768) and [cache issue](https://github.com/pallets/jinja/issues/295) describe distinct missing-variable behaviors. The two changes concern loop context and updating cached template globals respectively. Dropping marshmallow.2 for missing issue records removes the other wrong guess in the explicit-token group. The primary table remains unchanged. No population inference, independent rater agreement or causal identification follows from this secondary screen. Labels and bodies can change upstream after retrieval.
