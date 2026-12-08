# Pocket Wellness Coach — Harness Architecture

## Week 3 Technical Challenge

### Christine Custis | AI Makerspace | AIE11

```mermaid

flowchart TD

    U["User Request — Interactive CLI"]

    C["Wellness Coordinator<br/>gpt-5.6-sol"]

    D{"New durable preference?"}

    W["AUGMENTATION<br/>remember_preference"]

    R["Recall User Preferences"]

    M[("Semantic InMemoryStore<br/>User-specific namespace<br/>1536-dimensional embeddings")]

    P["Pillar 1 — Planning<br/>TodoListMiddleware"]

    T["Pillar 3 — Delegation<br/>task tool"]

    E["Exercise Specialist<br/>gpt-5.4-mini"]

    N["Nutrition Specialist<br/>gpt-5.4-mini"]

    S["Recovery Specialist<br/>gpt-5.4-mini"]

    K["Knowledge Sources<br/>Local Wellness Guide<br/>Tavily Web Search"]

    SK["Skills Library<br/>Meal Planner<br/>Wellness Assessment"]

    CM["Pillar 2 — Context Management<br/>Summarization: 8000 tokens<br/>Retain 14 messages<br/>Context editing: 6000 tokens<br/>Retain 3 tool results"]

    F[("Sandboxed Workspace<br/>Plans, Check-ins, Reports<br/>Conversation History")]

    V["Coordinator Synthesis"]

    O["Final User Response"]

    L["LangSmith Observability<br/>Traces, Tool Calls, Latency"]

    X["IDENTIFIED RELIABILITY RISK<br/>Context loss and unsupported facts<br/>during delegation and reporting"]

    U --> C

    C --> D

    D -->|Yes| W

    D -->|No| R

    W --> M

    W --> R

    M <--> R

    R --> P

    P --> T

    T --> E

    T --> N

    T --> S

    E --> V

    N --> V

    S --> V

    E <--> K

    N <--> K

    S <--> K

    C <--> SK

    C <--> CM

    CM <--> F

    V --> F

    V --> O

    C -.-> L

    T -.-> L

    CM -.-> L

    CM -.-> X

    X -.-> V

    classDef coordinator fill:#17365D,color:#FFFFFF,stroke:#17365D

    classDef memory fill:#DCFCE7,color:#14532D,stroke:#16A34A

    classDef planning fill:#DBEAFE,color:#1E3A8A,stroke:#2563EB

    classDef delegation fill:#EDE9FE,color:#4C1D95,stroke:#7C3AED

    classDef context fill:#FEF3C7,color:#78350F,stroke:#D97706

    classDef support fill:#F1F5F9,color:#334155,stroke:#64748B

    classDef risk fill:#FEE2E2,color:#991B1B,stroke:#DC2626

    class C,V coordinator

    class D,W,R,M memory

    class P planning

    class T,E,N,S delegation

    class CM,F context

    class U,O,K,SK,L support

    class X risk

```

## The Four Pillars

| Pillar | Implementation |

|---|---|

| Planning | TodoListMiddleware and write_todos |

| Context Management | FilesystemBackend, SummarizationMiddleware, ContextEditingMiddleware |

| Delegation | Three specialized subagents with independent context windows |

| Memory | Semantic InMemoryStore with remember and recall tools |

## Measured Augmentation

Memory writing is prioritized before planning, delegation,

or file modification whenever the user explicitly provides

a new durable preference.

- Before: Afternoon swimming preference was not stored or recalled.

- After: Preference was stored and recalled across conversations.

- Reported tool calls for the recall test decreased from 15 to 2.

## Identified Reliability Risk

LangSmith trace analysis confirmed that accurate source data

was retrieved, but unsupported measurements subsequently

appeared in the coordinator's delegation instructions.

Context compaction is a suspected contributing factor,

although causality has not been established.

Future improvements should include selective delegation,

mandatory source verification, and evidence validation

before writing historical reports.

## Architecture Notes

- Memory survives new conversations within the same running

  process, but not application restarts.

- The diagram illustrates the intended workflow rather than

  a deterministic execution sequence.

- Middleware operates throughout execution.

- Specialist delegation is selected dynamically by the coordinator.

- The memory augmentation is prompt-based, not programmatically enforced.

- This application is an educational prototype, not a

  production-ready healthcare system.