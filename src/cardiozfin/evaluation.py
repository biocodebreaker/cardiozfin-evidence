"""Leakage-resistant retrieval evaluation helpers."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable

from .retrieval import RETRIEVAL_METHODS, rank_candidates


def publication_bucket(publication_id: str, seed: int) -> float:
    digest = hashlib.sha256(f"{seed}:{publication_id}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16) / 0x100000000


def split_records(
    records: list[dict[str, str]], seed: int
) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    train: list[dict[str, str]] = []
    calibration: list[dict[str, str]] = []
    test: list[dict[str, str]] = []
    for record in records:
        publication_id = record["publication_id"] or f"missing:{record['record_id']}"
        bucket = publication_bucket(publication_id, seed)
        (train if bucket < 0.6 else calibration if bucket < 0.8 else test).append(record)
    return train, calibration, test


def query_for(record: dict[str, str]) -> str:
    return " ".join(
        value
        for value in (
            record["anatomy_subterm_name"],
            record["phenotype_keyword_name"],
            record["phenotype_tag"],
        )
        if value
    )


def _reciprocal_rank(rank: int | None) -> float:
    return 1.0 / rank if rank is not None else 0.0


def evaluate_method(
    records: list[dict[str, str]],
    method: str,
    seed: int,
    limit: int = 50,
) -> dict[str, object]:
    if method not in RETRIEVAL_METHODS:
        raise ValueError(f"unknown retrieval method: {method}")
    train, _, test = split_records(records, seed)
    training_genes = {record["gene_id"] for record in train}
    ranks: list[int] = []
    unrecoverable = 0
    for record in test:
        candidates = rank_candidates(train, query_for(record), limit=limit, method=method)
        rank = next(
            (rank for rank, candidate in enumerate(candidates, start=1)
             if candidate.gene_id == record["gene_id"]),
            None,
        )
        if record["gene_id"] not in training_genes or rank is None:
            unrecoverable += 1
            continue
        ranks.append(rank)

    def recall_at(cutoff: int) -> float | None:
        return sum(rank <= cutoff for rank in ranks) / len(ranks) if ranks else None

    return {
        "method": method,
        "evaluable_test_queries": len(ranks),
        "unrecoverable_or_ood_queries": unrecoverable,
        "recall_at_10": recall_at(10),
        "recall_at_50": recall_at(50),
        "mrr": sum(_reciprocal_rank(rank) for rank in ranks) / len(ranks) if ranks else None,
    }


def evaluate_ablation(
    records: list[dict[str, str]],
    seed: int,
    methods: Iterable[str] = RETRIEVAL_METHODS,
    limit: int = 50,
) -> dict[str, object]:
    selected_methods = list(methods)
    return {
        "split": {
            "algorithm": "SHA-256 publication bucket; train < 0.60, calibration < 0.80, test otherwise",
            "seed": seed,
            "train_rows": len(split_records(records, seed)[0]),
            "calibration_rows": len(split_records(records, seed)[1]),
            "test_rows": len(split_records(records, seed)[2]),
        },
        "evaluation": {
            "query": "held-out record anatomy subterm + phenotype keyword + phenotype tag",
            "target": "held-out record gene_id",
            "candidate_limit": limit,
            "methods": selected_methods,
            "results": [evaluate_method(records, method, seed, limit) for method in selected_methods],
        },
        "interpretation": [
            "This is publication-disjoint edge-recovery proxy evaluation, not experimental validation.",
            "The target gene is known from the held-out ZFIN annotation and is not a biological truth label.",
            "Genes absent from the training index are counted as out-of-distribution rather than biological negatives.",
        ],
    }
