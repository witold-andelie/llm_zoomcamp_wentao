"""Starter code for the monitoring homework.

Sets up the text-search RAG from homework 1 and a shared OpenAI-compatible client.
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

from gitsource import GithubRepositoryDataReader
from minsearch import Index

from rag_helper import RAGBase

load_dotenv()

COMMIT = "8c1834d"

# --- Load the course lessons (same as HW1, HW2, HW4) ---
reader = GithubRepositoryDataReader(
    repo_owner="DataTalksClub",
    repo_name="llm-zoomcamp",
    commit_id=COMMIT,
    allowed_extensions={"md"},
    filename_filter=lambda path: "/lessons/" in path,
)
documents = [file.parse() for file in reader.read()]

index = Index(text_fields=["content"], keyword_fields=["filename"])
index.fit(documents)

# Support OPENAI_BASE_URL for OpenAI-compatible providers (DeepSeek, etc.)
_client_kwargs = {}
if os.getenv("OPENAI_BASE_URL"):
    _client_kwargs["base_url"] = os.getenv("OPENAI_BASE_URL")
if os.getenv("OPENAI_API_KEY"):
    _client_kwargs["api_key"] = os.getenv("OPENAI_API_KEY")

client = OpenAI(**_client_kwargs)
rag = RAGBase(
    index=index,
    llm_client=client,
    model=os.getenv("LLM_MODEL", "gpt-5.4-mini"),
)

if __name__ == "__main__":
    query = "How does the agentic loop keep calling the model until it stops?"
    answer = rag.rag(query)
    print(answer)
