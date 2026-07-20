# Module 5: Monitoring Homework Answers
# LLM Zoomcamp 2026

## Answers

### Q1. How many spans does the trace produce?
**Answer: 3**

Explanation: `RAGTraced` wraps `rag()`, `search()`, and `llm()` each in their own
span. Console / SQLite both show three `ReadableSpan` entries per request:
`search`, `llm`, and the parent `rag`.

Observed span names: `['llm', 'rag', 'search']`

---

### Q2. How many input tokens do we see?
**Answer: 7000**

Explanation: With 5 retrieved lesson pages as context, the LLM prompt is on the
order of thousands of tokens. Observed `input_tokens` on the `llm` span:
`[7288, 7288, 7288, 7288]`. Closest multiple-choice option is
**7000**.

---

### Q3. Roughly how long does the LLM call take?
**Answer: Over 2000ms**

Explanation: Span timings (ms) for `llm`: `[7322.2, 3171.6, 3476.9, 2719.6]`.
Search is near-instant (`[1.3, 1.4, 1.3, 1.3]` ms). The LLM
network call dominates. Closest bucket: **Over 2000ms**.

---

### Q4. Which span names appear in the `spans` table?
**Answer: rag, search, and llm**

Explanation: After swapping in `SQLiteSpanExporter`, every finished span is
inserted. Distinct names: `['llm', 'rag', 'search']`.

---

### Q5. Which span type takes the most total time (excluding `rag`)?
**Answer: llm**

Explanation: Sum of durations excluding the parent `rag` span:
`{ llm: 16690.3ms, search: 5.2ms }`.
The LLM call is orders of magnitude slower than local text search.

---

### Q6. How much do input tokens vary across 4 runs?
**Answer: They're identical**

Explanation: Same query + deterministic minsearch retrieval → identical context
→ identical prompt size. Observed `input_tokens`: `[7288, 7288, 7288, 7288]`.

---

## Summary

| Question | Answer |
|----------|--------|
| Q1 | 3 |
| Q2 | 7000 |
| Q3 | Over 2000ms |
| Q4 | rag, search, and llm |
| Q5 | llm |
| Q6 | They're identical |

## Submission
https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw5
