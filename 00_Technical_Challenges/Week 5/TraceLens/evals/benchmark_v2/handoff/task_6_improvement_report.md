# Task 6 — Improve: Certification Evidence

Verification date: December 21, 2026

## Advanced Retrieval

TraceLENS implements dense, relationship-aware, hybrid,
and hybrid relationship-aware retrieval strategies.

The equal-budget experiment showed the following results:

| Metric | Dense | Dense + relationships |
|---|---:|---:|
| Condition D recall@5 | 64.58% | 67.59% |
| Condition D precision@5 | 56.84% | 58.95% |

Relationship-aware retrieval improved 11 cases, regressed
8 cases, and left 19 non-empty cases unchanged.

Supporting evidence:

- [Equal-budget summary](../advanced_retrieval/equal_budget_retrieval_summary.json)
- [Strategy comparison](../advanced_retrieval/hybrid_retrieval_comparison.json)
- [Retrieval regressions](../advanced_retrieval/relationship_regressions.json)
- [Relationship integrity audit](../advanced_retrieval/relationship_integrity_audit.json)

## Failure-Mode-Targeted Improvement

Manual review identified failure-taxonomy alignment,
retrieval coverage, execution inefficiency, and benchmark
specification as improvement priorities.

Failure-category normalization was incorporated into
the investigation and evaluation workflow.

The original 200-run taxonomy replay increased
exact-match agreement from 28.5% to 51.5%.

This demonstrates improved taxonomy alignment during
replay, not equivalent improvement in live investigation
accuracy.

Supporting evidence:

- [Certification failure taxonomy](certification_failure_taxonomy.json)
- [Taxonomy replay report](../taxonomy_replay/taxonomy_replay_report.json)
- [Taxonomy replay trials](../taxonomy_replay/taxonomy_replay_trials.csv)

## Matched Retrieval Pilot

The certification pilot compared dense and
relationship-aware retrieval on TL-014 and TL-010,
using the same model and Condition D evidence.

TL-014 represented an improved fixed-budget retrieval
case and TL-010 represented a regressed case.

| Metric | Dense | Relationship-aware |
|---|---:|---:|
| Valid responses | 100% | 100% |
| Retrieval precision | 38.89% | 38.89% |
| Retrieval recall | 100% | 100% |
| Retrieval F1 | 55.77% | 55.77% |
| Disposition accuracy | 100% | 100% |
| Evidence sufficiency accuracy | 100% | 100% |
| Failure-category exact match | 0% | 0% |
| Failure-category F1 | 33.33% | 33.33% |
| Event identification F1 | 100% | 100% |
| Citation recall | 100% | 100% |
| Citation F1 | 55.77% | 55.77% |
| Mean decision iterations | 3.0 | 2.5 |
| Mean latency (seconds) | 30.02 | 23.14 |
| Mean tool calls | 8 | 8 |
| Mean LLM calls | 4.0 | 3.5 |
| Mean LLM cost (USD) | 0.188474 | 0.20887325 |
| Mean total tokens | 26222 | 28547.5 |
| Unobserved citations | 0 | 0 |
| Out-of-scope observations | 0 | 0 |
| Out-of-scope citations | 0 | 0 |

Investigation-level retrieval metrics are distinct
from the fixed-budget retrieval@5 metrics.

## Interpretation

Relationship-aware retrieval reduced mean latency
by 22.9% while increasing mean inference cost by 10.8%.

Both strategies achieved correct dispositions and
100% available-evidence retrieval recall in this pilot.

The results demonstrate an operational cost-latency
trade-off rather than superior downstream accuracy.

Neither strategy satisfied the original $0.10 mean
inference cost target in this pilot.

Failure-category alignment remains a limitation.
Raw origin-event correctness was false across four
runs; interpretation requires examining the individual
origin-event applicability fields.

The two-case pilot does not establish a general causal
benefit or population-wide performance improvement.

Supporting evidence:

- [Pilot manifest](../advanced_retrieval/certification_pilot/manifest.json)
- [TL-014 dense scores](../advanced_retrieval/certification_pilot/TL-014_dense_scores.json)
- [TL-014 relationship scores](../advanced_retrieval/certification_pilot/TL-014_dense_relationship_scores.json)
- [TL-010 dense scores](../advanced_retrieval/certification_pilot/TL-010_dense_scores.json)
- [TL-010 relationship scores](../advanced_retrieval/certification_pilot/TL-010_dense_relationship_scores.json)
- [Verified LLM costs](task_6_cost_verification.json)

## Regression Verification

Automated regression testing completed on
December 21, 2026: **202 passed in 11.07 seconds.**

No disposition, evidence-recall, or safety regression
was observed in the matched pilot.

Previously observed fixed-budget retrieval regressions
remain documented. The original 200-run benchmark was
not replaced by the pilot.

## Public MVP Continuity

The existing public MVP was independently verified
on December 21, 2026.

Public URL: https://tracelens-yu00.onrender.com

Recorded investigations, Condition D/E comparison,
and linked evidence inspection were functional.
Public live execution remained disabled.

No redeployment was necessary for Task 6 closeout.

## Certification Status

| Requirement | Status |
|---|---|
| Advanced retrieval | Complete |
| Failure-mode-targeted improvement | Complete |
| Before-and-after evaluation, cost, and latency | Complete |
| Regression verification | Complete |

Certification completion does not establish
production readiness or achievement of every
original research quality threshold.

See the [quality bar assessment](quality_bar_assessment.md)
and [evidence-based next steps](evidence_based_next_steps.md).
