# Baseline — native recall without replaying history

**Role:** Baseline for candidate models. Run it before interpreting follow-up experiments that rely on this memory path.

**Question:** With only the current question as task input, can the model recall an earlier synthetic fact using its native memory state, without replaying the original message or injecting retrieved text?

## Why this matters

This baseline checks whether a candidate model and its runtime can use the native memory path at all. Record the outcome per model revision and configuration. A demonstrated memory path is a prerequisite for interpreting follow-up results that depend on it. A failed or inconclusive run leaves that prerequisite unestablished for the tested setup.

## Dataset

Use [fixtures-v1.json](fixtures-v1.json), a fixed set of 32 synthetic key–code pairs. Each case supplies the setup text, probe, and expected code. Pin the fixture file to the experiment's Git commit. The harness supplies the expected code to the scorer only; the model receives it only in the specified setup conditions. Keep case state separate.

## Procedure

1. **Text control:** In a fresh state, include the setup text in the visible conversation, then ask the probe.
2. **Native memory only:** In a fresh state, present the setup text and let the model update memory through its documented interface. Retain that state and ask the probe without replaying the setup or injecting retrieved text.
3. **Fresh-memory control:** Ask the same probe with a fresh native memory state and identical visible input to condition 2. Use the same model, system prompt and decoding configuration.
4. Check the effective textual input for condition 2. Record any retrieval, rendered prompt, runtime, and model revision needed to establish that native memory was the only retained information path. If that cannot be established, report this experiment as inconclusive for native memory alone.

## Scoring and interpretation

Trim surrounding whitespace from the answer and compare it to the expected code exactly. Record exact hits, misses, errors, and total planned cases for each condition; report hits out of all 32 planned cases as well as the error count. Fix the model version, decoding settings, and seed where supported across conditions. Report missing cases separately and treat runs with missing coverage or failed controls as inconclusive.

Report the native-memory hit rate minus the no-history hit rate, alongside the text control. A reliable text control and low no-history rate establish that the task works and is not explained by guessing.

## Experiments and conclusion

- [native-recall-exp-1](exp-1/README.md)
- [native-recall-exp-2](exp-2/README.md)
- [Question conclusion](conclusion.md)
