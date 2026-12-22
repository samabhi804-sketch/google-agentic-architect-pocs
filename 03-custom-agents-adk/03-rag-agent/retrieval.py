"""Tiny TF-IDF retrieval over local markdown docs.

Framework-free and dependency-free so the retrieval logic is unit-testable
without a model, an API key, or a vector database. In production this layer
is what Agent Search / Vector Search replaces: same contract
(query -> ranked chunks with source), better semantics (embeddings instead
of keyword overlap).

RAG pipeline demonstrated here:
1. Chunking: split documents on headings, keep the heading with the chunk
2. Indexing: TF-IDF vectors per chunk
3. Retrieval: cosine similarity, top-k, with a relevance floor so the
   agent can honestly say "not in the docs" instead of hallucinating
4. Grounding: every chunk carries its source file and heading for citation
"""

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "are", "for",
    "with", "on", "by", "what", "how", "when", "does", "do", "must",
}


@dataclass
class Chunk:
    source: str
    heading: str
    text: str


def chunk_markdown(source: str, content: str) -> list[Chunk]:
    """Split markdown into heading-scoped chunks."""
    chunks: list[Chunk] = []
    heading = "Introduction"
    lines: list[str] = []

    def flush() -> None:
        text = "\n".join(lines).strip()
        if text:
            chunks.append(Chunk(source=source, heading=heading, text=text))

    for line in content.splitlines():
        if line.startswith("#"):
            flush()
            heading = line.lstrip("#").strip()
            lines = []
        else:
            lines.append(line)
    flush()
    return chunks


def tokenize(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-z0-9]+", text.lower())
        if token not in STOPWORDS and len(token) > 2
    ]


class TfidfIndex:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        doc_tokens = [tokenize(f"{c.heading} {c.text}") for c in chunks]
        doc_freq = Counter()
        for tokens in doc_tokens:
            doc_freq.update(set(tokens))
        total = len(chunks) or 1
        self.idf = {
            term: math.log((total + 1) / (count + 1)) + 1
            for term, count in doc_freq.items()
        }
        self.vectors = [self._vectorize(tokens) for tokens in doc_tokens]

    def _vectorize(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        vector = {
            term: (1 + math.log(count)) * self.idf.get(term, 1.0)
            for term, count in counts.items()
        }
        norm = math.sqrt(sum(value * value for value in vector.values())) or 1.0
        return {term: value / norm for term, value in vector.items()}

    def search(self, query: str, top_k: int = 3, min_score: float = 0.05) -> list[dict]:
        query_vector = self._vectorize(tokenize(query))
        scored = []
        for chunk, vector in zip(self.chunks, self.vectors):
            score = sum(
                weight * vector.get(term, 0.0)
                for term, weight in query_vector.items()
            )
            if score >= min_score:
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            {
                "source": chunk.source,
                "heading": chunk.heading,
                "text": chunk.text,
                "score": round(score, 3),
            }
            for score, chunk in scored[:top_k]
        ]


def load_index(docs_dir: Path) -> TfidfIndex:
    chunks: list[Chunk] = []
    for path in sorted(docs_dir.glob("*.md")):
        chunks.extend(chunk_markdown(path.name, path.read_text()))
    return TfidfIndex(chunks)
