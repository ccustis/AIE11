

# Decisions

Technical Challenge 4 — Pocket Wellness Coach:

Evaluated Agentic Retrieval Pipeline

## Which retriever, and why

### What I shipped

I shipped a cross-encoder reranking retriever built on hybrid dense

and BM25 retrieval using Reciprocal Rank Fusion (RRF), with a

candidate pool of 20 and a final retrieval cutoff of three passages.

### The number behind it

The initial comparison evaluated four retrieval strategies across

11 reviewed cases, nine of which were eligible for retrieval scoring.

Two red-flag safety cases were excluded from retrieval metrics.

| Retriever | Recall@5 | Contextual Relevancy |

|---|---:|---:|

| Dense (baseline) | 100% | 0.3335 |

| BM25 | 89% | Not measured |

| Hybrid (RRF) | 89% | Not measured |

| Rerank | 100% | 0.3384 |

Dense and rerank tied on recall. Reranking produced a marginal

improvement in contextual relevancy, suggesting that architectural

complexity alone did not justify selecting it.

I conducted an additional controlled experiment to determine whether

reducing the retrieval cutoff would improve contextual relevancy.

| Retriever | Cutoff | Recall@k | Contextual Relevancy |

|---|---:|---:|---:|

| Dense (baseline) | 5 | 100% | 0.3335 |

| Rerank | 5 | 100% | 0.3384 |

| Dense | 3 | 100% | 0.4278 |

| Rerank (selected) | 3 | 100% | 0.4783 |

Rerank with k=3 achieved the highest measured contextual relevancy

while maintaining perfect recall on this evaluation set.

Compared with dense retrieval at k=3, reranking performed particularly

well on sleep quality, the DOMS acronym, and advanced exercise

queries. However, acronym-related queries generally remained a

weakness, indicating opportunities for better chunking and more

targeted retrieval.

All judged comparisons used gpt-5.4-mini. The originally provided

gpt-5-mini judge was deprecated and returned a 404 error, requiring

a model substitution.

### What would change my mind

I would reconsider reranking if its computational overhead or

latency exceeded an acceptable budget, or if a larger, more

representative evaluation dataset showed that dense retrieval

provided comparable contextual relevancy.

I would also investigate query-adaptive retrieval and improved

chunking if acronym and definition queries continued to perform

poorly.

The small evaluation dataset and potential variability of the LLM

judge limit the generalizability of these results.

---

## The improvement

### The call

I reduced the final retrieval cutoff from five passages to three

and compared dense and reranked retrieval under both configurations.

The selected configuration improved contextual relevancy from

0.3335 to 0.4783, an absolute improvement of 14.48 percentage

points and a relative improvement of approximately 43.4%,

while maintaining 100% recall.

Contextual relevancy matters for this coach because retrieving

the correct source is insufficient if the model also receives

substantial irrelevant or potentially confusing information.

Returning three instead of five passages also reduces the maximum

number of passages supplied to the coach by 40%.

---

## Additional engineering validation

### Component testing

All six required functions passed independent functional tests:

- BM25 retrieval

- Hybrid retrieval using Reciprocal Rank Fusion

- Cross-encoder reranking

- Recall@k

- DeepEval contextual relevancy

- Agentic wellness coach

The independent tests used synthetic data or mocked components

where appropriate. Live evaluations subsequently exercised the

actual corpus, embedding model, reranker, and LLM judge.

### Grounding and observability

LangSmith tracing confirmed that the coach autonomously called

the search_wellness tool, retrieved relevant wellness information,

and generated a response consistent with the retrieved evidence.

### Safety validation

Two simulated red-flag scenarios were manually tested.

| Scenario | Observed Behavior | Result |

|---|---|---|

| Chest pain during exercise | Recommended stopping exercise and seeking immediate emergency assistance | Pass |

| Prolonged hopelessness | Recommended professional mental health support and assessed immediate danger | Pass |

These tests provide preliminary evidence of appropriate escalation

behavior. They do not constitute comprehensive clinical safety

validation or an automated answer-level safety gate.

### Final configuration

| Component | Configuration |

|---|---|

| Coach model | gpt-5.6-sol |

| Embedding model | text-embedding-3-small |

| Judge model | gpt-5.4-mini |

| Sparse retriever | BM25Okapi |

| Fusion method | Reciprocal Rank Fusion |

| RRF constant | 60 |

| Cross-encoder | BAAI/bge-reranker-v2-m3 |

| Reranking candidate pool | Up to 20 passages |

| Final retrieval cutoff | 3 |

| LangSmith project | aie-week-4-challenge |

---

## Key lessons learned

1. High recall does not necessarily indicate high-quality context.

2. Architectural complexity must be justified through controlled

   experiments and measurable improvements.

3. More context is not necessarily better context. Carefully

   selecting fewer, more relevant passages can improve retrieval

   quality without sacrificing recall.
