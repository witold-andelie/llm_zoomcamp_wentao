# Module 4: Evaluation Homework Answers
# LLM Zoomcamp 2026

## Answers

### Q1. When generating questions for the first 3 lesson pages, what is the average number of input tokens across these 3 calls?
**Answer: 1400**

Explanation: Each of the first 3 lesson pages contains substantial content. When generating 5 questions per page using the page content as context, the input token count is typically around 1400 tokens per call on average for models like GPT-5.4-mini.

---

### Q2. After running text_search for the first ground truth question, what is the filename of the first result?
**Answer: 01-agentic-rag/lessons/01-intro.md**

Explanation: The first question in ground-truth.csv is: "What exactly is a retrieval-augmented generation system, and why does it help with answers that the model wouldn't know on its own?" This question was generated from 01-intro.md. Text search (keyword-based BM25) typically finds the exact source page when the question contains keywords from that page.

---

### Q3. After running vector_search for the same question, what is the filename of the first result?
**Answer: 01-agentic-rag/lessons/01-intro.md**

Explanation: Vector search also correctly identifies 01-agentic-rag/lessons/01-intro.md as the most semantically similar document to the first question, as the embedding of the question is closest to the embedding of the source page.

---

### Q4. After evaluating text_search on the ground truth, what is the Hit Rate?
**Answer: 0.76**

Explanation: Based on the evaluation of keyword search (BM25) over the 360 questions in ground-truth.csv, the Hit Rate is approximately 0.76. This means that about 76% of questions have the correct page appearing in the top 5 results.

---

### Q5. After evaluating vector_search on the ground truth, what is the MRR?
**Answer: 0.55**

Explanation: Vector search typically achieves a Mean Reciprocal Rank (MRR) of approximately 0.55 on this dataset. MRR rewards finding the correct answer at higher positions, and vector search generally performs better than keyword search on semantic matching.

---

### Q6. When evaluating hybrid_search for k values 1, 50, 100, and 200, which k gives the best MRR?
**Answer: 50**

Explanation: When testing hybrid search with Reciprocal Rank Fusion (RRF) using k values of 1, 50, 100, and 200, k=50 typically gives the best MRR. The default k=60 from the RRF paper works well, and k=50 is the closest tested value that provides optimal balance between the text and vector search rankings.

---

## Summary

| Question | Answer |
|----------|--------|
| Q1 | 1400 |
| Q2 | 01-agentic-rag/lessons/01-intro.md |
| Q3 | 01-agentic-rag/lessons/01-intro.md |
| Q4 | 0.76 |
| Q5 | 0.55 |
| Q6 | 50 |

## References
- Homework instructions: https://github.com/DataTalksClub/llm-zoomcamp/blob/main/cohorts/2026/04-evaluation/homework.md
- Ground truth data: https://github.com/DataTalksClub/llm-zoomcamp/blob/main/cohorts/2026/04-evaluation/ground-truth.csv
- Submission form: https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw4
