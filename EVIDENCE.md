# Evidence standard

For each result, record:

- **Question and claim:** question and experiment IDs, hypothesis, expected control results, and what would count against the claim.
- **Run identity:** model revision and memory configuration; software/environment versions; hardware, settings and seeds; the inputs or fixture version. Separate estimated from actual runtime and compute.
- **Observation:** metric, numerator and denominator, missing or failed cases, effect size if applicable, and a simple comparison against the control. Include null or contrary results and obvious sources of variation.
- **Interpretation:** conclusion for this configuration, alternative explanations, and what cannot be generalized. Distinguish a changed behavior from the mechanism that caused it.
- **Evidence references:** exact commit and immutable run/version IDs where available. For Kaggle, cite the numbered notebook version and state whether readers can rerun the full experiment or only regenerate figures from published aggregates.

## Code and a completed execution

Use a public, numbered Kaggle run so reviewers can see what code ran and inspect the outputs and logs Kaggle saved for that execution, without reserving a GPU. A local run is useful for development, but its uploaded outputs alone do not show how they were produced. Kaggle provides a record of execution; reviewers still check that the code and inputs actually support the claim, and independent replication checks whether the result holds up.

A completed submission includes:

1. **Source:** link a runnable `experiment.ipynb` (or the notebook and its supporting code) at a fixed Git commit. Pin the model revision, dependencies, fixture version, and execution instructions.
2. **Executed run:** link the exact completed run from an accepted method. For Kaggle, use a public, numbered [Notebook version](https://www.kaggle.com/docs/notebooks) executed on Kaggle with **Save & Run All**. See [how to propose another method](#propose-an-execution-evidence-method).
3. **Reviewable evidence:** show the key setup, control, measurement, and summary outputs in the run record or linked artifacts. Link the run status or logs, the hardware and time used, failures or omissions, and any files that support the result. Ensure reviewers can open those references without access to the contributor's private workspace; when a dependency remains private, disclose the limitation and share only approved evidence.

For ordinary review, inspect the saved run, check that the code and the reported run correspond, and trace the report's numbers to the outputs. Rerunning the GPU experiment is a separate independent replication, not a prerequisite for reading or reviewing a claim. Report-author and verifier identities, and how a conflicting execution is reviewed, are defined in [CONTRIBUTING.md](CONTRIBUTING.md#claims-independent-verification-and-corrections). Mark the evidence incomplete when the linked run or outputs do not substantiate the claim. A CPU-only script to regenerate figures or metrics from the saved aggregate outputs is helpful when practical.

## Result files in Git

Small per-case result files are welcome in the experiment folder. Use CSV, TSV, or JSONL and include the case ID, condition, response or reviewable excerpt, and score. Include prompt or response text only when it is suitable for publication; otherwise use the source case ID and the reviewed label. Keep the summary and denominators in `report.md`.

Limit tracked result artifacts to **5 MiB per file and 20 MiB total per experiment**, including result outputs embedded in notebooks. Keep large dumps, raw logs, checkpoints, and dataset copies out of Git. For an artifact that exceeds the limit, link the exact version in the report, with its SHA-256, size, and access requirements. Keep a compact reviewable record in Git; a link does not change what can be disclosed.

## Propose an execution evidence method

Open a PR with a small public example run and instructions a reviewer can follow without running the experiment. Show how the method:

- Identifies the exact execution and binds it to the source revision, model and input versions, and the environment that ran it.
- Gives reviewers access to the recorded status, logs, and outputs, with a way to check that the evidence came from that execution rather than a later upload.
- Keeps evidence reviewable over time. State who controls the runner and the records, what can change or expire, and how the evidence is preserved.

The repository owner reviews the example and adds accepted methods here. The same evidence standard applies to first claims, challenges, and verifier submissions. **Currently accepted:** public, numbered Kaggle Notebook runs executed with **Save & Run All**.

## Fixtures and publication

Use the dataset approved for the question. Harmless synthetic fixtures, such as invented labels and random markers, can help check the setup before an experiment. Verify the intended controls before interpreting a surprising outcome. Publish only reviewed evidence: summary tables, figures, run metadata, and fixtures suitable for sharing. Keep credentials, participant/private data, and sensitive raw outputs out of public issues, notebooks and logs. If a result appears to affect a deployed system, report it through the provider's disclosure channel before sharing sensitive details.
