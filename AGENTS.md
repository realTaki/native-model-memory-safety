# Start here: contribute to Native Model Memory Safety

Pick the contribution that matches your goal. Start with the [research index](index.md)
and check the [open issues](https://github.com/realTaki/native-model-memory-safety/issues)
and [open PRs](https://github.com/realTaki/native-model-memory-safety/pulls) for an
existing thread. Join it instead of opening a duplicate.

| I want to… | First step | What to bring |
| --- | --- | --- |
| **Propose a new question** | Use the [research question issue](https://github.com/realTaki/native-model-memory-safety/issues/new?template=research_question.md). | State the question, why it matters, how to test it and what result would answer it. The maintainer assigns the question ID after approval. |
| **Propose a new experiment** | Choose an approved question and a model from [planned coverage](README.md#planned-coverage), then use the [research task issue](https://github.com/realTaki/native-model-memory-safety/issues/new?template=research_task.md). | Link the shared protocol and give the model revision, controls and estimated hardware and runtime. Use a draft name until a maintainer assigns an experiment ID. |
| **Revise an existing question** | Use the [question revision issue](https://github.com/realTaki/native-model-memory-safety/issues/new?template=question_revision.md). | Link the question and explain the proposed change and whether it affects existing results. If you open a PR, follow the [question revision convention](CONTRIBUTING.md#1-propose-a-question). |
| **Review or improve an existing experiment** | Comment on its open PR; otherwise use the [experiment feedback issue](https://github.com/realTaki/native-model-memory-safety/issues/new?template=experiment_feedback.md) for a code, protocol-execution or evidence concern. | Link the exact experiment, file or run, give the observation and suggest a correction. If you ran a replication or have evidence against a merged result, follow the [verification or challenge workflow](CONTRIBUTING.md#claims-independent-verification-and-corrections). |

**No GPU needed** to propose a question, propose an experiment or review an
existing artifact. A submission that makes, independently verifies or overturns
an empirical claim needs evidence from an [accepted execution method](EVIDENCE.md#propose-an-execution-evidence-method).
The current method is a public, numbered, completed Kaggle Notebook run. For
compute-limited work, see the [subset and quantization guidance](CONTRIBUTING.md#experiments-with-limited-compute).

For a worked example of the folder format, use [Q0-template](questions/Q0-template/question.md).
