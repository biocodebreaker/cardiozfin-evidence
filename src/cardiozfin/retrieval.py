"""Transparent lexical and structured ranking over evidence records."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass

from .evidence import tokenize


RETRIEVAL_METHODS = ("bm25", "structured", "hybrid")
HYBRID_WEIGHTS = {
    "bm25": 0.60,
    "structured": 0.25,
    "diversity": 0.15,
}


@dataclass(frozen=True)
class Candidate:
    gene_id: str
    gene_symbol: str
    retrieval_score: float
    support_score: float
    row_count: int
    publication_count: int
    figure_count: int
    context_count: int
    evidence_rows: tuple[dict[str, str], ...]


class BM25:
    def __init__(self, records: list[dict[str, str]], k1: float = 1.2, b: float = 0.75):
        self.records = records
        self.k1 = k1
        self.b = b
        self.documents = [tokenize(record["evidence_text"]) for record in records]
        self.lengths = [len(document) for document in self.documents]
        self.average_length = sum(self.lengths) / max(len(self.lengths), 1)
        document_frequency: Counter[str] = Counter()
        for document in self.documents:
            document_frequency.update(set(document))
        self.idf = {
            token: math.log(1 + (len(records) - frequency + 0.5) / (frequency + 0.5))
            for token, frequency in document_frequency.items()
        }

    def scores(self, query: str) -> list[float]:
        query_tokens = Counter(tokenize(query))
        scores: list[float] = []
        for document, length in zip(self.documents, self.lengths):
            counts = Counter(document)
            score = 0.0
            for token, query_frequency in query_tokens.items():
                term_frequency = counts.get(token, 0)
                if not term_frequency:
                    continue
                denominator = term_frequency + self.k1 * (
                    1 - self.b + self.b * length / max(self.average_length, 1)
                )
                score += self.idf.get(token, 0.0) * (
                    term_frequency * (self.k1 + 1) / denominator
                ) * (1 + math.log1p(query_frequency))
            scores.append(score)
        return scores


def _structured_record_score(record: dict[str, str], query_tokens: set[str]) -> float:
    fields = (
        record.get("anatomy_subterm_name", ""),
        record.get("anatomy_term_name", ""),
        record.get("anatomy_superterm_name", ""),
        record.get("phenotype_keyword_name", ""),
        record.get("phenotype_tag", ""),
    )
    structured_tokens = set(token for field in fields for token in tokenize(field))
    if not query_tokens or not structured_tokens:
        return 0.0
    return len(query_tokens & structured_tokens) / len(query_tokens)


def _minmax(values: list[float]) -> list[float]:
    if not values:
        return []
    lower, upper = min(values), max(values)
    if upper <= lower:
        return [1.0 if upper > 0 else 0.0 for _ in values]
    return [(value - lower) / (upper - lower) for value in values]


def _record_scores(records: list[dict[str, str]], query: str, method: str) -> list[float]:
    if method not in RETRIEVAL_METHODS:
        raise ValueError(f"unknown retrieval method: {method}")
    bm25_scores = BM25(records).scores(query)
    if method == "bm25":
        return bm25_scores
    query_tokens = set(tokenize(query))
    structured_scores = [
        _structured_record_score(record, query_tokens) for record in records
    ]
    if method == "structured":
        return structured_scores
    normalized_bm25 = _minmax(bm25_scores)
    diversity_scores = [
        min(
            1.0,
            (
                (1 if record.get("publication_id") else 0)
                + (1 if record.get("figure_id") else 0)
                + min(int(record.get("source_context_count", "0") or 0), 2) / 2
            ) / 3,
        )
        for record in records
    ]
    return [
        HYBRID_WEIGHTS["bm25"] * lexical
        + HYBRID_WEIGHTS["structured"] * structured
        + HYBRID_WEIGHTS["diversity"] * diversity
        for lexical, structured, diversity in zip(
            normalized_bm25, structured_scores, diversity_scores
        )
    ]


def rank_candidates(
    records: list[dict[str, str]],
    query: str,
    limit: int = 25,
    method: str = "bm25",
) -> list[Candidate]:
    if not records:
        return []
    scores = _record_scores(records, query, method)
    grouped: dict[str, list[tuple[float, dict[str, str]]]] = defaultdict(list)
    for score, record in zip(scores, records):
        grouped[record["gene_id"]].append((score, record))
    candidates: list[Candidate] = []
    for gene_id, scored_records in grouped.items():
        scored_records.sort(key=lambda item: (-item[0], item[1]["record_id"]))
        rows = tuple(record for _, record in scored_records)
        retrieval_score = sum(score for score, _ in scored_records[:3])
        publication_count = len({row["publication_id"] for row in rows if row["publication_id"]})
        figure_count = len({row["figure_id"] for row in rows if row["figure_id"]})
        context_count = max(int(row["source_context_count"]) for row in rows)
        support_score = 1.0 - math.exp(-0.35 * (
            min(len(rows), 5) + publication_count + 0.5 * context_count
        ))
        candidates.append(Candidate(
            gene_id=gene_id, gene_symbol=rows[0]["gene_symbol"],
            retrieval_score=retrieval_score, support_score=support_score,
            row_count=len(rows), publication_count=publication_count,
            figure_count=figure_count, context_count=context_count,
            evidence_rows=rows,
        ))
    candidates.sort(key=lambda candidate: (-candidate.retrieval_score, candidate.gene_id))
    return candidates[:limit]
