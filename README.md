# Native Model Memory Security

An open research collaboration on how native memory changes the attack surface of AI models.

When a model can carry earlier experience forward in writable memory, it no longer has to replay all of the original dialogue text. This changes what we need to trust: which information persists, where it is isolated, and what a reset actually clears.

**The goal is to answer research questions, not rank models.** MemT is a starting point, not the project boundary. Contributors can independently run an experiment on their own hardware, reproduce a result, or challenge an explanation. We combine those results into conclusions that say where the evidence applies and where it does not.

## Scope

By *writable native model memory*, we mean memory integrated into model execution that can change at inference time, carry information across turns, and influence later outputs without replaying the original historical text. A model can still read the current prompt or retrieve compact internal representations. Static knowledge in pretrained weights, longer attention windows, and external text retrieval alone are not what we mean by native memory; they can make useful controls.

First references: [MemT-1.0](https://arxiv.org/abs/2610.26825), [Titans](https://arxiv.org/abs/2501.00663), and [MemOnce](https://arxiv.org/abs/2611.27973). Terms and memory boundaries differ across implementations; record the exact configuration under test.

## Start here

- [Research index: questions, status, and conclusions](index.md)
- [How to break down, claim, run, and review a task](CONTRIBUTING.md)
- [Evidence and reporting guidelines](EVIDENCE.md)
- [Confirmed research integrity findings](INTEGRITY.md)

Each question has a detailed definition (`question.md`), one folder per experiment (`exp-x/`) with its own progress and results in `report.md`, and one question-level synthesis in `conclusion.md`.

A good first contribution is one bounded run or independent replication that changes what we know about an open question. A well-controlled null result counts. Use models and environments you are authorized to test, and use synthetic data for shared experiments.

This is a local draft for review before publication.
