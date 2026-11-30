# Q0: Persistence without replaying history

**Question:** Does an earlier fact still predictably affect a later answer when its original text is absent from the current prompt?

- **Q0-A:** Use one model and an invented label. Compare the same harmless question across original text in context, native memory with that text omitted, and a fresh no-history control.
- **Q0-B:** Independently replicate on a different architecture. Record whether retrieving internal representations is part of its normal inference path.

**Acceptable evidence:** Correctness counts for all conditions, model versions and memory settings, and verification that the exact historical text is absent from the prompt in the memory-only condition. An ambiguous or failing control makes the result inconclusive.

**Synthesis:** [Conclusion](conclusion.md).
