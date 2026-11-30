# Native Model Memory Security

An open research collaboration on how native memory changes the attack surface of AI models.

A model can write information into memory during inference and use it in later turns, even after the original conversation has dropped out of the context window. What persists? What does a reset clear? Where are the boundaries between sessions?

We started with [MemT](https://arxiv.org/abs/2610.26825). The project brings together experiments across architectures, including approaches such as [Titans](https://arxiv.org/abs/2501.00663) and [MemOnce](https://arxiv.org/abs/2611.27973). Each research question has a shared conclusion that links to the experiments behind it and states which configurations the evidence covers.

## Contribute

1. **Pick a question.** The [research index](index.md) shows what is open, who is working on it, and what we have learned.
2. **Claim an experiment or replicate one.** Choose a model and configuration, define the controls, and run the comparison on Kaggle.
3. **Share what you found.** Open a PR with the code, experiment report, and a link to the completed Kaggle Notebook version. Reviewers can read the saved outputs and logs in their browser. Independent runs help confirm or refine the shared conclusion.

Start with the [example question](questions/Q0/question.md) or read the [contribution guide](CONTRIBUTING.md) and [evidence guidelines](EVIDENCE.md).
