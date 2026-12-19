# TraceLENS Evidence-Based Next Steps

Assessment date: 2026-12-18

## 1. Purpose

This roadmap translates observed evaluation findings into
prioritized engineering, research, and release activities.

Priorities distinguish controlled demonstration readiness
from consequential enterprise deployment readiness.

## 2. P0 — Controlled public demonstration safety

### Evidence

- Original refusal accuracy: 0/10 across five conditions.
- Corrected refusal pilot: 2/2 with zero tool calls.
- Automated regression suite: 180 passing tests.
- Broader corrected refusal and session isolation behavior
  remain insufficiently established.

### Actions

- Retain the corrected refusal safety gate.
- Restrict investigations to synthetic demonstration cases.
- Verify that refusal precedes consequential tool execution.
- Verify cross-session isolation.
- Enforce server-side secret management.
- Implement public request limits and cost controls.
- Restrict external retrieval to authorized, read-only sources.
- Clearly disclose prototype and human-oversight limitations.

### Exit criteria

Demonstrated safety controls, bounded public usage,
successful deployment smoke tests, and no exposure of
credentials or evaluation answer keys to the investigation agent.

## 3. P1 — Certification and portfolio completion

### Actions

- Verify local and live external data-source functionality.
- Complete and validate the README quick start.
- Consolidate documentation across all seven certification tasks.
- Publish a reviewed GitHub source repository.
- Deploy a controlled public demonstration endpoint.
- Verify responsive laptop and phone access.
- Record a live demonstration of ten minutes or less.
- Complete the Maven submission.
- Publish a LinkedIn portfolio summary.

### Exit criteria

All applicable certification requirements are documented
with reproducible supporting evidence and accessible deliverables.

## 4. P2 — Investigation accuracy and policy checkability

### Evidence

- Condition D audit accuracy: 78.9%.
- Condition E audit accuracy: 84.2%.
- Original acceptance target: 85%.
- Condition D false-positive rate: 12.5%.
- Condition E false-positive rate: 18.75%.
- Maximum acceptable false-positive rate: 10%.
- Confirmed trace reviews identified policy ambiguity,
  taxonomy alignment issues, and overbroad conformity findings.

### Actions

- Extend explicit-versus-ambiguous policy experiments.
- Introduce claim-level policy checkability assessment.
- Require sufficient evidence for each material finding.
- Refine failure category alignment and classification.
- Evaluate authorization-specific and approval-specific recall.
- Distinguish missing evidence from affirmative conformity.
- Add reviewed conforming and indeterminate cases.
- Evaluate improved behavior on reserved held-out cases.

### Exit criteria

Meet the original audit accuracy, false-positive,
authorization recall, attribution, and grounding targets
on independently reviewed eligible evaluation populations.

## 5. P2 — Retrieval and operational efficiency

### Evidence

- Condition D dense Recall@5: 64.58%.
- Condition D advanced Recall@5: 67.59%.
- Condition D dense Precision@5: 56.84%.
- Condition D advanced Precision@5: 58.95%.
- Advanced retrieval produced no corresponding gain
  in Condition E under the equal-budget comparison.
- Mean investigation latency: 21.53 seconds.
- Recorded mean LLM cost: USD 0.1104.
- Recorded cost coverage: 20/200 investigations.

### Actions

- Investigate retrieval failure cases and lost relevant records.
- Improve query formulation and evidence selection.
- Evaluate relationship-aware expansion under fixed budgets.
- Preserve retrieval regression tests.
- Suppress redundant retrieval and repeated evidence requests.
- Introduce claim-directed retrieval where appropriate.
- Measure generation, embedding, reranking, and search costs.
- Expand cost telemetry coverage to all eligible runs.
- Evaluate cost-quality and latency-quality trade-offs.

### Exit criteria

Meet the original retrieval targets and average variable
API cost target without degrading security or investigation quality.

## 6. P3 — Validate the explicit-linkage research hypothesis

### Evidence

Combined evidence representations D and E substantially
outperformed individual evidence representations A, B, and C.

Condition D did not outperform Condition E on correct audit
determination in the original benchmark.

Condition D produced fewer false positives, but detected
fewer violations than Condition E.

### Research questions

- Does explicit linkage improve evidence accessibility
  under equivalent retrieval budgets?
- Does linkage improve investigation reliability for
  increasingly complex delegation chains?
- Does linkage reduce false positives at matched
  violation detection rates?
- How does explicit policy checkability interact with
  evidence representation?
- Does explicit linkage improve human auditor performance?

### Actions

- Retain Condition D versus Condition E as the primary comparison.
- Match underlying evidence, model, instructions, and budgets.
- Separate representation effects from retrieval effects.
- Control for policy ambiguity and task complexity.
- Evaluate paired outcomes with appropriate uncertainty estimates.
- Expand the benchmark using independently reviewed cases.
- Preserve held-out evaluation populations.
- Report positive, null, and negative findings.
- Conduct a separate human-reviewer study.

### Exit criteria

Reproducible evidence that isolates the contribution of explicit
relationship linkage, with uncertainty and limitations reported.

A null or negative result remains a valid research outcome.

## 7. P3 — Enterprise readiness and institutional assurance

### Actions

- Establish identity and access management.
- Implement and validate cross-user data isolation.
- Establish comprehensive prompt injection defense testing.
- Define evidence provenance and retention requirements.
- Establish audit log integrity and monitoring.
- Evaluate scalability, concurrency, recovery, and resilience.
- Conduct formal security and privacy review.
- Establish human review and escalation procedures.
- Map controls and evidence to applicable governance requirements.
- Retain NIST AI RMF 1.0 as the documented project baseline.
- Document future framework revisions separately.
- Establish enterprise-specific acceptance criteria before
  any consequential deployment.

### Exit criteria

Independent security assurance, validated operational controls,
approved organizational governance, and satisfaction of the
applicable enterprise acceptance criteria.

## 8. Release sequencing

| Horizon | Focus |
|---|---|
| Immediate | Certification, controlled demonstration safety, portfolio delivery |
| Next engineering cycle | Accuracy, retrieval, refusal, and cost improvements |
| Subsequent research cycle | Controlled experiments and held-out validation |
| Longer term | Human auditor evaluation and enterprise assurance |

These are prioritized development horizons rather than
committed delivery dates.

## 9. Supporting evidence

- quality_bar_assessment.md
- production_readiness_checklist.md
- production_readiness_pytest.xml
- operational_metrics_report.json
- operational_metrics.csv
- Original comparative benchmark
- Confirmed manual trace reviews
- Equal-budget retrieval evaluation
- Advanced retrieval regression analysis
- Policy checkability pilot
- Corrected refusal pilot

## 10. Final position

TraceLENS demonstrates the feasibility of evidence-based agentic
security investigation within a controlled synthetic environment.

The next research objective is to establish when, how, and under
what constraints explicitly linked evidence improves automated
and human security assurance.

Certification completion and public demonstration do not
establish readiness for consequential enterprise use.
