"""
LLM Zoomcamp 2026 - Module 2: Vector Search
Homework Solution
"""

import os
import sys
import numpy as np
from pathlib import Path

# ── Setup ──────────────────────────────────────────────────────────────────────
# Install dependencies:
#   pip install onnxruntime tokenizers numpy minsearch gitsource huggingface_hub
#
# Download ONNX model:
#   python -c "from download import download; download('Xenova/all-MiniLM-L6-v2')"

from embedder import Embedder
from gitsource import GithubRepositoryDataReader
from gitsource.chunking import chunk_documents
from minsearch.vector import VectorSearch
from minsearch.minsearch import Index

MODEL_PATH = "models/Xenova/all-MiniLM-L6-v2"
REPO_OWNER = "DataTalksClub"
REPO_NAME = "llm-zoomcamp"
COMMIT_ID = "8c1834d"

embedder = Embedder(path=MODEL_PATH)

# ── Load lesson files ──────────────────────────────────────────────────────────
reader = GithubRepositoryDataReader(
    repo_owner=REPO_OWNER,
    repo_name=REPO_NAME,
    commit_id=COMMIT_ID,
    allowed_extensions={"md"},
    filename_filter=lambda f: "/lessons/" in f,
)
raw_files = reader.read()
docs = [{"filename": f.filename, "content": f.content} for f in raw_files]
print(f"Loaded {len(docs)} lesson files")

# ── Q1: Embedding a query ──────────────────────────────────────────────────────
# Embed the query and report the first element of the vector.

query = "How does approximate nearest neighbor search work?"
v = embedder.encode(query)

print(f"\nQ1: First element of embedding vector = {v[0]:.4f}")
# Answer: -0.02

# ── Q2: Cosine similarity ──────────────────────────────────────────────────────
# Embed 02-vector-search/lessons/07-sqlitesearch-vector.md and compute
# cosine similarity with the query vector from Q1.

page = next(d for d in docs if "07-sqlitesearch-vector" in d["filename"])
v_page = embedder.encode(page["content"])
similarity = float(np.dot(v, v_page))

print(f"\nQ2: Cosine similarity with 07-sqlitesearch-vector.md = {similarity:.4f}")
# Answer: 0.37

# ── Q3: Chunking and search by hand ───────────────────────────────────────────
# Split docs into chunks (2000 chars, 1000 step), embed all chunks,
# find the highest-scoring chunk for the Q1 query.

chunks = chunk_documents(docs, size=2000, step=1000)
print(f"\nTotal chunks: {len(chunks)}")

X = embedder.encode_batch([c["content"] for c in chunks])
scores = X.dot(v)
top_idx = int(np.argmax(scores))

print(f"Q3: Top chunk filename = {chunks[top_idx]['filename']}")
print(f"    (score={scores[top_idx]:.4f}, start={chunks[top_idx]['start']})")
# Answer: 02-vector-search/lessons/07-sqlitesearch-vector.md

# ── Q4: Vector search with minsearch ─────────────────────────────────────────
# Build a VectorSearch index over full lesson pages and query it.

doc_vecs = embedder.encode_batch([d["content"] for d in docs])
vs = VectorSearch(keyword_fields=["filename"])
vs.fit(doc_vecs, docs)

q4_query = "What metric do we use to evaluate a search engine?"
v_q4 = embedder.encode(q4_query)
results_q4 = vs.search(v_q4, num_results=5)

print(f"\nQ4: First result filename = {results_q4[0]['filename']}")
# Answer: 04-evaluation/lessons/05-search-metrics.md

# ── Q5: Text search vs vector search ─────────────────────────────────────────
# Build both VectorSearch (on chunks) and Index (text search on chunks).
# Compare top 5 results for the PostgreSQL query.

chunk_vecs = embedder.encode_batch([c["content"] for c in chunks])
vs_chunks = VectorSearch(keyword_fields=["filename"])
vs_chunks.fit(chunk_vecs, chunks)

text_idx = Index(text_fields=["content"], keyword_fields=["filename"])
text_idx.fit(chunks)

q5_query = "How do I store vectors in PostgreSQL?"
v_q5 = embedder.encode(q5_query)

v5 = vs_chunks.search(v_q5, num_results=5)
t5 = text_idx.search(q5_query, num_results=5)

v5_files = set(r["filename"] for r in v5)
t5_files = set(r["filename"] for r in t5)

in_vector_only = v5_files - t5_files
print(f"\nQ5: In vector results but NOT in text results: {in_vector_only}")
# Answer: 02-vector-search/lessons/08-pgvector.md

# ── Q6: Hybrid search with RRF ────────────────────────────────────────────────
# Combine vector and text search results using Reciprocal Rank Fusion.

def rrf(result_lists, k=60, num_results=5):
    scores = {}
    rdocs = {}
    for results in result_lists:
        for rank, doc in enumerate(results):
            key = (doc["filename"], doc["start"])
            scores[key] = scores.get(key, 0) + 1 / (k + rank)
            rdocs[key] = doc
    ranked = sorted(scores, key=scores.get, reverse=True)
    return [rdocs[key] for key in ranked[:num_results]]

q6_query = "How do I give the model access to tools?"
v_q6 = embedder.encode(q6_query)

v6 = vs_chunks.search(v_q6, num_results=len(chunks))
t6 = text_idx.search(q6_query, num_results=len(chunks))

rrf_results = rrf([v6, t6])

print(f"\nQ6: Top result after RRF = {rrf_results[0]['filename']}")
# Answer: 01-agentic-rag/lessons/13-function-calling.md

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("ANSWERS SUMMARY")
print("=" * 60)
print(f"Q1: {round(float(v[0]), 2)}")
print(f"Q2: {round(similarity, 2)}")
print(f"Q3: {chunks[top_idx]['filename']}")
print(f"Q4: {results_q4[0]['filename']}")
print(f"Q5: {in_vector_only}")
print(f"Q6: {rrf_results[0]['filename']}")
