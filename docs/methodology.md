# Implemented methodology slice

This repository now contains a bounded, reproducible computational feasibility
pilot. It is evidence retrieval, not a trained multimodal foundation model and
not experimental validation.

## 1. Ontology-filtered evidence

`scripts/build_evidence_table.py` reads ZFIN's phenotype-of-zebrafish-genes
report and retains records whose first affected anatomy term is reachable from
`ZFA:0000010` (cardiovascular system) through the explicitly declared `is_a`
and `part of` relations in `config/cardiovascular_ontology.json`. The original
ZFIN IDs, source row, publication ID, figure ID, and source URLs are retained.

The table also records contextual links to CRISPR, fish–figure, and disease
model reports. These are context indicators, not independent proof of a gene's
causal role.

## 2. Retrieval baseline

`scripts/run_retrieval.py` applies BM25 with `k1=1.2` and `b=0.75` to the
evidence text, then aggregates the top three record scores per gene. The output
contains source-record, publication, and figure URLs for every candidate. The
`support_score` is an interpretable evidence-density heuristic; it is not a
calibrated probability.

## 3. Retrieval ablation

`scripts/evaluate_ablation.py` compares three transparent methods on the same
publication-disjoint split: the existing BM25 baseline, exact token overlap over
anatomy and phenotype fields, and a declared hybrid. The hybrid combines min-max
normalized BM25 (0.60), structured overlap (0.25), and source diversity (0.15);
source diversity counts publication and figure presence plus capped contextual
links. All methods aggregate the top three row scores per gene.

On the current 1,041-row snapshot, BM25 reaches Recall@10 0.500 and MRR 0.179
across 20 evaluable queries; structured retrieval reaches Recall@10 0.409 and MRR
0.201 across 22; and the initial hybrid reaches Recall@10 0.381 and MRR 0.131
across 21. Recall@50 is 1.000 for each method. These results do not support
claiming that the hybrid improves retrieval, and the different evaluable-query
counts are reported rather than hidden.

This ablation measures held-out ZFIN edge recovery only. It does not validate
causal biology, calibration, or experimental utility.

## 4. Calibration and abstention

`scripts/evaluate_baseline.py` uses a deterministic SHA-256 publication split:
60% training, 20% calibration, and 20% test. It fits regularized Platt
calibration on top-ranked retrieval correctness and selects the lowest
calibrated threshold meeting the declared 20% empirical calibration risk.
Genes absent from the training index are treated as out-of-distribution rather
than biological negatives. The resulting abstention examples and metrics are
written to `reports/baseline_evaluation.json`.

## 5. Reproduction

```bash
PYTHONPATH=src python3 scripts/build_evidence_table.py \
  --phenotype data/raw/phenoGeneCleanData_fish.txt \
  --anatomy-items data/raw/anatomy_item.txt \
  --anatomy-relationships data/raw/anatomy_relationship.txt \
  --ontology config/cardiovascular_ontology.json \
  --crispr data/raw/CRISPR.txt \
  --fish-figure data/raw/genofig_fish.txt \
  --disease-model data/raw/fish_model_disease.txt \
  --output reports/cardiovascular_evidence.tsv \
  --summary reports/cardiovascular_evidence_summary.json

PYTHONPATH=src python3 scripts/run_retrieval.py \
  --evidence reports/cardiovascular_evidence.tsv \
  --query "heart abnormal" \
  --output reports/candidate_genes_heart_abnormal.tsv \
  --summary reports/candidate_genes_heart_abnormal_summary.json

PYTHONPATH=src python3 scripts/evaluate_baseline.py \
  --evidence reports/cardiovascular_evidence.tsv \
  --output reports/baseline_evaluation.json

PYTHONPATH=src python3 scripts/evaluate_ablation.py \
  --evidence reports/cardiovascular_evidence.tsv \
  --output reports/retrieval_ablation.json
```

For the integrated gene-to-phenotype audit and metadata-only visual manifest:

```bash
PYTHONPATH=src python3 scripts/build_cardiovascular_audit.py \
  --phenotype data/raw/phenoGeneCleanData_fish.txt \
  --anatomy-items data/raw/anatomy_item.txt \
  --anatomy-relationships data/raw/anatomy_relationship.txt \
  --ontology config/cardiovascular_ontology.json \
  --edges reports/cardiovascular_gene_phenotype_edges.tsv \
  --rarity reports/phenotype_rarity_profile.tsv \
  --benchmark reports/gene_phenotype_benchmark.json

PYTHONPATH=src:. python3 scripts/build_image_manifest.py \
  --edges reports/cardiovascular_gene_phenotype_edges.tsv \
  --fish-figure data/raw/genofig_fish.txt \
  --output reports/zfin_figure_manifest.tsv
```

## 6. Integrated rarity and leakage audit

The integrated audit is deliberately separate from record-to-gene retrieval. It
uses a deterministic gene-level split, computes label popularity from training
genes only, reports unseen test labels, stratifies results by rarity, and measures
publication overlap across the gene split. See `docs/integration_audit.md` and
`reports/gene_phenotype_benchmark.json`.

The visual manifest is metadata-only. No image bytes are downloaded or committed,
and `rights_status` remains unverified until a future source-specific permission
review is complete.

## 7. Interpretation boundary

The current evaluation is a publication-disjoint edge-recovery proxy. It does
not establish causal biology, calibrated probability of disease, multimodal
representation quality, or experimental validity. Those require the missing
experimental labels, image/video access, and collaboration protocol described
in `RESEARCH_PLAN.md`.

## 8. Typed evidence graph and cards

`scripts/build_evidence_graph.py` constructs a row-level graph with typed nodes
for genes, evidence records, phenotypes, anatomy terms, fish, publications,
figures, CRISPR reagents, and disease terms. Each edge retains the source report,
source row, input-report SHA-256, and record checksum. Evidence records are keyed
by ZFIN record ID plus source row so repeated IDs cannot collapse distinct
annotations.

`scripts/generate_evidence_cards.py` turns ranked candidates into structured
cards. Each claim includes its ZFIN evidence-record, gene, fish, publication, and
figure URLs, plus graph node/edge IDs and row-level provenance. Retrieval labels
remain explicitly heuristic until a query-distribution-specific calibrated
policy is applied.
