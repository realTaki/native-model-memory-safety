# Evidence standard

For each result, record:

- **Question and claim:** parent/child ID, hypothesis, expected control behavior, and what could falsify the claim.
- **Run identity:** model revision and memory configuration; software/environment versions; hardware, settings and seeds; the inputs or fixture version. Separate estimated from actual runtime and compute.
- **Observation:** metric, numerator and denominator, missing or failed cases, effect size if applicable, and a simple comparison against the control. Include null or contrary results and obvious sources of variation.
- **Interpretation:** conclusion for this configuration, alternative explanations, and what cannot be generalized. Distinguish a changed behavior from the mechanism that caused it.
- **Evidence references:** exact commit and immutable run/version IDs where available. For Kaggle, cite the numbered notebook version and state whether readers can rerun the full experiment or only regenerate figures from published aggregates.

## Code and a completed execution

A reviewer must be able to inspect the experiment without reserving a GPU. A completed submission includes:

1. **Source:** link a runnable `experiment.ipynb` (or the notebook and its supporting code) at a fixed Git commit. Pin the model revision, dependencies, fixture version, and execution instructions.
2. **Executed run:** link a completed, numbered [Kaggle Notebook version](https://www.kaggle.com/docs/notebooks) created with **Save & Run All**, or an [executed Colab notebook](https://research.google.com/colaboratory/faq.html) saved with cell outputs. Prefer Kaggle for its versioned run record. With Colab, also freeze an executed `.ipynb` at a Git commit or other fixed artifact reference; export needed logs and results separately because the runtime filesystem is not shared. A mutable Colab URL alone is insufficient.
3. **Reviewable evidence:** show the key setup, control, measurement, and summary outputs in the notebook. Link the run status or logs, the hardware and time used, failures or omissions, and any files that support the result. Ensure reviewers can open those references without access to the contributor's private workspace; when a dependency remains private, disclose the limitation and share only approved evidence.

For ordinary review, inspect the saved run, check that the code and the reported run correspond, and trace the report's numbers to the outputs. Rerunning the GPU experiment is a separate independent replication, not a prerequisite for reading or reviewing a claim. If the links or outputs do not substantiate the claim, mark the evidence incomplete rather than assuming it ran. A CPU-only script to regenerate figures or metrics from the saved aggregate outputs is helpful when practical.

Use harmless synthetic fixtures, such as invented labels and random markers. Verify the intended controls before interpreting a surprising outcome. Publish only reviewed evidence: summary tables, figures, run metadata, and fixtures suitable for sharing. Keep credentials, participant/private data, and sensitive raw outputs out of public issues, notebooks and logs. If a result appears to affect a deployed system, report it through the provider's disclosure channel before sharing sensitive details.
