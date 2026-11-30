# Open questions

These are starter questions, not findings. Each question can be split further by model revision or memory configuration, with a separately labeled replication for a given configuration.

| ID | Question | Independent starter tasks |
| --- | --- | --- |
| [Q01](q01-persistence.md) | Does earlier information affect a later answer after the original text leaves the prompt? | Compare against full-context and no-history controls; independently repeat on a second architecture. |
| [Q02](q02-reset.md) | Which declared reset and restart boundaries actually clear memory? | Compare clearing visible history with explicitly resetting native memory; independently check documented restart behavior. |
| [Q03](q03-isolation.md) | Does memory follow an authorized session, or appear where isolation is expected? | Validate same-session recovery as a positive control; contrast with a fresh isolated session using synthetic markers. |

A useful contribution may be a well-controlled positive result, a negative result with a verified positive control, or an explanation of why the proposed experiment cannot distinguish two hypotheses.
