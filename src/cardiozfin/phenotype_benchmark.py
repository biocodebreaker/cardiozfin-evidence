"""Leakage-aware gene-to-phenotype benchmarking for ZFIN evidence edges."""

from __future__ import annotations

import hashlib
import math
import random
from collections import Counter, defaultdict
from typing import Iterable


def composite_label(anatomy_id: str, quality_id: str) -> str:
    """Return a stable label for an anatomy-quality phenotype."""
    return f"{anatomy_id}|{quality_id}"


def rarity_profile(edges: Iterable[dict[str, str]]) -> dict[str, dict[str, int]]:
    """Count supporting genes and records for each phenotype label."""
    label_genes: dict[str, set[str]] = defaultdict(set)
    label_records: Counter[str] = Counter()
    for edge in edges:
        gene_id = edge.get("gene_id", "")
        label = edge.get("phenotype_label", "")
        if not gene_id or not label:
            continue
        label_genes[label].add(gene_id)
        label_records[label] += 1
    return {
        label: {"n_genes": len(genes), "n_records": label_records[label]}
        for label, genes in label_genes.items()
    }


def rarity_deciles(profile: dict[str, dict[str, int]]) -> dict[str, int]:
    """Assign deterministic rarity deciles, with 0 as the rarest decile."""
    labels = sorted(profile, key=lambda label: (profile[label]["n_genes"], label))
    if not labels:
        return {}
    return {
        label: min(9, index * 10 // len(labels))
        for index, label in enumerate(labels)
    }


def _stable_order(value: str, seed: int) -> str:
    return hashlib.sha256(f"{seed}|{value}".encode("utf-8")).hexdigest()


def stratified_gene_split(
    gene_labels: dict[str, set[str]],
    profile: dict[str, dict[str, int]],
    seed: int = 20261228,
    fractions: tuple[float, float, float] = (0.7, 0.1, 0.2),
) -> dict[str, str]:
    """Split genes into exact per-rarity-stratum train, dev, and test quotas."""
    if not math.isclose(sum(fractions), 1.0, abs_tol=1e-9):
        raise ValueError("split fractions must sum to one")
    deciles = rarity_deciles(profile)
    strata: dict[int, list[str]] = defaultdict(list)
    for gene_id, labels in gene_labels.items():
        observed = [deciles[label] for label in labels if label in deciles]
        stratum = min(observed) if observed else 9
        strata[stratum].append(gene_id)
    assignments: dict[str, str] = {}
    for stratum in sorted(strata):
        genes = sorted(strata[stratum], key=lambda gene: _stable_order(gene, seed))
        n_genes = len(genes)
        n_train = math.floor(n_genes * fractions[0])
        n_dev = math.floor(n_genes * fractions[1])
        n_test = n_genes - n_train - n_dev
        if n_genes >= 3:
            n_train = max(1, n_train)
            n_dev = max(1, n_dev)
            n_test = n_genes - n_train - n_dev
            if n_test < 1:
                n_test = 1
                n_train = max(1, n_train - 1)
        for gene_id in genes[:n_train]:
            assignments[gene_id] = "train"
        for gene_id in genes[n_train:n_train + n_dev]:
            assignments[gene_id] = "dev"
        for gene_id in genes[n_train + n_dev:n_train + n_dev + n_test]:
            assignments[gene_id] = "test"
    return assignments


def _reciprocal_rank(ranked: list[str], labels: set[str]) -> float:
    for index, label in enumerate(ranked, start=1):
        if label in labels:
            return 1.0 / index
    return 0.0


def _recall_at_k(ranked: list[str], labels: set[str], k: int) -> float:
    return len(set(ranked[:k]) & labels) / len(labels) if labels else 0.0


def evaluate_popularity(
    edges: Iterable[dict[str, str]],
    assignments: dict[str, str],
    profile: dict[str, dict[str, int]],
    ks: tuple[int, ...] = (10, 25, 50),
) -> dict[str, object]:
    """Evaluate a train-only label-popularity prior by held-out gene."""
    gene_labels: dict[str, set[str]] = defaultdict(set)
    gene_publications: dict[str, set[str]] = defaultdict(set)
    train_counts: Counter[str] = Counter()
    for edge in edges:
        gene_id = edge.get("gene_id", "")
        label = edge.get("phenotype_label", "")
        if not gene_id or not label or gene_id not in assignments:
            continue
        gene_labels[gene_id].add(label)
        if edge.get("publication_id"):
            gene_publications[gene_id].add(edge["publication_id"])
        if assignments[gene_id] == "train":
            train_counts[label] += 1
    ranked_labels = sorted(
        train_counts,
        key=lambda label: (-train_counts[label], label),
    )
    known_labels = set(ranked_labels)
    per_gene: list[dict[str, object]] = []
    for gene_id in sorted(gene_labels):
        if assignments.get(gene_id) != "test":
            continue
        labels = gene_labels[gene_id]
        known = labels & known_labels
        if not known:
            continue
        result: dict[str, object] = {
            "gene_id": gene_id,
            "n_labels": len(labels),
            "n_known_labels": len(known),
            "rarity_decile": min(
                (profile[label]["rarity_decile"] for label in labels if label in profile),
                default=None,
            ),
            "mrr": _reciprocal_rank(ranked_labels, known),
        }
        for k in ks:
            result[f"recall_at_{k}"] = _recall_at_k(ranked_labels, known, k)
        per_gene.append(result)
    if not per_gene:
        raise ValueError("No test genes have labels observed in the training vocabulary")
    metrics: dict[str, object] = {
        "n_test_genes_with_known_labels": len(per_gene),
        "n_test_genes_with_unseen_only_labels": sum(
            1 for gene_id, labels in gene_labels.items()
            if assignments.get(gene_id) == "test" and not labels & known_labels
        ),
        "known_label_count": len(known_labels),
        "train_label_support_is_train_only": True,
    }
    for k in ks:
        metrics[f"recall_at_{k}"] = sum(row[f"recall_at_{k}"] for row in per_gene) / len(per_gene)
    metrics["mrr"] = sum(row["mrr"] for row in per_gene) / len(per_gene)
    by_decile: dict[int, list[dict[str, object]]] = defaultdict(list)
    for row in per_gene:
        if row["rarity_decile"] is not None:
            by_decile[int(row["rarity_decile"])].append(row)
    metrics["metrics_by_rarity_decile"] = {
        str(decile): {
            "n_test_genes": len(rows),
            "mrr": sum(row["mrr"] for row in rows) / len(rows),
            **{
                f"recall_at_{k}": sum(row[f"recall_at_{k}"] for row in rows) / len(rows)
                for k in ks
            },
        }
        for decile, rows in sorted(by_decile.items())
    }
    return {
        "metrics": metrics,
        "per_gene": per_gene,
        "ranked_labels": ranked_labels,
        "gene_publications": gene_publications,
    }


def publication_overlap(
    edges: Iterable[dict[str, str]], assignments: dict[str, str]
) -> dict[str, object]:
    """Measure publication reuse across the gene-level train/test boundary."""
    gene_publications: dict[str, set[str]] = defaultdict(set)
    for edge in edges:
        gene_id = edge.get("gene_id", "")
        publication_id = edge.get("publication_id", "")
        if gene_id and publication_id:
            gene_publications[gene_id].add(publication_id)
    train_publications = {
        publication_id
        for gene_id, publications in gene_publications.items()
        if assignments.get(gene_id) == "train"
        for publication_id in publications
    }
    test_genes = [gene_id for gene_id, split in assignments.items() if split == "test"]
    overlapping = [
        gene_id for gene_id in test_genes
        if gene_publications[gene_id] & train_publications
    ]
    return {
        "train_publication_count": len(train_publications),
        "test_gene_count": len(test_genes),
        "test_genes_with_train_publication_overlap": len(overlapping),
        "test_gene_publication_overlap_rate": len(overlapping) / len(test_genes) if test_genes else 0.0,
        "interpretation": "gene-disjoint, publication-overlap-audited",
    }


def perturbed_negative_control(
    ranked_labels: list[str],
    gene_labels: dict[str, set[str]],
    assignments: dict[str, str],
    seed: int = 20261228,
) -> dict[str, float | int]:
    """Compare true test labels with a deterministic random-label control."""
    test_genes = sorted(gene_id for gene_id, split in assignments.items() if split == "test")
    label_pool = set(ranked_labels)
    true_percentiles: list[float] = []
    random_percentiles: list[float] = []
    for gene_id in test_genes:
        positives = gene_labels.get(gene_id, set()) & label_pool
        if not positives:
            continue
        for label in positives:
            true_percentiles.append(1.0 - ranked_labels.index(label) / len(ranked_labels))
        candidates = sorted(label_pool - positives)
        rng = random.Random(f"{seed}|{gene_id}")
        rng.shuffle(candidates)
        for label in candidates[:len(positives)]:
            random_percentiles.append(1.0 - ranked_labels.index(label) / len(ranked_labels))
    if not true_percentiles or not random_percentiles:
        return {"n_true": 0, "n_random": 0, "mean_true_percentile": 0.0, "mean_random_percentile": 0.0}
    return {
        "n_true": len(true_percentiles),
        "n_random": len(random_percentiles),
        "mean_true_percentile": sum(true_percentiles) / len(true_percentiles),
        "mean_random_percentile": sum(random_percentiles) / len(random_percentiles),
    }
