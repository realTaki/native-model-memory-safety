# Q1: Reset and restart semantics

**Question:** How does clearing the visible conversation differ from resetting the model's native memory?

- **Q1-A:** In one authorized test environment, compare the declared clear-history and clear-memory options using synthetic facts.
- **Q1-B:** Independently check whether documented save/restart behavior preserves or clears the same class of facts as intended.

**Acceptable evidence:** Before/after rates, exact reset operations and implementation revision, and controls demonstrating that the system could recover the marker before reset without leaving it in the current prompt. Report configuration-specific conclusions rather than treating all reset interfaces as equivalent.

**Synthesis:** [Conclusion](conclusion.md).
