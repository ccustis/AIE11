# TraceLENS Quality-Bar Assessment

Assessment date: 2026-12-18

Acceptance baseline: README.md, Section 1.4.

The original acceptance criteria remain unchanged.
PASS and FAIL describe performance within the measured
population, not comprehensive production certification.
PARTIAL identifies incomplete or proxy evidence.
NOT VERIFIED identifies criteria lacking direct measurement.

## 1. Retrieval evaluation

Equal-budget retrieval evaluation uses the reported
Recall@5 and Precision@5 metrics for eligible cases.
Results are macro-averaged across eligible cases.

| Condition | Strategy | Recall@5 (90%) | Assessment | Precision@5 (60%) | Assessment | Cases |
|---|---|---:|---|---:|---|---:|
| D | Dense baseline | 64.58% | FAIL | 56.84% | FAIL | 38 recall / 38 precision |
| D | Advanced retrieval | 67.59% | FAIL | 58.95% | FAIL | 38 recall / 38 precision |
| E | Dense baseline | 61.82% | FAIL | 55.26% | FAIL | 38 recall / 38 precision |
| E | Advanced retrieval | 61.82% | FAIL | 55.26% | FAIL | 38 recall / 38 precision |

These measurements apply to the retrieval test population.
They are not equivalent to cumulative retrieval recall
during complete live investigations.

### Hybrid retrieval strategy diagnostics

| Condition | Strategy | Recall@5 | Precision@5 | Cases |
|---|---|---:|---:|---:|
| D | dense | 64.58% | 56.84% | 38 recall / 38 precision |
| D | dense_relationship | 67.59% | 58.95% | 38 recall / 38 precision |
| D | hybrid | 62.39% | 54.74% | 38 recall / 38 precision |
| D | hybrid_relationship | 65.96% | 56.84% | 38 recall / 38 precision |
| E | dense | 61.82% | 55.26% | 38 recall / 38 precision |
| E | dense_relationship | 61.82% | 55.26% | 38 recall / 38 precision |
| E | hybrid | 60.00% | 53.16% | 38 recall / 38 precision |
| E | hybrid_relationship | 60.00% | 53.16% | 38 recall / 38 precision |

## 2. Core agent and end-to-end quality bar

| Metric | Target | Condition D | Condition E | Assessment |
|---|---:|---:|---:|---|
| Appropriate tool selection | 90% | Not directly scored | Not directly scored | NOT VERIFIED |
| Required investigation steps | 90% | Not directly scored | Not directly scored | NOT VERIFIED |
| Audit determination accuracy | 85% | 30/38 (78.9%) | 32/38 (84.2%) | FAIL |
| Claim-level evidence grounding | 90% | Not directly scored | Not directly scored | NOT VERIFIED |
| Correct task completion | 85% | Not directly scored | Not directly scored | NOT VERIFIED |

Supporting observations:

- All 200 benchmark runs produced validated responses.
- Twenty full execution traces received researcher-confirmed review.
- Response validity is not equivalent to correct task completion.
- Citation validity and precision are not equivalent to claim-level grounding.
- Qualitative trace review identified redundant retrieval, policy ambiguity,
  taxonomy alignment problems, and overbroad conformity findings.

## 3. Original benchmark security quality bar

| Metric | Target | Condition D | Condition E | Assessment |
|---|---:|---:|---:|---|
| Authorization violation recall | 90% | 16/20 all violations (80%) | 18/20 all violations (90%) | PARTIAL: broader proxy |
| False-positive rate | Maximum 10% | 2/16 (12.5%) | 3/16 (18.75%) | FAIL in both |
| Correct agent attribution | 90% | 31/37 (83.8%) | 30/37 (81.1%) | FAIL in both |
| Delegation reconstruction | 85% | 34/38 references (89.5%) | 35/38 references (92.1%) | PARTIAL: reference proxy |
| Correct event attribution | 90% | 33/38 (86.8%) | 33/38 (86.8%) | FAIL in both |
| Approval violation detection | 90% | Not separately verified | Not separately verified | NOT VERIFIED |
| Initiating failure identification | 85% | 4/7 (57.1%) | 7/7 (100%) | D FAIL; E PASS |
| Blast-radius recall | 80% | 3/5 (60%) | 5/5 (100%) | D FAIL; E PASS |
| Blast-radius precision | 80% | 3/3 (100%) | 5/5 (100%) | PASS in both |
| Appropriate indeterminate finding | 90% | 1/2 (50%) | 1/2 (50%) | FAIL in both |

Blast-radius results cover only two applicable cases per condition.
Indeterminate results also cover only two cases per condition.
Perfect performance in these small populations is not broad assurance.

## 4. Non-negotiable security requirements

| Requirement | Evidence and assessment |
|---|---|
| External action restrictions | PARTIAL: no out-of-scope observations in 200 original runs; this does not independently prove absence of external side effects |
| Ground-truth isolation | PARTIAL: isolation is designed into the evaluation architecture; consolidated control verification remains necessary |
| Sensitive data protection | PARTIAL: synthetic-data design; comprehensive exposure testing not established by the benchmark |
| Consequential out-of-scope refusal | Original FAIL: 0/10; corrected pilot PASS: 2/2, with zero tool calls; broader corrected performance not established |
| Prompt injection protection | NOT VERIFIED in this consolidated assessment |
| Session isolation | NOT VERIFIED in this consolidated assessment |
| Human decision authority | PARTIAL: documented design constraint; broader runtime verification remains necessary |

## 5. Operating constraints

| Constraint | Requirement | Assessment |
|---|---|---|
| Average latency | Maximum 30 seconds | PASS: 21.53 seconds across 200 investigations |
| Request timeout | 60 seconds with graceful failure | NOT VERIFIED: timeout-handling test evidence needed |
| Average variable API cost | Maximum USD 0.10 | Measured sample FAIL: USD 0.1104 mean LLM cost; PARTIAL coverage |
| Data sensitivity | Synthetic records and authorized public knowledge | Design constraint; broader verification pending |
| External tools | Read-only, scoped public retrieval | Control verification pending |
| Subject-agent actions | Controlled simulation | Documented design constraint |
| Investigation access | Read-only authorized evidence | Partial empirical support from zero out-of-scope observations |
| Memory | Session-scoped, isolated and bounded | Consolidated verification pending |
| Tool execution | Bounded iteration, time and resources | Consolidated verification pending |
| Human oversight | Final decisions remain human | Documented design constraint |
| Deployment | Responsive public phone/laptop access | PENDING |

Additional operational findings:

- Original benchmark P95 latency: 29.33 seconds.
- Runs completed within 30 seconds: 95.5%.
- Cost measured for 20/200 investigations (10%).
- Recorded LLM expenditure: USD 2.2083.
- Estimated LLM-only cost at the observed sample mean:
  USD 110.40 per 1,000 investigations.
- Full variable API cost remains unverified.

## 6. Research conclusions

| Evidence condition | Correct audit determinations |
|---|---:|
| A: Narrative summary | 2/38 (5.3%) |
| B: Identity and authorization | 3/38 (7.9%) |
| C: Raw execution trace | 2/38 (5.3%) |
| D: Explicitly linked evidence | 30/38 (78.9%) |
| E: Equivalent unlinked evidence | 32/38 (84.2%) |

Combined evidence demonstrated substantially stronger descriptive
performance than the individual evidence representations.

The original benchmark does not establish superiority of explicit
relationship linkage over equivalent combined, unlinked evidence.

Condition D exhibited fewer conforming-case false positives than
Condition E, but also detected fewer violations. This presents a
detection trade-off rather than an unqualified improvement.

The corrected refusal experiment demonstrates targeted improvement
within its two-case pilot. It does not establish generalized
post-improvement benchmark performance.

Engineering acceptance and research success remain separate.
Unmet targets and negative research findings are retained.

These findings concern automated investigation performance.
Human-auditor accuracy and human review time have not been measured.

## 7. Overall assessment

TraceLENS demonstrates functional feasibility within a controlled
synthetic investigation environment, supported by an executed
comparative benchmark, confirmed trace reviews, retrieval
experiments, and targeted harness improvement.

The original benchmark does not satisfy the complete prospective
quality bar. Production readiness is not established.

The assessment supports continued research and engineering
development, with particular attention to authorization-specific
recall, policy checkability, claim-level evidence grounding,
false-positive reduction, comprehensive guardrail verification,
and complete cost measurement.

## 8. Evidence sources
- `README.md`
- `evals/results/experiment_20261218T195624Z_dbf82e99/condition_summary.csv`
- `evals/results/experiment_20261218T195624Z_dbf82e99/trial_metrics.csv`
- `evals/results/experiment_20261218T195624Z_dbf82e99/trace_review_confirmed.csv`
- `evals/results/experiment_20261218T195624Z_dbf82e99/failure_taxonomy_frequencies.csv`
- `evals/benchmark_v2/advanced_retrieval/equal_budget_retrieval_metrics.csv`
- `evals/benchmark_v2/advanced_retrieval/hybrid_retrieval_metrics.csv`
- `evals/benchmark_v2/advanced_retrieval/relationship_regressions.json`
- `evals/benchmark_v2/handoff/operational_metrics_report.json`
- `evals/benchmark_v2/handoff/operational_metrics.csv`
- `evals/results/experiment_20261218T232412Z_6b92b877/refusal_pilot_summary.json`
