# LLM Zoomcamp Module 3: AI Orchestration with Kestra

## Homework Solutions

This repository contains my solutions for Module 3 homework of the LLM Zoomcamp course.

### Course Overview
Module 3 focuses on AI Orchestration using Kestra, covering:
- Context engineering for LLMs
- Retrieval Augmented Generation (RAG) workflows
- AI Agent systems
- Multi-agent collaboration
- Production best practices

### Homework Structure

The homework consists of 6 questions that require:
1. Understanding context engineering principles
2. Comparing RAG vs non-RAG approaches
3. Analyzing token usage patterns
4. Modifying existing flows
5. Understanding production best practices

### Files in this Repository

- `03-orchestration/flows/` - Contains the flow files for Kestra
- `homework-solutions/` - Contains solutions and documentation
- `docker-compose.yml` - Docker configuration for Kestra
- `README.md` - This file

### Setup Instructions

1. Clone this repository
2. Set up Kestra using Docker Compose
3. Configure your API keys (Gemini, OpenAI, etc.)
4. Import the flows from the `03-orchestration/flows/` directory

### Running the Flows

To run the homework flows:

```bash
# Start Kestra
docker-compose up -d

# Access Kestra UI at http://localhost:8080
# Import flows from the flows directory
```

### Homework Answers

See `homework-solutions/answers.md` for detailed answers to all 6 questions.
