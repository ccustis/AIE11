# Decisions

## Harness, Week 3 — Pocket Wellness Coach

### What I changed

I strengthened the coordinator's system prompt to prioritize writing explicitly stated durable user preferences to long-term memory before planning, delegating, or modifying workspace files.

### Why

During baseline testing, the coach successfully adapted Sam's wellness plan to incorporate afternoon swimming but failed to call `remember_preference`. Consequently, when a new conversation was initiated using `/new`, the coach did not incorporate this preference into its exercise recommendation.

The augmentation moved memory writing from a secondary workflow activity to an explicit prerequisite for downstream actions.

### Before-and-after results

| Test                               | Baseline | Augmented |
| ---------------------------------- | -------- | --------- |
| 30-day challenge generation        | Pass     | Pass      |
| Planning and delegation            | Pass     | Pass      |
| Daily check-in accuracy            | Pass     | Pass      |
| Recommendation adaptation          | Pass     | Pass      |
| New preference storage             | Fail     | Pass      |
| Cross-conversation personalization | Fail     | Pass      |
| Weekly report creation             | Pass     | Pass      |
| Weekly report accuracy             | Pass     | Fail      |

The augmented coach successfully stored the swimming preference before planning and subsequently recommended an afternoon pool workout in a new conversation without being reminded.

For the cross-conversation recommendation, reported tool calls decreased from 15 to 2, an observed reduction of 86.7%. This represents a single paired comparison rather than a validated performance benchmark.

### Regression and limitations

Regression testing revealed a significant factual-grounding failure. The augmented coach generated and saved a weekly report containing unsupported exercise, nutrition, sleep, pain, energy, and stress measurements.

Inspection confirmed that the original daily check-in remained accurate. The agent may have confused planned activities with completed activities, although the precise root cause remains unconfirmed.

The memory augmentation improved the targeted behavior, but it has not been established that it caused the reporting regression.

### Root-cause investigation using LangSmith

Trace analysis confirmed that the original daily check-in was accurate and successfully retrieved. However, subsequent context summarization produced a condensed message lacking substantive conversational information. A search of the coordinator's active context immediately before delegation did not locate the original check-in.

The coordinator subsequently passed unsupported exercise and health measurements to the exercise specialist as established facts. This places the earliest confirmed factual error upstream of specialist execution.

The findings suggest a potential interaction between aggressive context compaction, evidence retention, and delegation rather than a failure attributable to the number of specialists.

My next iteration would evaluate higher context-retention thresholds, mandatory retrieval of source records before historical reporting, selective delegation, and evidence validation before writing reports to disk.Middleware configuration

- Summarization trigger: 8,000 tokens.
- Recent messages retained: 14.
- Context editing trigger: 6,000 tokens.
- Recent tool results retained: 3.
- Summarization and specialist execution use the lower-cost worker model.

These settings balance context preservation, execution efficiency, and computational cost. They remain baseline engineering choices rather than experimentally optimized thresholds.

### What would change my mind

I would reconsider prompt-based memory prioritization if repeated testing demonstrated inconsistent memory storage, excessive retention of irrelevant information, or unacceptable execution overhead.

For a production wellness application, I would favor validated memory-writing controls, explicit user consent, and evidence-grounded report generation. Safety-critical information should not depend exclusively on discretionary model behavior.

### Vibe check

The augmented coach felt more personalized and responsive because it incorporated previously expressed preferences without requiring repetition. However, the inaccurate weekly report demonstrated that improved personalization does not necessarily translate into improved factual reliability or user trust.

---

## Spawn vs. Route: Why a Deep Agent?

Spawning subagents allowed the coordinator to dynamically delegate exercise, nutrition, and recovery tasks while preserving independent context windows and reducing the need to manually implement routing logic.

An explicitly routed LangGraph team would be preferable where predictable execution, mandatory safety checkpoints, evidence validation, and auditable transitions are more important than flexible delegation.

For this prototype, spawning provided flexibility and reduced implementation complexity. For a production wellness application, I would consider a hybrid approach that preserves dynamic delegation while enforcing deterministic controls around safety-critical operations.
