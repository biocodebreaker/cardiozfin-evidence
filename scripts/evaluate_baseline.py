#!/usr/bin/env python3
"""Evaluate BM25 edge recovery with publication-disjoint calibration and abstention."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from cardiozfin.retrieval import Candidate, rank_candidates


def read_records(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def publication_bucket(publication_id: str, seed: int) -> float:
    digest = hashlib.sha256(f"{seed}:{publication_id}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16) / 0x100000000


def split_records(records: list[dict[str, str]], seed: int) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    train: list[dict[str, str]] = []
    calibration: list[dict[str, str]] = []
    test: list[dict[str, str]] = []
    for record in records:
        publication_id = record["publication_id"] or f"missing:{record['record_id']}"
        bucket = publication_bucket(publication_id, seed)
        (train if bucket < 0.6 else calibration if bucket < 0.8 else test).append(record)
    return train, calibration, test


def query_for(record: dict[str, str]) -> str:
    return " ".join(value for value in (
        record["anatomy_subterm_name"], record["phenotype_keyword_name"], record["phenotype_tag"]
    ) if value)


def retrieve(record: dict[str, str], index: list[dict[str, str]]) -> tuple[list[Candidate], int | None]:
    candidates = rank_candidates(index, query_for(record), limit=50)
    for rank, candidate in enumerate(candidates, start=1):
        if candidate.gene_id == record["gene_id"]:
            return candidates, rank
    return candidates, None


def calibration_samples(records: list[dict[str, str]], index: list[dict[str, str]]) -> list[tuple[float, int]]:
    samples: list[tuple[float, int]] = []
    for record in records:
        candidates, rank = retrieve(record, index)
        if not candidates or candidates[0].retrieval_score <= 0:
            continue
        samples.append((candidates[0].retrieval_score, int(rank == 1)))
    return samples


def fit_platt(samples: list[tuple[float, int]]) -> tuple[float, float, str]:
    labels = {label for _, label in samples}
    if len(labels) < 2:
        return 1.0, 0.0, "insufficient_calibration_classes"
    scale, offset = 0.0, 0.0
    regularization = 1e-3
    for _ in range(100):
        gradient_scale = gradient_offset = 0.0
        h_scale = h_offset = h_cross = 1e-8
        for score, label in samples:
            feature = math.log1p(max(score, 0.0))
            logit = max(min(scale * feature + offset, 40.0), -40.0)
            probability = 1.0 / (1.0 + math.exp(-logit))
            residual = probability - label
            gradient_scale += residual * feature
            gradient_offset += residual
            curvature = probability * (1.0 - probability)
            h_scale += curvature * feature * feature
            h_offset += curvature
            h_cross += curvature * feature
        determinant = h_scale * h_offset - h_cross * h_cross
        gradient_scale += regularization * scale
        h_scale += regularization
        if determinant <= 0:
            break
        delta_scale = (gradient_scale * h_offset - gradient_offset * h_cross) / determinant
        delta_offset = (gradient_offset * h_scale - gradient_scale * h_cross) / determinant
        scale = max(min(scale - delta_scale, 20.0), -20.0)
        offset = max(min(offset - delta_offset, 20.0), -20.0)
        if abs(delta_scale) + abs(delta_offset) < 1e-6:
            break
    return scale, offset, "platt_logistic"


def calibrated_probability(score: float, scale: float, offset: float) -> float:
    feature = math.log1p(max(score, 0.0))
    logit = max(min(scale * feature + offset, 40.0), -40.0)
    return 1.0 / (1.0 + math.exp(-logit))


def choose_threshold(samples: list[tuple[float, int]], scale: float, offset: float, target_risk: float) -> float:
    probabilities = sorted({calibrated_probability(score, scale, offset) for score, _ in samples})
    valid = []
    for threshold in probabilities:
        selected = [label for score, label in samples if calibrated_probability(score, scale, offset) >= threshold]
        if selected and 1.0 - sum(selected) / len(selected) <= target_risk:
            valid.append(threshold)
    return min(valid) if valid else 1.0


def brier(probabilities: list[float], labels: list[int]) -> float | None:
    if not labels:
        return None
    return sum((probability - label) ** 2 for probability, label in zip(probabilities, labels)) / len(labels)


def expected_calibration_error(probabilities: list[float], labels: list[int], bins: int = 10) -> float | None:
    if not labels:
        return None
    error = 0.0
    for lower in range(bins):
        selected = [
            (probability, label) for probability, label in zip(probabilities, labels)
            if lower / bins <= probability < (lower + 1) / bins or (lower == bins - 1 and probability == 1.0)
        ]
        if selected:
            error += len(selected) / len(labels) * abs(
                sum(probability for probability, _ in selected) / len(selected)
                - sum(label for _, label in selected) / len(selected)
            )
    return error


def evaluate(records: list[dict[str, str]], seed: int, target_risk: float) -> dict[str, object]:
    train, calibration, test = split_records(records, seed)
    training_genes = {record["gene_id"] for record in train}
    samples = calibration_samples(calibration, train)
    scale, offset, calibration_method = fit_platt(samples)
    threshold = choose_threshold(samples, scale, offset, target_risk)

    ranks: list[int] = []
    probabilities: list[float] = []
    labels: list[int] = []
    supported_labels: list[int] = []
    citation_complete = []
    abstention_examples: list[dict[str, object]] = []
    for record in test:
        candidates, rank = retrieve(record, train)
        if rank is None or record["gene_id"] not in training_genes:
            if len(abstention_examples) < 3:
                abstention_examples.append({
                    "query": query_for(record), "target_gene_id": record["gene_id"],
                    "decision": "abstain", "reason": "target gene absent from training index",
                })
            continue
        ranks.append(rank)
        top = candidates[0] if candidates else None
        if top is None or top.retrieval_score <= 0:
            continue
        probability = calibrated_probability(top.retrieval_score, scale, offset)
        label = int(rank == 1)
        probabilities.append(probability)
        labels.append(label)
        supported = probability >= threshold and top.context_count >= 1
        supported_labels.append(label if supported else -1)
        citation_complete.append(bool(record["publication_url"] and record["figure_url"] and record["source_url"]))
        if not supported and len(abstention_examples) < 3:
            abstention_examples.append({
                "query": query_for(record), "target_gene_id": record["gene_id"],
                "top_gene_id": top.gene_id, "calibrated_probability": probability,
                "decision": "abstain", "reason": "below calibrated support threshold",
            })

    def recall_at(limit: int) -> float | None:
        return sum(rank <= limit for rank in ranks) / len(ranks) if ranks else None

    selected = [label for label in supported_labels if label >= 0]
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "split": {
            "algorithm": "SHA-256 publication bucket; train < 0.60, calibration < 0.80, test otherwise",
            "seed": seed, "train_rows": len(train), "calibration_rows": len(calibration), "test_rows": len(test),
        },
        "calibration": {
            "method": calibration_method, "samples": len(samples), "scale": scale, "offset": offset,
            "target_risk": target_risk, "support_threshold": threshold,
        },
        "retrieval": {
            "evaluable_test_queries": len(ranks),
            "unrecoverable_or_ood_queries": len(test) - len(ranks),
            "recall_at_10": recall_at(10), "recall_at_50": recall_at(50),
            "mrr": sum(1.0 / rank for rank in ranks) / len(ranks) if ranks else None,
        },
        "uncertainty": {
            "brier_score": brier(probabilities, labels),
            "expected_calibration_error": expected_calibration_error(probabilities, labels),
            "supported_queries": len(selected),
            "selective_accuracy": sum(selected) / len(selected) if selected else None,
            "citation_complete_fraction": sum(citation_complete) / len(citation_complete) if citation_complete else None,
            "abstention_examples": abstention_examples,
        },
        "limitations": [
            "This is publication-disjoint edge-recovery proxy evaluation, not experimental validation.",
            "Unrecoverable genes are treated as out-of-distribution and are not converted into biological negatives.",
            "Calibration estimates top-ranked retrieval correctness under this generated benchmark, not probability of biological truth.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=20261227)
    parser.add_argument("--target-risk", type=float, default=0.2)
    arguments = parser.parse_args()
    report = evaluate(read_records(arguments.evidence), arguments.seed, arguments.target_risk)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
