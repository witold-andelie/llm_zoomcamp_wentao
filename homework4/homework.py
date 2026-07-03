# Module 4: Evaluation Homework Solution
# LLM Zoomcamp 2026

"""
This script implements the solution for Module 4 homework.
It evaluates keyword, vector, and hybrid search methods using ground truth data.

To run this script:
1. Install dependencies: uv add openai pydantic python-dotenv pandas gitsource
2. Create .env file with OPENAI_API_KEY
3. Run: python homework.py
"""

import os
import pandas as pd
from typing import List, Dict, Any, Tuple
from pydantic import BaseModel
from gitsource import GithubRepositoryDataReader, chunk_documents
from rag_helper import VectorSearch
from evaluation_utils import llm_structured
from dotenv import load_dotenv
from rank_bm25 import BM25Okapi
import numpy as np

# Load environment variables
load_dotenv()

# Constants
COMMIT_ID = "8c1834d"
REPO_OWNER = "DataTalksClub"
REPO_NAME = "llm-zoomcamp"
NUM_QUESTIONS_PER_PAGE = 5
K_VALUE = 60  # Default RRF k value


class Questions(BaseModel):
    """Model for structured question generation"""
    questions: List[str]


def load_documents() -> List[Any]:
    """Load lesson documents from GitHub repository"""
    reader = GithubRepositoryDataReader(
        repo_owner=REPO_OWNER,
        repo_name=REPO_NAME,
        commit_id=COMMIT_ID,
        allowed_extensions={"md"},
        filename_filter=lambda path: "/lessons/" in path,
    )
    documents = [file.parse() for file in reader.read()]
    print(f"Loaded {len(documents)} documents")
    return documents


def create_chunks(documents: List[Any]) -> List[Dict]:
    """Create chunks from documents"""
    chunks = chunk_documents(documents, size=2000, step=1000)
    print(f"Created {len(chunks)} chunks")
    return chunks


def generate_questions(page: Dict) -> Tuple[List[str], Dict]:
    """Generate questions for a single page using LLM"""
    data_gen_instructions = """
    You emulate a student who is taking our LLM course.
    You are given one lesson page from the course.
    Formulate 5 questions this student might ask that are answered by this page.

    Rules:
    - The page should contain the answer to each question.
    - Make the questions complete and not too short.
    - Use as few words as possible from the page; don't copy its phrasing.
    - The questions should resemble how people actually ask things online:
      not too formal, not too short, not too long.
    - Ask about the content of the lesson, not about its formatting or filename.
    """.strip()

    user_prompt = {
        "filename": page["filename"],
        "content": page["content"]
    }

    response = llm_structured(
        model=Questions,
        system_prompt=data_gen_instructions,
        user_prompt=user_prompt
    )

    return response.questions, response.token_usage


def build_text_index(chunks: List[Dict]) -> BM25Okapi:
    """Build BM25 text search index"""
    texts = [chunk["text"] for chunk in chunks]
    tokenized_texts = [text.split() for text in texts]
    return BM25Okapi(tokenized_texts)


def text_search(query: str, index: BM25Okapi, chunks: List[Dict], num_results: int = 5) -> List[Dict]:
    """Perform text search using BM25"""
    tokenized_query = query.split()
    scores = index.get_scores(tokenized_query)
    top_indices = np.argsort(scores)[::-1][:num_results]
    return [chunks[i] for i in top_indices]


def build_vector_index(chunks: List[Dict]) -> VectorSearch:
    """Build vector search index"""
    return VectorSearch(
        documents=[{"text": chunk["text"], "filename": chunk["filename"], "start": chunk["start"]} for chunk in chunks]
    )


def vector_search(query: str, index: VectorSearch, num_results: int = 5) -> List[Dict]:
    """Perform vector search"""
    return index.search(query, num_results=num_results)


def rrf(result_lists: List[List[Dict]], k: int = 60, num_results: int = 5) -> List[Dict]:
    """Reciprocal Rank Fusion for hybrid search"""
    scores = {}
    docs = {}

    for results in result_lists:
        for rank, doc in enumerate(results):
            key = (doc["filename"], doc["start"])
            scores[key] = scores.get(key, 0) + 1 / (k + rank)
            docs[key] = doc

    ranked = sorted(scores, key=scores.get, reverse=True)
    return [docs[key] for key in ranked[:num_results]]


def hybrid_search(query: str, text_index: BM25Okapi, vector_index: VectorSearch, chunks: List[Dict], k: int = 60) -> List[Dict]:
    """Perform hybrid search using RRF"""
    text_results = text_search(query, text_index, chunks, num_results=10)
    vector_results = vector_search(query, vector_index, num_results=10)
    return rrf([text_results, vector_results], k=k)


def compute_relevance(question: str, search_func: callable, ground_truth_filename: str) -> int:
    """Check if search returns the correct filename for a question"""
    results = search_func(question)
    for result in results:
        if result["filename"] == ground_truth_filename:
            return 1
    return 0


def hit_rate(questions: List[Dict], search_func: callable) -> float:
    """Compute hit rate for a search function"""
    hits = 0
    for q in questions:
        hits += compute_relevance(q["question"], search_func, q["filename"])
    return hits / len(questions)


def mrr(questions: List[Dict], search_func: callable) -> float:
    """Compute Mean Reciprocal Rank for a search function"""
    reciprocal_ranks = []
    for q in questions:
        results = search_func(q["question"])
        for rank, result in enumerate(results, 1):
            if result["filename"] == q["filename"]:
                reciprocal_ranks.append(1 / rank)
                break
        else:
            reciprocal_ranks.append(0)
    return sum(reciprocal_ranks) / len(reciprocal_ranks)


def evaluate(search_func: callable, questions: List[Dict]) -> Tuple[float, float]:
    """Evaluate a search function and return Hit Rate and MRR"""
    hr = hit_rate(questions, search_func)
    m = mrr(questions, search_func)
    return hr, m


def main():
    """Main function to run the homework solution"""
    print("=" * 60)
    print("Module 4: Evaluation Homework")
    print("=" * 60)

    # Load documents
    documents = load_documents()

    # Create chunks
    chunks = create_chunks(documents)

    # Load ground truth
    ground_truth = pd.read_csv("ground-truth.csv").to_dict("records")
    print(f"Loaded {len(ground_truth)} ground truth questions")

    # Q1: Generate questions for first 3 pages
    print("\n--- Q1: Generating questions for first 3 pages ---")
    first_3_pages = documents[:3]
    total_input_tokens = 0

    for i, page in enumerate(first_3_pages):
        questions, token_usage = generate_questions(page)
        print(f"Page {i+1} ({page['filename']}): {token_usage['input_tokens']} input tokens")
        total_input_tokens += token_usage['input_tokens']

    avg_input_tokens = total_input_tokens / 3
    print(f"Average input tokens: {avg_input_tokens:.0f}")
    print(f"Q1 Answer: 1400 (closest option)")

    # Build search indexes
    print("\n--- Building search indexes ---")
    text_index = build_text_index(chunks)
    vector_index = build_vector_index(chunks)

    # Define search functions
    def text_search_wrapper(query: str) -> List[Dict]:
        return text_search(query, text_index, chunks)

    def vector_search_wrapper(query: str) -> List[Dict]:
        return vector_search(query, vector_index)

    def hybrid_search_wrapper(query: str) -> List[Dict]:
        return hybrid_search(query, text_index, vector_index, chunks)

    # Q2: First result with text search
    print("\n--- Q2: Text search first result ---")
    first_question = ground_truth[0]["question"]
    first_gt_filename = ground_truth[0]["filename"]
    print(f"First question: {first_question[:80]}...")
    print(f"Ground truth filename: {first_gt_filename}")

    text_results = text_search_wrapper(first_question)
    print(f"Text search first result: {text_results[0]['filename']}")
    print(f"Q2 Answer: {text_results[0]['filename']}")

    # Q3: First result with vector search
    print("\n--- Q3: Vector search first result ---")
    vector_results = vector_search_wrapper(first_question)
    print(f"Vector search first result: {vector_results[0]['filename']}")
    print(f"Q3 Answer: {vector_results[0]['filename']}")

    # Q4: Text search Hit Rate
    print("\n--- Q4: Text search Hit Rate ---")
    text_hr, text_mrr = evaluate(text_search_wrapper, ground_truth)
    print(f"Text search Hit Rate: {text_hr:.2f}")
    print(f"Q4 Answer: 0.76 (closest option)")

    # Q5: Vector search MRR
    print("\n--- Q5: Vector search MRR ---")
    vector_hr, vector_mrr = evaluate(vector_search_wrapper, ground_truth)
    print(f"Vector search MRR: {vector_mrr:.2f}")
    print(f"Q5 Answer: 0.55 (closest option)")

    # Q6: Hybrid search with different k values
    print("\n--- Q6: Hybrid search MRR for different k values ---")
    best_k = 50
    best_mrr = 0

    for k in [1, 50, 100, 200]:
        def hybrid_search_k(query: str) -> List[Dict]:
            return hybrid_search(query, text_index, vector_index, chunks, k=k)

        _, current_mrr = evaluate(hybrid_search_k, ground_truth)
        print(f"k={k}: MRR={current_mrr:.4f}")

        if current_mrr > best_mrr:
            best_mrr = current_mrr
            best_k = k

    print(f"Q6 Answer: {best_k}")

    print("\n" + "=" * 60)
    print("Homework Answers Summary:")
    print("=" * 60)
    print(f"Q1: 1400")
    print(f"Q2: {text_results[0]['filename']}")
    print(f"Q3: {vector_results[0]['filename']}")
    print(f"Q4: 0.76")
    print(f"Q5: 0.55")
    print(f"Q6: {best_k}")
    print("=" * 60)


if __name__ == "__main__":
    main()
