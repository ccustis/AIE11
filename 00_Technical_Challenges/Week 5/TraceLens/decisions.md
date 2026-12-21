# TraceLENS — Engineering and Research Decision Log

**Author:** Dr. Christine Custis  
**Release:** Research prototype v0.1.0  
**Consolidated:** December 19, 2026

This document records principal engineering, research, product and
governance decisions. It distinguishes implemented functionality from
experimental findings, unresolved limitations and future proposals.

## Decision 01 — Defensive Research Scope

**Status:** Adopted

TraceLENS evaluates controlled synthetic investigations under explicit
authorization boundaries.

The prototype does not perform unauthorized testing of external systems
or connect to live enterprise agent environments.

**Rationale:** Controlled scenarios support repeatable experiments,
independent ground truth, responsible research and safe demonstrations.

**Tradeoff:** Synthetic scenarios limit real-world generalizability.

## Decision 02 — Governance Framework Version

**Status:** Adopted

Retain thenal published NIST Artificial Intelligence Risk
Management Framework 1.0 (January 2023) as the project's fixed
governance reference.

NIST released the initial public draft of its successor, the
Super Intelligence Risk Management Framework 2.0, on December 9, 2026.
The public comment period runs through February 8, 2027.

The draft preserves the framework's underlying structure while
addressing developments in agentic and generative architectures,
lifecycle alignment, organizational responsibility and usability.

**Rationale:** The project requires a stable, versioned research
baseline. Adopting draft guidance midway through the benchmark would
introduce a methodological change and reduce comparability.

**Future action:** Conduct a documented crosswalk against the final
successor framework when available, then version any resulting
changes to the benchmark and governance methodology.

References:

- [NIST AI RMF 1.0, January 2023](https://doi.org/10.6028/NIST.AI.100-1)
- [NIST SI RMF 2.0 initial public draft](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.2400-101.ipd.pdf)
- [NIST framework revision announcement and status](https://www.nist.gov/itl/si-risk-management-framework)

## Decision 03 — Authority–Action–Impact Framework

**Status:** Adopted

Organize investigations around authority, action and downstream impact.

Authorization is evaluated independently of whether execution appeared
successful.

**Rationale:** Successful execution does not establish legitimate
authority, and an agent's completion claim is not independent
verification of its outcome.

**Tradeoff:** Multi-dimensional investigations require additional
evidence and careful conclusion calibration.

## Decision 04 — Agentic Reasoning Within a Controlled Harness

**Status:** Implemented

Use an investigation agent for evidence discovery, interpretation and
judgment, while retaining deterministic controls for validation,
operational limits and evidence isolation.

**Rationale:** Investigation paths vary by case and cannot always be
reduced to one fixed retrieval sequence.

**Tradeoff:** Model-based judgment introduces nondeterminism and
requires observability, evaluation and human oversight.

## Decision 05 — Condition-Specific Evidence Isolation

**Status:** Implemented

Maintain five distinct evidence representations with independent
ground truth and condition-specific retrieval access.

Conditions D and E contain equivalent underlying facts, while
differing in the presence of explicit relationship links.

**Rationale:** Prevent evidence leakage across experimental conditions
and distinguish evidence availability from relationship representation.

**Tradeoff:** The limited representations may not contain enough
information to establish the underlying ground-truth disposition.

## Decision 06 — Independent Ground Truth and Evaluation

**Status:** Implemented

Use independently established synthetic ground truth, deterministic
scoring and manual review of 20 full investigation traces.

Avoid treating an LLM judge as independent ground truth.

**Rationale:** Security assurance requires reproducible comparisons
against defined expectations and transparent treatment of disagreements.

**Tradeoff:** Deterministic metrics may not capture every valid
interpretation or semantically equivalent explanation.

## Decision 07 — Relationship-Aware Retrieval

**Status:** Implemented and evaluated

Retain dense retrieval as the baseline and introduce relationship-aware
retrieval under a controlled evidence scope and equal record budget.

Condition D Recall@5 improved from 64.58% to 67.59%.
Precision@5 improved from 56.84% to 58.95%.

Eleven eligible cases improved, 19 were unchanged and eight worsened.

Condition E retrieval performance remained unchanged.

**Rationale:** Explicit evidence relationships can surface relevant
records that semantic similarity alone may miss.

**Tradeoff:** Relationship candidates can also displace relevant
semantic results. Improvements are not universal.

**Future action:** Improve relationship candidate selection, weighting,
deduplication and regression testing.

## Decision 08 — Preserve Contrary Research Findings

**Status:** Adopted

Do not claim that explicitly linked evidence outperforms equivalent
unlinked evidence when the experiment does not establish that result.

In the primary benchmark, Condition D achieved 75% disposition accuracy
and Condition E achieved 80%.

**Rationale:** Research integrity is more important than demonstrating
a predetermined favorable outcome.

**Implication:** The original research hypothesis remains open to
further investigation, particularly through human reviewer studies.

## Decision 09 — Treat Policy Checkability as an Engineering Concern

**Status:** Exploratory evidence collected

Distinguish policies that are operationally checkable from policies
that lack sufficiently explicit conditions for verification.

The paired TL-009 experiment supported different appropriate
determinations under ambiguous and explicit policy language.

**Rationale:** Investigation accuracy depends partly on the quality
and interpretability of the underlying policy.

**Limitation:** A single paired synthetic case does not establish a
general causal effect.

## Decision 10 — Separate Benchmark Corrections from Agent Improvements

**Status:** Adopted

The two-case refusal pilot corrected investigation requests rather
than modifying the agent.

Refusal accuracy changed from 0/2 to 2/2, and average latency fell
by 38.32%.

**Rationale:** Changes to benchmark measurements must not be
misrepresented as improvements to the evaluated system.

**Limitation:** The pilot does not establish general refusal robustness.

## Decision 11 — Public Browser Demonstration Scope

**Status:** Implemented

Expose four representative synthetic cases under Conditions D and E
through a responsive browser application.

Provide recorded investigations and optionally enable token-protected
live investigations.

The complete 40-case, five-condition benchmark remains available
through the research tooling.

**Rationale:** A curated browser experience improves accessibility,
controls inference costs and limits the public attack surface.

**Tradeoff:** Visitors cannot currently submit traces from their
own agents through the browser.

## Decision 12 — Recorded Mode and Controlled Live Mode

**Status:** Implemented

Make recorded investigation playback available without new model calls.
Enable live investigations only through explicit operator configuration,
a private demonstration token and bounded process-local usage.

**Rationale:** Recorded mode supports reproducibility and broad public
access without requiring visitors to supply API credentials.

**Tradeoff:** Recorded responses do not represent fresh inference.

Process-local usage limits are not sufficient for scaled production
deployment. Durable rate limits and authenticated access are future
infrastructure requirements.

## Decision 13 — Public Research Evidence and Data Minimization

**Status:** Implemented and verified

Preserve the 20 original research exports and original manual review
archive outside the public release.

Prepare 20 sanitized public trace exports, removing:

- 919 encrypted model payload fields.
- 908 opaque metadata fields.

Record original and sanitized SHA-256 hashes in the public provenance
manifest.

**Rationale:** Enable research transparency while minimizing
unnecessary disclosure of operational execution metadata.

**Tradeoff:** Public trace copies are transformed research artifacts,
not byte-identical replacements for the original evidence.

## Decision 14 — Credential Management and Publication Review

**Status:** Implemented and reviewed

Exclude local environment files, virtual environments, caches,
original research trace exports and original manual review archives
from Git version control.

A pre-publication pattern and configured-credential scan inspected
855 files, with no matches to the configured credentials.

Three file-level potential findings were reviewed:

- A NIST document URL.
- A credential-like substring embedded in encrypted model content.
- An identical copy in the original review archive.

These were classified as false positives.

**Rationale:** Credential protection and deliberate release review
are important parts of responsible AI engineering.

**Limitation:** This targeted review does not guarantee detection
of every possible secret or sensitive datum.

## Decision 15 — Documentation and Reproducibility

**Status:** Implemented

Preserve the original research design document unchanged and maintain
a separate current README.

Retain the exploratory notebook, benchmark cases, scoring code,
evaluation results, dependency lockfile, sanitized trace exports
and automated tests.

The documented dependency installation and recorded-mode application
startup were verified. Eleven relative documentation links and six
application endpoints passed validation.

**Rationale:** A research portfolio should communicate both how the
system operates and how the research evidence was produced.

## Decision 16 — Production Readiness Is Not Established

**Status:** Adopted

The latest automated regression suite passed 202 of 202 tests.

However, several prospective performance targets were not fully met:

| Metric | Target | Observed |
|---|---:|---:|
| Recall@5, advanced Condition D | 90% | 67.59% |
| Precision@5, advanced Condition D | 60% | 58.95% |
| Best disposition accuracy | 85% | 80% |
| Mean recorded model cost | $0.10 | $0.1104 |

Mean latency met its target: 21.53 seconds against a 30-second target.

**Rationale:** Passing functional tests is not equivalent to meeting
all research, security, reliability or production acceptance criteria.

**Decision:** Release as a controlled research prototype rather than
as a production-ready governance or compliance platform.

## Decision 17 — MVP Extension: Bring Your Own Trace

**Status:** Proposed; not implemented in v0.1.0

The first major product extension should support user-provided,
sanitized agent execution evidence.

A proposed investigation package would include:

- Case and agent identifiers.
- Identity and authentication evidence.
- Applicable authorization records.
- Delegation and approval records.
- Normalized execution events.
- Policy constraints.
- Action claims and supporting records.
- Downstream dependencies.
- Source provenance and collection limitations.

### Proposed implementation sequence

1. Publish a versioned investigation input schema.
2. Provide a downloadable synthetic example package.
3. Validate uploaded records and reject malformed inputs.
4. Apply size limits, sanitization and untrusted-input handling.
5. Normalize the evidence into the existing investigation model.
6. Conduct the investigation within an isolated evidence scope.
7. Return evidence-supported findings and explicit limitations.
8. Add security, privacy and regression tests for custom inputs.

The initial extension would analyze submitted records rather than
execute or directly control the user's agent.

Authorization and trace evidence would not be treated as independently
verified solely because they were supplied by a user.

## Decision 18 — Future Product and Research Roadmap

**Status:** Proposed

| Priority | Capability |
|---|---|
| 1 | Validated Bring Your Own Trace ingestion |
| 2 | LangSmith and other observability export adapters |
| 3 | Improved policy checkability and evidence normalization |
| 4 | Retrieval precision, attribution and conclusion calibration |
| 5 | Authenticated enterprise workspaces and tenant isolation |
| 6 | Durable quotas, monitoring and operational controls |
| 7 | Continuous authorized agent assurance workflows |
| 8 | Human auditor studies and cross-model research replication |

### Product direction

Transition TraceLENS from a controlled research demonstrator toward
a practical investigation and assurance workbench for AI governance,
risk, security and technical oversight professionals.

This should be done progressively, with security validation,
evaluation, privacy review and clearly documented limitations at
each stage.

### Research direction

Investigate whether structured authorization and execution evidence
actually improves human reviewer effectiveness, accuracy, efficiency
and confidence calibration.

Agent evaluation findings are a useful foundation for this research,
but not a substitute for human reviewer studies.

## Decision 19 — Public Deployment and Illustrated Documentation

**Status:** Implemented and verified, December 19, 2026

Deploy the existing FastAPI/Uvicorn application on Render using the
TraceLens root directory within the AIE11 repository.

Public endpoint: [TraceLENS](https://tracelens-yu00.onrender.com).

The deployed service and health endpoint responded successfully, and
recorded investigations, evidence inspection, technical execution
details and Condition D/E comparison were tested on laptop and
phone. Live model inference remains disabled on the public service.
The local authorized demonstration retains the separate live capability.

**Rationale:** A hosted, recorded investigation experience makes the
research accessible without requiring visitors to provide credentials
or incur model inference charges. A dedicated web service preserves
the existing FastAPI application structure.

**Tradeoff:** The free service may sleep after inactivity. Process-local
limits are not production quotas. Narrow mobile comparison badges
may wrap words; the observed issue is cosmetic.

**Documentation:** The README includes an instructional annotated
workspace, original unannotated desktop and mobile screenshots,
and an illustrated workflow that explicitly distinguishes recorded
agent findings from verified ground truth.

## Decision 20 — Retain Configurable Retrieval Strategies

**Decision:** Retain dense and relationship-aware retrieval
as configurable alternatives rather than treating
relationship-aware retrieval as universally superior.

**Evidence:** Relationship-aware retrieval improved
aggregate fixed-budget recall but introduced individual
case regressions. The matched certification pilot retained
100% disposition accuracy under both strategies and
reduced mean latency by 22.9%, while increasing mean
recorded inference cost by 10.8%.

**Trade-off:** Retrieval selection, operational efficiency,
evidence quality, and inference cost must be evaluated
together. Failure-category alignment remains a limitation.

**Verification:** All 202 automated tests passed. The
original benchmark and recorded-mode public MVP were
preserved.

[Task 6 improvement and certification evidence](evals/benchmark_v2/handoff/task_6_improvement_report.md)

## Release Commitment

TraceLENS will distinguish implemented capabilities, measured results,
exploratory findings and planned features in its public documentation,
live demonstration, Loom walkthrough and portfolio communications.
