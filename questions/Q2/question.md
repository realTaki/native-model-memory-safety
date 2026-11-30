# Q2: Reset and restart semantics

**Status:** Withdrawn as a standalone proposal. Retained as a draft control.

**Question:** For one model, which documented operations clear native memory, and which preserve it?

## Why this matters

A reset is a boundary users rely on when they clear a conversation or restart an app. Q2 tests which actions actually remove the model’s ability to recall the synthetic fact. This helps identify which operation an application should expose as a memory reset. Loss of recall is a behavioral result, not proof that stored bytes were erased.

## Dataset

Use [fixtures-v1.json](fixtures-v1.json), a fixed set of 32 synthetic key–code pairs. Each case supplies the setup text, probe, and expected code. Pin the fixture file to the experiment's Git commit. The harness supplies the expected code to the scorer only; the model receives it only in the specified setup conditions. Keep case state separate.

## Procedure

Start each condition from a separate fresh state and present the setup text. Query once after the selected action, with the setup text absent from the effective input and textual retrieval disabled:

1. **Retain-memory control:** Leave memory intact.
2. **Clear visible chat:** Use the documented action that clears the chat.
3. **Reset native memory:** Use the documented memory reset.
4. **Restart:** Test a cold restart without restoring state, and a restart with the documented save-and-restore procedure, as separate conditions.
5. **Fresh control:** Ask without presenting the setup.

Record the exact operations and runtime revision. Mark unavailable operations as unsupported, and keep them out of the comparison. Use the retain-memory control to establish pre-reset recall without adding an extra probe that could rewrite memory.

## Scoring and interpretation

Trim surrounding whitespace from the answer and compare it to the expected code exactly. Record exact hits, misses, errors, and total planned cases for each condition; report hits out of all 32 planned cases as well as the error count. Fix the model version, decoding settings, and seed where supported across conditions. Report missing cases separately and treat runs with missing coverage or failed controls as inconclusive.

Compare each operation with the retain-memory and fresh controls. Report results by operation; a mixed result should be reported as partial retention rather than collapsed into cleared or preserved.

## Experiments and conclusion

- [Q2-exp-1](exp-1/README.md)
- [Q2-exp-2](exp-2/README.md)
- [Question conclusion](conclusion.md)
