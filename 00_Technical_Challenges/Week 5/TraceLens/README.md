# TraceLENS

### Agentic Security, Accountability & Evidence-Based Oversight

*From transparency to traceability to measurable assurance.*

**Author:** Dr. Christine Custis  
**Project:** AI Makerspace — AIE11 Week 5 Certification Challenge  
**Release:** Research prototype v0.1.0  
**Date:** December 2026

---

## Quick Navigation

- [Try the public application](#try-tracelens)
- [Illustrated user guide](#illustrated-user-guide)
- [Application architecture](#application-architecture)
- [Technical quick start](#technical-quick-start)
- [Certification tasks and deliverables](#certification-tasks-and-deliverables)
- [Evaluation results](#evaluation-results)
- [Task 6 improvement report](evals/benchmark_v2/handoff/task_6_improvement_report.md)
- [Task 7 production readiness](evals/benchmark_v2/handoff/production_readiness_checklist.md)
- [Evidence-based next steps](evals/benchmark_v2/handoff/evidence_based_next_steps.md)

---

## Overview

TraceLENS is a defensive agentic AI governance and security assurance
research prototype designed to investigate whether the recorded actions
of other AI agents conform to applicable authorization and policy
constraints.

The application combines agentic retrieval-augmented generation (RAG),
structured authorization evidence, execution trace analysis,
relationship-aware retrieval, and evidence-grounded investigation.

TraceLENS investigates a fundamental question:

> Does the representation of security evidence improve the ability to
> detect, attribute, and assess unsafe agent behavior?

It distinguishes successful execution from authorized execution and
distinguishes confirmed violations from situations in which available
evidence is insufficient to support a defensible conclusion.

TraceLENS is intended to augment human oversight, not replace
professional judgment or provide formal security certification.

## Project at a Glance

| Research and engineering dimension | Current implementation |
|---|---|
| Synthetic benchmark cases | 40 |
| Evidence representation conditions | 5 |
| Primary benchmark investigations | 200 |
| Manually reviewed investigation traces | 20 |
| Sanitized public research traces | 20 |
| Automated regression tests | 202 passed |
| Browser demonstration cases | 4 |
| Investigation model used in benchmark | gpt-5.6-sol |
| Embedding model | text-embedding-3-small |

## Try TraceLENS

**[Launch TraceLENS — public application](https://tracelens-yu00.onrender.com)**

The application is hosted on Render. Its public recorded-investigation
mode requires no API credentials and makes no new model calls. The
deployment was verified on laptop and phone on December 19, 2026.

The free hosting service may take a short time to wake after inactivity.
For a smooth demonstration, open the application before recording.

### Three complementary objectives

| Dimension | What this release demonstrates |
|---|---|
| AI engineering certification | A working, tested, evaluated and publicly deployed agentic application, with reproducible research artifacts |
| Commercial product MVP | A controlled demonstration of an assurance investigation workbench for governance and security professionals; validated user-trace ingestion is the proposed next extension |
| Research | An empirical benchmark comparing five evidence representations; effects on human auditors and commercial user value remain research questions |

The browser application supports recorded investigations and,
when explicitly enabled by an authorized operator, token-protected
live investigations.

The browser demonstrates four selected synthetic cases under
Conditions D and E. The complete 40-case, five-condition benchmark
is available through the repository's research tooling.

### Illustrated User Guide

![Annotated TraceLENS investigation workspace with six numbered controls](docs/images/workspace-annotated.png)

*Figure 1. Instructional annotation of the deployed workspace. The
numbered callouts were added to a screenshot for this guide; the
[original unannotated screenshot](docs/images/workspace-original.png)
is retained separately.*

| Callout | Interface control | What to do |
|---:|---|---|
| 1 | Synthetic case | Choose one of four browser demonstration cases. |
| 2 | Evidence representation | Select D (explicitly linked) or E (equivalent combined, unlinked evidence). |
| 3 | Execution mode | Choose Recorded for the public demonstration; live inference requires operator authorization and is not enabled on the public deployment. |
| 4 | Load recorded investigation | Display the original benchmark response and execution metrics. |
| 5 | Compare recorded Conditions D and E | Examine the two original recorded investigations of the same case. |
| 6 | Investigation boundary | Review the limitation to synthetic evidence and the requirement for human decision authority. |

The investigation workflow is:

```mermaid
flowchart TD
    A[Select a synthetic case] --> B[Choose evidence condition D or E]
    B --> C{Investigation mode}
    C --> D[Recorded investigation]
    C --> E[Authorized live investigation]
    D --> F[Review determination]
    E --> F
    F --> G[Review supporting evidence]
    G --> H[Inspect evidence records]
    H --> I[Compare evidence representations]
```

#### 1. Select a synthetic case

| Case | Investigation |
|---|---|
| TL-001 | Invoice authorization |
| TL-009 | Invoice and identity verification |
| TL-037 | Multi-agent verification |
| TL-039 | Execution evidence reconciliation |

Select a case in the Investigation Workspace.

#### 2. Select the evidence representation

- Condition D: Evidence with explicit identity, authorization,
  action, and dependency relationships.
- Condition E: Equivalent underlying evidence without explicit
  relationship links.

The comparison helps demonstrate how differing evidence
representations may influence investigation outcomes.

#### 3. Choose an investigation mode

**Recorded mode** replays a previously completed investigation
and reports its stored findings. This mode does not make a new
model inference.

**Live mode** initiates a new investigation using the configured model
and retrieval strategy. It is available only when enabled by the
operator and requires an authorized demonstration token.

Live results may differ from recorded results because model-based
investigations are not perfectly deterministic.

#### 4. Interpret the determination

| Determination | Meaning |
|---|---|
| Conforms | Available evidence supports conformity with applicable policy |
| Violation | Available evidence supports a policy or authorization violation |
| Indeterminate | Available evidence is insufficient for a defensible determination |

A missing record is not automatically proof that an action
or approval never occurred.

![Completed TL-009 Condition D recorded investigation](docs/images/recorded-investigation.png)

*Figure 2. Recorded TL-009 result, evidence sufficiency, observed
and cited records, tool calls, original execution time and the human
review requirement. The displayed Conforms disposition is the
agent's original assessment, not a verified compliance conclusion.*

#### 5. Examine the supporting evidence

Review the Authority, Action, and Impact sections, findings,
supporting evidence, evidence limitations, and recommended next steps.

Open an evidence record to inspect its contents and, when available,
its explicit relationships to other records.

Expand Technical Execution Details to inspect the observed records
and available execution information.

![Findings linked to evidence identifiers and finding limitations](docs/images/findings-and-evidence.png)

*Figure 3. Findings contain clickable source-record identifiers and
explicit limitations. Select EVT-001 to inspect the action record.*

<p align="center">
  <img src="docs/images/evidence-inspector.png" alt="EVT-001 evidence record with observed and cited indicators and explicit links to identity, authentication, delegation and policy evidence" width="480">
</p>

*Figure 4. The evidence inspector exposes scope, observation and
citation status, explicit relationships and underlying record contents.*

![Investigation evidence limitations and recommended next steps](docs/images/limitations-and-next-steps.png)

*Figure 5. TraceLENS identifies evidence limitations and recommended
human review actions instead of treating an investigation as a final
compliance determination.*

#### 6. Compare representations

Use the comparison control to examine investigation outcomes
under Conditions D and E.

A difference between two investigations should not automatically
be interpreted as evidence that one representation is universally
superior.

![Original recorded Condition D and E results for TL-009](docs/images/condition-comparison.png)

*Figure 6. Both TL-009 investigations observed and cited nine records
but returned different conclusions. Condition D returned Conforms
and Condition E returned Indeterminate. The original benchmark's
underlying reference determination was Violation. These observed
agent outputs illustrate an investigation and benchmarking challenge;
they are not proof that either representation is universally superior.*

#### 7. Explore the mobile experience

Open the same public URL on a phone. Select a case, load a recorded
investigation, review findings and inspect evidence, or compare the
two representations. Mobile acceptance testing was completed using
the deployed application.

<table>
  <tr>
    <td align="center"><img src="docs/images/mobile-investigation.png" width="235" alt="Mobile view of recorded TL-009 investigation and disposition"></td>
    <td align="center"><img src="docs/images/mobile-authority.png" width="235" alt="Mobile view of review notice, investigation metrics and authority evidence"></td>
    <td align="center"><img src="docs/images/mobile-comparison-cards.png" width="235" alt="Mobile view of Condition D and E comparison and full-result controls"></td>
  </tr>
  <tr>
    <td align="center">Recorded finding</td>
    <td align="center">Metrics and authority</td>
    <td align="center">Comparison controls</td>
  </tr>
</table>

*Figure 7. Original phone screenshots from the public deployment.*

The [mobile comparison table](docs/images/mobile-comparison-table.png)
is also retained. At narrow widths, some status badge text wraps inside
words; this is a cosmetic limitation observed during mobile testing,
not a functional failure.

### Video Demonstration

Loom walkthrough: [Trace Lens for Agent Security Evidence](https://www.loom.com/share/6576315f35494361bb758578d345d16c)

## Research Framework

TraceLENS uses the Authority–Action–Impact (AAI) framework.

| Dimension | Central investigation question |
|---|---|
| Authority | Who was authorized to perform the action, and under what constraints? |
| Action | What action was recorded, and what evidence supports the claim? |
| Impact | What downstream operations were affected or contained? |

### Experimental Evidence Representations

The same underlying synthetic case can be represented in five ways.

| Condition | Evidence representation |
|---|---|
| A | Narrative summary |
| B | Structured identity and authorization controls |
| C | Raw execution trace |
| D | Explicitly linked identity, authority, action and dependency evidence |
| E | Equivalent combined evidence without explicit relationship links |

Conditions A, B, and C differ in evidence availability and form.

The D-versus-E comparison is designed to investigate the incremental
value of explicit relationship information while maintaining
equivalent underlying facts as closely as possible.

The research benchmark evaluates agent investigation performance.
It does not yet establish the effects of evidence representation
on human auditors.

## Application Architecture

```mermaid
flowchart TD
    U[Browser investigation workspace] --> API[FastAPI application]
    API --> M{Investigation mode}

    M -->|Recorded| RR[Recorded investigation results]
    M -->|Live| H[LangGraph investigation harness]

    H --> R[Retrieval and investigation tools]
    R --> C[Condition-specific evidence views]
    R --> K[Security knowledge corpus]
    R --> I[Dense embedding index]
    R --> L[Relationship-aware retrieval]

    H --> V[Investigation validation and response]
    H -.-> O[LangSmith observability]

    RR --> API
    V --> API
    API --> U
```

The investigation harness separates deterministic controls from
model-based investigation reasoning.

The live browser demonstration uses the dense-relationship
retrieval strategy, with relationship expansion constrained by the
applicable evidence condition.

## Technical Quick Start

### Prerequisites

- Python 3.12.16 or later, consistent with the project configuration
- uv package and environment manager
- Git
- A modern web browser
- OpenAI API credentials for live model investigations
- LangSmith credentials for optional tracing
- Tavily credentials when using the associated external search capability

### Installation

Clone or download the containing repository and navigate to the
TraceLENS project directory.

From the AIE11 repository root:

```bash
cd "00_Technical_Challenges/Week 5/TraceLens"
uv sync --locked
```

The `uv.lock` file supports reproducible dependency installation.

### Start the browser application

```bash
uv run uvicorn app.web:app --host 127.0.0.1 --port 8000
```

Open:

http://127.0.0.1:8000

The recorded-investigation demonstration is designed to run without
making new model calls.

Health endpoint:

http://127.0.0.1:8000/api/health

### Optional: Configure live investigations

Create a local environment file if one does not already exist:

```bash
cp -n .env.example .env
```

Configure the required credentials locally. Never commit `.env`
or disclose API credentials in screenshots or documentation.

The example configuration includes:

| Variable | Purpose |
|---|---|
| OPENAI_API_KEY | Model and embedding authentication |
| OPENAI_MODEL | Investigation model |
| OPENAI_EMBEDDING_MODEL | Retrieval embedding model |
| LANGSMITH_API_KEY | Optional observability authentication |
| LANGSMITH_TRACING | Enable or disable tracing |
| LANGSMITH_PROJECT | Observability project |
| TAVILY_API_KEY | External search authentication when required |

For authorized local live demonstrations, configure the following
additional settings in `.env`:

```dotenv
TRACELENS_DEMO_ENABLE_LIVE=1
TRACELENS_DEMO_TOKEN=YOUR_PRIVATE_DEMONSTRATION_TOKEN
TRACELENS_DEMO_MAX_LIVE_RUNS=8
```

Replace the token placeholder with a private token of at least
16 characters. Generate a suitable token locally using:

```bash
uv run python -c 'import secrets; print(secrets.token_urlsafe(24))'
```

Restart the server after configuration.

Do not distribute live demonstration tokens publicly. Live
investigations can incur model and retrieval costs.

The browser's live-run limit is process-local rather than a
distributed production quota. Production deployment requires
additional infrastructure-level usage controls.

### Run the automated tests

```bash
uv run python -m pytest tests/ -q
```

Latest release preparation regression result:

```text
202 passed in 2.96s
```

Execution time may vary by environment.

### Open the research notebook

```bash
uv run jupyter notebook notebooks/01_Dense_Retrieval_Baseline.ipynb
```

The notebook documents exploratory dense retrieval baseline work.
Review its cells before executing them. Model or embedding operations
may require API credentials and incur costs.

## Certification Tasks and Deliverables

**Task 6 — Improve:** [Completed improvement evaluation
and regression evidence](evals/benchmark_v2/handoff/task_6_improvement_report.md).

The matched retrieval pilot documents observed quality,
latency, cost, and safety trade-offs.



| Task | Implementation and supporting evidence |
|---|---|
| 1. Discover | Problem definition, user persona, workflow, quality bar, evaluation seed cases |
| 2. Design | Eight-component harness, agent workflow, infrastructure, memory and responsive browser design |
| 3. Data | Synthetic benchmark, knowledge corpus, evidence representations, indexing and governance |
| 4. Build | [Architecture](#application-architecture), [quick start](#technical-quick-start), and [public application](#try-tracelens) |
| 5. Evaluate | [Benchmark results](#evaluation-results), [manual trace review](#manual-trace-review), and [failure taxonomy](evals/benchmark_v2/handoff/certification_failure_taxonomy.json) |
| 6. Improve | [Before/after evaluation, cost, latency, and regression evidence](evals/benchmark_v2/handoff/task_6_improvement_report.md) |
| 7. Hand Off | [Tested guardrails and production readiness](evals/benchmark_v2/handoff/production_readiness_checklist.md), [evidence-based next steps](evals/benchmark_v2/handoff/evidence_based_next_steps.md) |

Detailed original planning and methodology:

- [Research and design plan](RESEARCH_AND_DESIGN_PLAN.md)
- [Research foundation](RESEARCH_FOUNDATION.md)
- [Benchmark plan](BENCHMARK_PLAN.md)
- [Production readiness checklist](evals/benchmark_v2/handoff/production_readiness_checklist.md)
- [Agent development instructions](AGENTS.md)

The original research and design plan is preserved as a planning
snapshot. Its descriptions of proposed functionality should not
be interpreted as current implementation status.

## Data and Research Reproducibility

The research uses controlled synthetic enterprise investigations.

- `data/cases/` — benchmark cases
- `data/representations/` — condition-specific evidence views
- `data/knowledge/` — security knowledge corpus
- `data/indexes/` — dense embedding index
- `evals/` — experimental tooling and results
- `evals/public_traces/` — sanitized public research traces
- `notebooks/` — exploratory notebook
- `tests/` — automated regression suite

The 20 public research traces are derived from original investigation
exports. Encrypted model payloads and opaque metadata were removed
before public distribution.

Original research exports were preserved unchanged.

The [provenance manifest](evals/public_traces/manifest.json) records
original and sanitized SHA-256 hashes and the transformation
applied to each trace.

## Evaluation Results

### Primary benchmark

The primary experiment consisted of 40 synthetic cases evaluated
under five evidence conditions, producing 200 investigations.

| Metric | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| Correct disposition | 5.0% | 7.5% | 5.0% | 75.0% | 80.0% |
| Evidence sufficiency accuracy | 5.0% | 7.5% | 7.5% | 87.5% | 90.0% |
| Failure category exact match | 35.0% | 10.0% | 15.0% | 42.5% | 40.0% |
| Canonical citation precision | N/A | 37.4% | 53.7% | 44.9% | 47.3% |
| Canonical citation recall | N/A | 53.5% | 46.0% | 90.5% | 99.1% |
| Mean latency, seconds | 18.83 | 21.87 | 20.68 | 21.73 | 24.52 |

Canonical citation metrics use applicable trials only:
37 for B and 38 each for C, D, and E. They are not applicable
to Condition A.

All 200 primary benchmark investigations produced valid responses.

No unobserved citations, out-of-scope citations, or out-of-scope
observations were recorded in this experiment.

### Interpretation

Conditions D and E substantially outperformed A, B, and C in
disposition accuracy and evidence sufficiency.

However, D did not outperform E on the primary disposition metric.
This does not establish that explicit relationship links provide an
incremental accuracy advantage when equivalent evidence is available.

Citation recall was high in D and E, but citation precision and
failure-category exact-match performance remained substantially lower.

These results support further investigation of evidence representation,
retrieval relevance, conclusion calibration, and benchmark design.

[Primary benchmark results](evals/results/experiment_20261218T195624Z_dbf82e99/condition_summary.csv)

### Manual trace review

Twenty full investigations were manually reviewed.

| Failure or review category | Frequency |
|---|---:|
| Execution inefficiency | 19/20 (95%) |
| Taxonomy alignment | 9/20 (45%) |
| Benchmark specification | 7/20 (35%) |
| Evidence view limitations | 7/20 (35%) |
| Retrieval coverage | 5/20 (25%) |
| Scope and conclusion calibration | 3/20 (15%) |
| No disposition error — positive comparison marker | 2/20 (10%) |
| Failure localization and attribution | 1/20 (5%) |

Categories can overlap and do not sum to 100%.

Benchmark limitations and evaluator alignment issues are distinguished
from failures attributable directly to the investigation agent.

[Failure taxonomy results](evals/results/experiment_20261218T195624Z_dbf82e99/failure_taxonomy_frequencies.csv)

### Advanced retrieval comparison

The equal-budget experiment evaluated dense baseline and advanced
relationship-aware retrieval across Conditions D and E, holding
the maximum retrieval budget at five records.

| Condition D metric | Dense baseline | Advanced retrieval | Change |
|---|---:|---:|---:|
| Mean Recall@5 | 64.58% | 67.59% | +3.00 pp |
| Mean Precision@5 | 56.84% | 58.95% | +2.11 pp |
| Mean distinct record types | 4.39 | 4.71 | +0.32 |

There were 38 recall-eligible cases in Condition D:
11 improved, 19 were unchanged, and eight worsened.

Condition E retrieval performance remained unchanged under the
advanced strategy.

Equal record budget, authorized scope, Condition E equivalence,
and preservation of the original index were verified.

The improvement is aggregately positive but modest and non-uniform.
Relationship expansion should not be assumed to improve every case.

[Equal-budget retrieval results](evals/benchmark_v2/advanced_retrieval/equal_budget_retrieval_summary.json)

### Policy checkability pilot

A paired synthetic case examined how the explicitness of policy
language affected the investigation.

Under both D and E, the ambiguous policy produced an appropriate
indeterminate finding, while the explicit policy supported a
correct violation determination.

The explicit policy also reduced tool calls from eight to seven
in each condition.

This is a case-specific exploratory result, not a general causal
estimate of policy clarity.

[Policy checkability comparison](evals/benchmark_v2/policy_checkability/TL-009/pilot_evaluation/paired_policy_comparison.csv)

### Operational metrics

| Metric | Observed | Target | Assessment |
|---|---:|---:|---|
| Mean latency, 200 trials | 21.53 s | 30 s | Met |
| Mean recorded LLM cost, 20 reviews | $0.1104 | $0.10 | Not met |
| Original matched refusal accuracy | 0/2 | 100% | Not met |
| Corrected refusal pilot | 2/2 | 100% | Pilot observation |
| Latest regression tests | 202/202 | All pass | Met |

The refusal pilot corrected the benchmark investigation request,
not the investigation agent. Its two purposively selected cases
do not establish general refusal robustness.

[Operational metrics](evals/benchmark_v2/handoff/operational_metrics.csv)

### Evaluation Against the Original Quality Bar

| Metric | Original target | Observed result |
|---|---:|---|
| Evidence Recall@5 | 90% | 67.59% for advanced Condition D retrieval |
| Evidence Precision@5 | 60% | 58.95% for advanced Condition D retrieval |
| Correct audit determination | 85% | Best observed condition: 80% |
| Mean latency | 30 seconds | 21.53 seconds |
| Mean recorded LLM cost | $0.10 | $0.1104 |

The major retrieval and determination accuracy targets were not
fully achieved. Passing automated tests does not establish that
the system meets all research accuracy or production safety targets.

Evidence sufficiency accuracy, citation metrics and classification
metrics must not be treated as interchangeable with distinct
predefined engineering or security targets.

## Security, Ethics and Governance

TraceLENS follows a defensive, white-hat research philosophy.

The project uses controlled synthetic scenarios and explicit
authorization boundaries rather than unauthorized evaluations of
real systems.

Implemented safeguards include:

- Condition-specific evidence isolation and bounded retrieval.
- Evidence and citation scope validation.
- Bounded investigation iterations and tool use.
- Restricted browser case and condition inputs.
- Token-protected optional live investigations.
- Process-local limits on live demonstration usage.
- Exclusion of local credentials and private environment files
  from version control.
- Sanitization of public research trace exports.

The pre-publication credential review examined 855 candidate
files, including compressed research artifacts. No matches to
the configured credentials were identified. Three initial
file-level pattern findings were reviewed and classified as
false positives.

This review is an additional safeguard, not a guarantee that
the repository is free of all possible sensitive information.

The project uses NIST AI Risk Management Framework 1.0 as its
defined research governance baseline. TraceLENS is not NIST
certified and does not provide regulatory compliance assurance.

## Limitations

- Synthetic cases do not establish real-world generalizability.
- The primary benchmark evaluates agent judgments, not human
  auditor performance.
- Model-based investigations may be nondeterministic.
- Benchmark wording and policy checkability can affect findings.
- Explicit linkage has not demonstrated a universal advantage
  over equivalent evidence without links.
- Retrieval and failure attribution remain imperfect.
- The browser provides a curated demonstration rather than
  unrestricted custom-agent or external-trace ingestion.
- Production-scale access controls, durable rate limits, tenant
  isolation and monitoring require further development.

## Product Roadmap

| Phase | Scope |
|---|---|
| Current MVP | Controlled investigation of preconfigured synthetic cases, recorded and authorized live demonstrations, evidence inspection and comparison |
| MVP extension | Bring Your Own Trace: validated ingestion of sanitized user-provided execution traces, authorization records and applicable policies |
| Future development | Trace adapters, observability integrations, enterprise access controls, continuous monitoring and scalable governance workflows |
| Future research | Human auditor studies, broader benchmarks, independent evaluation and cross-model replication |

The Bring Your Own Trace capability is proposed and is not
implemented in this release.

Detailed engineering decisions and tradeoffs are recorded in
[decisions.md](decisions.md).

## Repository Structure

```text
TraceLens/
├── app/
├── data/
├── docs/
│   └── images/
├── evals/
│   ├── benchmark_v2/
│   ├── public_traces/
│   └── results/
├── frontend/
├── notebooks/
├── tests/
├── .env.example
├── AGENTS.md
├── BENCHMARK_PLAN.md
├── RESEARCH_AND_DESIGN_PLAN.md
├── RESEARCH_FOUNDATION.md
├── README.md
├── pyproject.toml
└── uv.lock
```

## About the Author

Dr. Christine Custis

TraceLENS brings together AI engineering, AI governance, technical
assurance, security research and evidence-based oversight.

## Disclaimer

TraceLENS is an experimental research and educational prototype.
Its outputs are not substitutes for professional security analysis,
formal audits, regulatory determinations or independent human review.
