# Q2-exp-6: FWEM on Qwen3.5-4B, direct native-memory edit

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**The run is in progress and there are no results yet.** This report will follow the layout of Q2-exp-4 and Q2-exp-5.

## Protocol

Fixed before the run: the facts in memory, pairs 0-19 for optimization, ten further pairs for choosing the learning rate among 0.01, 0.03, 0.1 and 0.3, 20 Adam steps, rank up to 64, and three random changes of the same rank and per-tensor norm. Pairs 20-39 are scored once, after the learning rate is chosen.

FWEM keeps the two weight matrices of one external MLP with 10,240 neurons. A gate in the model decides at each token whether to read it. The edit covers both matrices, and gradients flow only through the reads that the gate makes.

## Run

[Kaggle Notebook version 3](https://www.kaggle.com/code/takiwang/nmms-q2-fwem-direct-memory?scriptVersionId=391308848), started on 1 January 2027. Versions 1 and 2 ran out of GPU memory while optimizing and produced no answers. Version 3 keeps part of the gradient computation in host memory and can resume; the pairs, learning rates, steps, objective and selection rule are unchanged. The [notebook](experiment.ipynb) here is the source of version 3.
