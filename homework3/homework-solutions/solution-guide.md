# LLM Zoomcamp Module 3 - Homework Solution Guide

## Overview

This document provides a comprehensive guide to solving Module 3 homework on AI Orchestration with Kestra. It explains the reasoning behind each answer and provides practical steps to verify the solutions.

---

## Environment Setup

### Prerequisites

1. **Docker and Docker Compose** - Required to run Kestra
2. **Gemini API Key** - Required for the AI flows to work
3. **Kestra Account** (optional) - For cloud-based Kestra

### Setup Steps

```bash
# 1. Clone this repository
git clone <your-repository-url>
cd llm-zoomcamp-3

# 2. Start Kestra
docker-compose up -d

# 3. Access Kestra UI
# Open http://localhost:8080 in your browser

# 4. Configure API Keys
# - Go to Settings > Secrets
# - Add GEMINI_API_KEY with your actual API key

# 5. Import Flows
# - Navigate to Flows section
# - Import flows from 03-orchestration/flows/ directory
```

---

## Question-by-Question Solution

### Question 1: Context Engineering

**Task:** Understand why Kestra AI Copilot generates better flows than ChatGPT.

**Solution Approach:**

1. **Test both approaches:**
   - In ChatGPT: "Create a Kestra flow that loads NYC taxi data from CSV to BigQuery"
   - In Kestra AI Copilot: Same prompt

2. **Compare results:**
   - ChatGPT may generate generic YAML with incorrect plugin names
   - Kestra AI Copilot generates accurate plugin usage with correct syntax

3. **Key Insight:**
   - Kestra AI Copilot has access to the actual Kestra plugin documentation
   - This context allows it to generate flows that actually work

**Answer:** It has access to Kestra plugin documentation

---

### Question 2: RAG vs Without RAG

**Task:** Compare responses from `1_chat_without_rag.yaml` and `2_chat_with_rag.yaml`.

**Solution Approach:**

1. **Run both flows:**
   ```bash
   # Run without RAG
   # Import and execute 1_chat_without_rag.yaml
   
   # Run with RAG  
   # Import and execute 2_chat_with_rag.yaml
   ```

2. **Analyze outputs:**
   - Without RAG: Response is based on training data only
   - With RAG: Response is grounded in actual Kestra 1.1 release notes

3. **Expected Observation:**
   - Non-RAG response will be vague, generic, or contain fabricated features
   - RAG response will be specific, accurate, and reference actual features

**Answer:** Vague or fabricated

---

### Question 3: Token Usage (Short Summary)

**Task:** Measure output tokens for `multilingual_agent` with `summary_length = short`.

**Solution Approach:**

1. **Run the flow:**
   - Import `4_simple_agent.yaml`
   - Set `summary_length` input to "short"
   - Use default text input
   - Execute the flow

2. **Check token usage:**
   - Look at the `log_token_usage` task output
   - Find `outputs.multilingual_agent.tokenUsage.outputTokenCount`

3. **Expected Result:**
   - Short summary = 1-2 sentences
   - Typical output: 5-15 tokens

**Answer:** 5-15

---

### Question 4: Token Usage (Long Summary)

**Task:** Compare token usage between short and long summaries.

**Solution Approach:**

1. **Run with long summary:**
   - Import `4_simple_agent.yaml`
   - Set `summary_length` input to "long"
   - Execute the flow

2. **Compare with Q3 results:**
   - Long summary = 1-3 paragraphs
   - Short summary = 1-2 sentences
   - Ratio: Typically 2-5 times more tokens

3. **Calculate multiplier:**
   - If short used ~10 tokens, long might use ~30-40 tokens
   - Multiplier: 3-4x

**Answer:** 2-5 times

---

### Question 5: Modified Flow (3 Sentences)

**Task:** Modify `english_brevity` task and measure token impact.

**Solution Approach:**

1. **Create modified flow:**
   - Copy `4_simple_agent.yaml` to `4_simple_agent_modified.yaml`
   - Change `english_brevity` prompt from "1 sentence" to "3 sentences"

2. **Run both versions:**
   - Run original with `summary_length = long`
   - Run modified with `summary_length = long`

3. **Compare token counts:**
   - Original: ~1 sentence output
   - Modified: ~3 sentences output
   - Expected multiplier: 2-4x

**Answer:** 2-4 times

**Modified Flow:** See `03-orchestration/flows/4_simple_agent_modified.yaml`

---

### Question 6: Production Best Practices

**Task:** Determine best approach for production environments.

**Solution Approach:**

1. **Consider requirements:**
   - Determinism: Same input always produces same output
   - Repeatability: Can reproduce results exactly
   - Compliance: Meets regulatory and audit requirements

2. **Evaluate options:**
   - **AI Agents:** Non-deterministic, variable outputs
   - **Traditional Task Flows:** Deterministic, predictable
   - **RAG Only:** Still has LLM variability
   - **Web Search Only:** Non-deterministic, external dependencies

3. **Conclusion:**
   - Traditional task flows are the only option that guarantees determinism
   - AI approaches introduce variability that may violate compliance

**Answer:** Use traditional task flows

---

## Verification Checklist

- [ ] Kestra is running locally via Docker Compose
- [ ] Gemini API key is configured in Kestra secrets
- [ ] All flows from `03-orchestration/flows/` are imported
- [ ] Questions 1-2: Both chat flows executed and outputs compared
- [ ] Questions 3-4: Token usage measured for short and long summaries
- [ ] Question 5: Modified flow created and executed
- [ ] Question 6: Production requirements analyzed

---

## Troubleshooting

### Common Issues

1. **API Key Errors:**
   - Ensure GEMINI_API_KEY is correctly set in Kestra secrets
   - Verify the API key has sufficient quota

2. **Flow Import Errors:**
   - Check YAML syntax in flow files
   - Ensure all required plugins are available

3. **Token Usage Not Showing:**
   - Verify the flow completed successfully
   - Check that the provider supports token usage tracking

### Debugging Tips

```bash
# Check Kestra logs
docker-compose logs kestra

# Verify API key
echo $GEMINI_API_KEY  # Should show your key

# Test connectivity
curl -v https://generativelanguage.googleapis.com/
```

---

## Additional Resources

- [Kestra Documentation](https://kestra.io/docs/)
- [Kestra AI Plugin Documentation](https://kestra.io/plugins/plugin-ai/)
- [LLM Zoomcamp Module 3 Lessons](https://github.com/DataTalksClub/llm-zoomcamp/tree/main/03-orchestration/lessons)
- [Homework Submission Form](https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw3)

---

## Submission Instructions

1. **Ensure all files are in place:**
   - All flow files in `03-orchestration/flows/`
   - Answer documentation in `homework-solutions/`
   - Docker configuration files

2. **Push to GitHub:**
   ```bash
   git add .
   git commit -m "Module 3 Homework Solutions"
   git push origin main
   ```

3. **Submit via form:**
   - Visit: https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw3
   - Enter your GitHub repository URL
   - Provide any additional comments

4. **Verify submission:**
   - Check that all required files are accessible
   - Ensure the repository is public (or accessible to instructors)
