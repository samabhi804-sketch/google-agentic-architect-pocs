# 03 — RAG Agent over Architecture Standards

An assistant that answers from team standards documents, with citations,
and refuses when the documents do not cover the question.

**Exam domain:** Developing custom agents (~33%).

## Pipeline

1. **Chunking** — markdown split on headings; heading travels with the chunk
2. **Indexing** — TF-IDF vectors, dependency-free (`retrieval.py`)
3. **Retrieval** — cosine similarity, top-k, relevance floor for honest
   "not in the docs" answers
4. **Grounding** — agent must cite source document + heading per claim

The local TF-IDF index is the stand-in for Agent Search / Vector Search.
Production swap: embeddings + managed index replace `retrieval.py`; the
agent, tool contract and guardrails stay the same. Keyword retrieval
misses synonyms ("freshness" vs "latency") — that limitation is exactly
what embeddings fix, and worth stating in an interview.

## Status

Code-complete. 6 unit tests pass, including retrieval relevance and the
no-match refusal path. Not yet run against a live model; needs a Gemini
API key or programme Skills credits.

## Run

```bash
pip install -r requirements.txt
export GOOGLE_API_KEY=...
adk run .   # or: adk web
```
