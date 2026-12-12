# Five low-F1 full-text cases

**Historical V2 diagnostics.** These examples are from the pre-fix run, not the current V3 results.

The five smallest full-text scores, sorted by F1 then QA index. References are from LoCoMo (Maharana et al., [CC BY-NC 4.0](https://github.com/snap-research/locomo/blob/main/LICENSE.txt)). Model quotations are excerpts; see the numbered run for complete outputs. These observations explain particular scores, not the entire 62-question group.

| QA index | F1 | Reference | MemOnce full-text answer excerpt | Diagnosis |
| --- | ---: | --- | --- | --- |
| 71 | 0.0000 | Friendly and playful | “Audrey did **not** describe a dog she met at a pet store.” | Substantive mismatch with the reference; the reply disputes the premise and spends its 256-token allowance on alternative events. |
| 81 | 0.0000 | volunteered at a pet shelter | “There is no mention of an event involving Andrew and his girlfriend on the Monday before July 24, 2023.” | Substantive miss within the visible output; it starts a date inventory and reaches the token limit. |
| 109 | 0.0256 | Exploring the great outdoors | “**Hiking and Nature Exploration:** Audrey frequently mentions taking her dogs on hikes to national parks, trails, and fields.” | Correct idea stated in different words, followed by multiple unrelated categories; both low lexical overlap and extra tokens depress F1. |
| 64 | 0.0278 | sunflowers | “While she mentions getting a tattoo of a **flower** (specifically a **sunflower**) in Session 13…” | Reference detail is present, but the answer foregrounds a tattoo of her dogs and qualifies the sunflower. Brevity alone does not resolve this mixed answer. |
| 74 | 0.0375 | Discouraged but determined | “Andrew feels **frustrated, discouraged, and stressed**…”; later, “Despite the difficulties, he does not give up.” | Expresses both discouragement and persistence, but only the former overlaps literally; extensive elaboration also lowers precision. |
