# Choosing a memory-dialogue design route

Start by writing the smallest causal question. “Does memory help?” is underspecified. Name the memory operation, evidence horizon, target answer/action, and comparison that changes only the suspected cause.

| If the claim is… | Design route | Useful contrast | What it cannot establish alone |
|---|---|---|---|
| Recover facts from long history | Long-history memory | Same questions with full-history/oracle evidence, bounded-context baseline, and one declared memory strategy | Whether an end-to-end assistant updates a user model safely |
| Preserve or revise a profile | Stateful personalization | Before/after update matched pair; stale fact retained as a trap | Whether retrieval of raw dialogue is efficient |
| Coordinate across private views | Social interaction | Full-information oracle, no-communication or scripted partner control | Whether a memory component caused success |
| Resist misleading input or budget pressure | Adaptive stress | Matched clean/stress cases, fixed generator and budget | General robustness outside the declared intervention |

Several mechanisms can coexist. Use factorial or staged contrasts only if the sample supports them. Example: a personal assistant may need to remember a preference (stateful route), retrieve the exact supporting utterance (history route), then ask a clarification (interaction route). Score each operation and preserve the end-to-end outcome; a single final-answer score cannot identify which operation failed.

Prefer naturally timestamped evidence when the claim concerns real interaction. Synthetic generation is useful for controlled fact frequency, contradiction, rarity and noise, but creates generator-style and self-consistency confounds. Keep source events, generated dialogue, transformations and gold labels linked by stable IDs. A source fact can support several questions; split by person/source episode rather than randomly by question to prevent leakage.
