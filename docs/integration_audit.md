# Integrated rarity and leakage audit

This document records the safe integration of the strongest ideas from the
external ZFIN cardio-audit plan. The integration preserves this repository's
row-level provenance graph and citation cards while adding a separate
gene-to-phenotype benchmark. It does not copy external images or import
unverified external metrics.

## Comparison-material provenance

The user identifies Wajo.ai as the AI tool that produced the comparison
research plan and repository reviewed for this integration. This attribution is
recorded as user-provided provenance, not as an independently verified claim
about the tool's internal generation process. The reviewed comparison
repository was `biocodebreaker/zfin-cardio-audit` at commit
`cbc880331b33c2b337cb5c7b9f3a46d6cd9d3ed1`; the supplied DOCX was recorded during review with SHA-256
`1f64e0b1a247951aa01fc0bb2ee3c994be913ee3017b5905`. Only methodological ideas were considered, and no
comparison-repository image bytes or unverified headline metrics were imported.

## Scope

`scripts/build_cardiovascular_audit.py` reads the local ZFIN
`phenoGeneCleanData_fish.txt` snapshot, considers both post-composed anatomy
slots, retains abnormal cardiovascular annotations reachable from
`ZFA:0000010`, and writes:

- `reports/cardiovascular_gene_phenotype_edges.tsv`, a source-record edge table
  with the input SHA-256 and stable ZFIN identifiers;
- `reports/phenotype_rarity_profile.tsv`, with distinct supporting-gene counts,
  source-record counts, and deterministic rarity deciles;
- `reports/gene_phenotype_benchmark.json`, with split definitions, metrics,
  publication-overlap diagnostics, and a perturbed-pair negative control.

The current local snapshot scans 172,912 source rows and retains 1,067 abnormal
cardiovascular records representing 567 unique gene-phenotype edges, 276 genes,
290 anatomy-quality labels, 511 fish, and 284 publications. These are snapshot
measurements, not claims about the current live ZFIN database.

## Benchmark design

The benchmark predicts phenotype labels for genes held out at the gene level.
Genes are assigned deterministically to 70% train, 10% development, and 20% test
within rarity strata. Rarity is defined before splitting as the number of
distinct supporting genes for an anatomy-quality label. The popularity prior is
fit only on training genes. Labels absent from the training vocabulary are
reported as unseen-only test cases rather than silently scored as negatives.

The current popularity baseline scores 47 test genes with at least one known
label. It reaches Recall@10 0.290, Recall@25 0.451, Recall@50 0.586, and MRR
0.231. Seventeen additional test genes have labels unseen during training. The
perturbed-label control has mean rank percentile 0.474 versus 0.710 for true
labels. These numbers measure label recoverability under this snapshot and
baseline, not biological truth or experimental utility.

## Leakage audit

The split is gene-disjoint, but it is not publication-disjoint. Twenty-four of
64 test genes share at least one publication with a training gene, an overlap
rate of 0.375. This is reported as a limitation and prevents describing the
benchmark as a strict literature-held-out test. The existing publication-
disjoint retrieval evaluation remains the appropriate complementary check.

The benchmark also reports per-rarity-decile metrics. Rare-label performance is
not pooled with common-label performance, so future models must show whether
improvements persist in the rare tail rather than only improving common labels.

## Visual-data boundary

`scripts/build_image_manifest.py` joins existing fish-figure metadata to the
derived evidence table and records source URLs, identifiers, rights status,
and retrieval status. It never downloads image bytes. Every row currently has
`rights_status=unverified` and `retrieval_status=not_downloaded`. A future visual
experiment requires an approved source, documented reuse terms, a checksum, and
a declared preprocessing version before any bytes enter a training workspace.

## What this enables next

1. Add the missing fish-level and publication reports to the local snapshot and
   compare fish-level statements with the gene-level audit.
2. Add a publication-disjoint gene-to-phenotype benchmark as a second locked
   evaluation, not a replacement for the gene-disjoint benchmark.
3. Fit calibrated uncertainty only on development data and report risk-coverage
   curves, abstention, and rare-stratum performance.
4. Extend the metadata manifest to approved expression, video, genotype, and
   experimental records without converting missing modalities into negatives.
5. Pass only citation-complete, uncertainty-bearing candidate packages to the
   biology workflow for pre-specified CRISPR or live-imaging validation.
