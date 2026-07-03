# Module 4: Evaluation Homework
# LLM Zoomcamp 2026

## Homework Solutions

This directory contains the solution for Module 4 homework on Evaluation.

### Files
- `homework.py` - Main solution script
- `rag_helper.py` - Helper functions for RAG
- `evaluation_utils.py` - Evaluation utilities
- `ground-truth.csv` - Ground truth dataset for evaluation
- `answers.md` - Answers to homework questions
- `README.md` - Setup instructions

### Setup

```bash
# Install dependencies
uv add openai pydantic python-dotenv pandas gitsource

# Create .env file with your API key
echo "OPENAI_API_KEY=your_key_here" > .env

# Run the solution
python homework.py
```

### Homework Questions

1. **Q1:** Average input tokens for first 3 pages question generation
2. **Q2:** First result filename with text search
3. **Q3:** First result filename with vector search  
4. **Q4:** Hit Rate for text search
5. **Q5:** MRR for vector search
6. **Q6:** Best k value for hybrid search MRR

### Submission
Submit answers at: https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw4
