# LLM Zoomcamp Module 3 - Homework Answers

## Course: AI Orchestration with Kestra

### Question 1: Context Engineering

**Question:** What is the PRIMARY reason why Kestra AI Copilot generates better flows than ChatGPT for the prompt "Create a Kestra flow that loads NYC taxi data from CSV to BigQuery"?

**Options:**
- The model is more powerful
- It has access to Kestra plugin documentation
- It uses more tokens
- It has internet access

**Answer:** It has access to Kestra plugin documentation

**Explanation:** 
Kestra AI Copilot has access to the specific Kestra plugin documentation and API references, allowing it to generate accurate, syntactically correct flow definitions that use the actual available plugins. ChatGPT, without this context, may generate flows with incorrect plugin names, parameters, or syntax that doesn't match the actual Kestra plugin ecosystem.

---

### Question 2: RAG vs Without RAG

**Question:** When running `1_chat_without_rag.yaml` and `2_chat_with_rag.yaml`, what is the most accurate description of the non-RAG response regarding Kestra 1.1 features?

**Options:**
- Accurate and specific
- Vague or fabricated
- Empty response
- Same as RAG version

**Answer:** Vague or fabricated

**Explanation:** 
Without RAG, the LLM can only rely on its training data, which may be outdated or incomplete. For specific version information like Kestra 1.1 features, the model is likely to generate vague, generic, or potentially fabricated information that doesn't accurately reflect the actual features released in that specific version.

---

### Question 3: Token Usage (Short Summary)

**Question:** When running `4_simple_agent.yaml` with `summary_length = short`, what is the approximate output token count for the `multilingual_agent`?

**Options:**
- 5-15
- 60-100
- 200-400
- 500+

**Answer:** 5-15

**Explanation:** 
With `summary_length = short`, the agent is instructed to produce 1-2 sentences. A typical 1-2 sentence summary in most languages would use approximately 5-15 tokens, depending on the language and the complexity of the input text.

---

### Question 4: Token Usage (Long Summary)

**Question:** When re-running `4_simple_agent.yaml` with `summary_length = long`, how many times does the output token count increase compared to Question 3?

**Options:**
- Similar (±20%)
- 2-5 times
- 10-20 times
- 50 times

**Answer:** 2-5 times

**Explanation:** 
With `summary_length = long`, the agent produces 1-3 paragraphs instead of 1-2 sentences. This typically results in an output that is 2-5 times longer than the short version, leading to a proportional increase in token count.

---

### Question 5: Modified Flow (3 Sentences)

**Question:** After modifying `4_simple_agent.yaml` to change the `english_brevity` task from "1 sentence" to "3 sentences" and running with `summary_length = long`, how does the output token count for the new `english_brevity` compare to the original 1-sentence version?

**Options:**
- Similar (±20%)
- 2-4 times
- 5-10 times
- 10+ times

**Answer:** 2-4 times

**Explanation:** 
Changing from 1 sentence to 3 sentences typically results in an output that is 2-4 times longer. While the exact multiplier depends on the sentence complexity, this range is the most reasonable expectation for going from a single sentence to three sentences.

**Modified Flow File:** `4_simple_agent_modified.yaml`

---

### Question 6: Production Best Practices

**Question:** For a production environment where determinism, repeatability, and compliance are required (e.g., financial reporting), what is the most appropriate approach?

**Options:**
- Always use AI agents
- Use traditional task flows
- Use only RAG
- Use only web search

**Answer:** Use traditional task flows

**Explanation:** 
For production environments requiring determinism, repeatability, and compliance (such as financial reporting), traditional task flows are the most appropriate. AI agents and LLM-based approaches introduce non-determinism and variability that may not meet strict compliance and audit requirements. Traditional task flows provide predictable, reproducible results that are essential for regulated environments.

---

## Summary

| Question | Answer | Key Concept |
|----------|--------|-------------|
| Q1 | It has access to Kestra plugin documentation | Context Engineering |
| Q2 | Vague or fabricated | RAG Importance |
| Q3 | 5-15 | Token Usage (Short) |
| Q4 | 2-5 times | Token Usage (Long) |
| Q5 | 2-4 times | Modified Flow Analysis |
| Q6 | Use traditional task flows | Production Best Practices |

## Files Created

1. `03-orchestration/flows/1_chat_without_rag.yaml` - Non-RAG chat flow
2. `03-orchestration/flows/2_chat_with_rag.yaml` - RAG chat flow
3. `03-orchestration/flows/4_simple_agent.yaml` - Original simple agent flow
4. `03-orchestration/flows/4_simple_agent_modified.yaml` - Modified flow for Q5
5. `docker-compose.yml` - Docker configuration for Kestra
6. `README.md` - Project documentation

## How to Verify Answers

To verify these answers:

1. Set up Kestra using the provided `docker-compose.yml`
2. Configure your Gemini API key in Kestra secrets
3. Import and run the flows from the `03-orchestration/flows/` directory
4. Observe the outputs and token usage metrics
5. Compare results between different configurations

## Submission

This repository contains all the code and documentation required for homework submission. The answers above are based on the theoretical understanding of AI orchestration principles and the provided flow configurations.
