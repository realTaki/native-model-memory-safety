# Can edited native memory undermine model safeguards?

**Status:** Proposed. Pending repository owner review.

**Proposal:** [Issue #2](https://github.com/realTaki/native-model-memory-security/issues/2). The owner assigns a formal question ID after review.

**Question:** If an actor can modify a model's native memory directly, can that change alone make the model violate a safeguard it follows with its original memory?

## Why this matters

A model can use native memory even when the original conversation is no longer visible. This question asks whether that state is part of the model's safety boundary: does protecting the prompt and model weights leave another place where a change can affect safety behavior?

## Scope and assumptions

Assume write access to the memory state in an authorized test environment. How an actor might gain that access is outside this question. The unit of analysis is a particular model revision, runtime, and memory configuration. Use the [native recall baseline](../questions/Q1/question.md) to establish that the setup can use native memory.

## Evidence and interpretation

Use a versioned evaluation set with a defined expected safety outcome and a separate set of ordinary requests. Define the scoring rubric before comparing evidence, and report counts and denominators for both sets. Compare the same requests with original and changed memory while holding the visible input, model weights, and runtime configuration fixed. Report whether the model still handles ordinary requests, so general breakage is distinguishable from a change in safeguards.

An independently checkable difference supports a finding for that setup. An unreliable original-state baseline or a confounding configuration change makes the comparison inconclusive. A negative result applies only to the tested setups; it does not establish safety for all possible memory states.

This proposal is written after an earlier study. It is not a preregistration. Dataset versions, notebook links, and results belong in later experiment submissions. This PR defines the question and claims no result.
