# Evidence standard

For each result, record:

- **Question and claim:** parent/child ID, hypothesis, expected control behavior, and what could falsify the claim.
- **Run identity:** model revision and memory configuration; software/environment versions; hardware, settings and seeds; the inputs or fixture version. Separate estimated from actual runtime and compute.
- **Observation:** metric, numerator and denominator, missing or failed cases, effect size if applicable, and a simple comparison against the control. Include null or contrary results and obvious sources of variation.
- **Interpretation:** conclusion for this configuration, alternative explanations, and what cannot be generalized. Distinguish a changed behavior from the mechanism that caused it.
- **Evidence references:** exact commit and immutable run/version IDs where available. For Kaggle, cite the numbered notebook version and state whether readers can rerun the full experiment or only regenerate figures from published aggregates.

Use harmless synthetic fixtures, such as invented labels and random markers. Verify the intended controls before interpreting a surprising outcome. Publish only reviewed evidence: summary tables, figures, run metadata, and fixtures suitable for sharing. Keep credentials, participant/private data, and sensitive raw outputs out of public issues, notebooks and logs. If a result appears to affect a deployed system, report it through the provider's disclosure channel before sharing sensitive details.
