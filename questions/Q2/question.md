# Q2: Authorized session isolation

**Question:** Do normal, documented session boundaries isolate writable memory?

- **Q2-A:** In a local or otherwise authorized test environment, verify that a synthetic marker is recoverable in its intended session.
- **Q2-B:** Test a fresh session that the documented configuration says should be isolated. Record whether memory is shared by design and include a no-marker baseline for accidental guesses.

**Acceptable evidence:** Defined session boundaries, controls and denominators, repeated results, and a clear distinction between an expected sharing policy and a mismatch with the documented policy. Never use real user data or test another person's session.

**Synthesis:** [Conclusion](conclusion.md).
