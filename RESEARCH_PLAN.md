# CardioZFIN Evidence Research Plan

## 1. Project objective

Build a small, reproducible feasibility system for trustworthy zebrafish gene–phenotype discovery. Given a cardiovascular phenotype query, the system should:

1. retrieve plausible zebrafish genes;
2. ground every result in structured and textual ZFIN evidence;
3. cite the exact ZFIN and publication records used;
4. quantify uncertainty;
5. abstain when evidence is weak, contradictory, or out of distribution.

This is a deliberately bounded first milestone for the project described in the Uppsala University PhD postings. It demonstrates the foundations required for later multimodal representation learning, retrieval-augmented reasoning, and experimental validation without pretending that a complete foundation model or wet-lab validation has already been completed.

## 2. Working hypothesis

Ontology-normalized structured evidence combined with publication and figure provenance will retrieve rare cardiovascular gene–phenotype links more reliably than text-only retrieval. Source diversity and calibrated abstention should improve selective accuracy when the system is allowed not to answer.

## 3. Data scope

The full configuration declares the following official reports for the broader project scope:

- gene-level phenotype annotations;
- fish-level abnormal and normal phenotypes;
- fish–figure relations;
- gene-expression phenotypes;
- gene expression by developmental stage and anatomy term;
- ZFIN bibliography;
- human disease models;
- CRISPR reagents;
- manually curated human–zebrafish orthology;
- zebrafish anatomy terms and anatomy relationships for ontology closure.

The application snapshot currently recorded in `data/raw/application-manifest.json` contains the four phenotype/context reports plus the two anatomy reports required for the implemented pilot. The remaining configured reports are future inputs and must not be described as already ingested.

The download configuration is versioned in `config/zfin_reports.json`. Each snapshot is sequential, timestamped in UTC, and recorded with a SHA-256 checksum. ZFIN report files are not committed to Git because they are large, updated regularly, and remain governed by ZFIN's distribution and copyright terms.

## 4. Cardiovascular subset

Create the cardiovascular subset using ontology closure rather than a fixed keyword list. Start from cardiovascular anatomy and phenotype terms covering the heart, chambers, myocardium, endocardium, valves, blood vessels, circulation, blood flow, and cardiac contraction. Include descendant terms and retain the original ontology identifiers so that each filtering decision is auditable.

Do not interpret absence of a ZFIN annotation as a true negative. The dataset is positive–unlabeled: an unannotated gene may be unstudied rather than biologically unrelated.

## 5. Evidence graph

Construct a typed graph with nodes for genes, fish/genotypes, phenotypes, anatomical structures, developmental stages, figures, publications, disease terms, orthologues, and CRISPR reagents. Store edges together with their ZFIN identifiers, source report, publication identifier, and retrieval snapshot.

Each candidate result becomes an evidence card containing:

- candidate gene and ZFIN identifier;
- normalized cardiovascular phenotype;
- anatomical structure and developmental stage;
- genotype or fish identifier;
- figure and publication identifiers;
- human orthology or disease-model context when present;
- CRISPR reagent context when present;
- source URLs;
- evidence type and source diversity;
- calibrated confidence and abstention state.

## 6. Retrieval baselines

Implement the following in order:

1. degree and frequency baseline;
2. ontology-aware structured retrieval;
3. BM25 or TF-IDF over evidence text;
4. sentence-transformer semantic retrieval;
5. weighted fusion of structured, semantic, and source-diversity scores.

The first system should be transparent and inspectable. A large multimodal model is not necessary for the application-deadline pilot. The scientific contribution at this stage is the evidence model, provenance, leakage control, and uncertainty behavior.

## 7. Multimodal extension

ZFIN records expose figure and image relationships, but this repository will not redistribute copyrighted images. The initial implementation therefore uses figure identifiers, captions, metadata, and source links. A visual encoder may be added only for images with documented reuse rights, such as suitable open-access figures.

The data model should reserve a visual evidence field for image embeddings and a temporal evidence field for future live-imaging videos from the experimental collaboration. These fields must remain explicitly marked as unavailable until the relevant data are legally and technically accessible.

## 8. Uncertainty and abstention

Calibrate the fused retrieval score on a validation set using temperature scaling or an equivalent calibration method. Add split-conformal or risk-controlling thresholds for selective prediction.

Use three states:

- `supported`: calibrated confidence exceeds the validated threshold and evidence comes from at least two independent evidence types;
- `suggestive`: evidence exists but is incomplete, dependent, or below the supported threshold;
- `abstain`: evidence is too weak, contradictory, or outside the validated distribution.

Confidence is not biological truth. It is a calibrated statement about performance under the declared evaluation distribution.

## 9. Evaluation design

Use at least three leakage-resistant evaluations:

### Temporal split

Train or index on older publications and evaluate on newer publications.

### Gene-disjoint split

Hold out entire genes to test generalization beyond genes already observed.

### Publication-disjoint edge recovery

Hide known gene–phenotype edges and test whether the system recovers them from other evidence without allowing the same publication or figure to appear in both sides.

Report:

- Recall@10 and Recall@50;
- mean reciprocal rank and nDCG;
- evidence citation validity;
- evidence coverage;
- Brier score and expected calibration error;
- risk–coverage curves;
- selective accuracy after abstention;
- bootstrap confidence intervals where sample size permits.

Report positive–unlabeled limitations explicitly. Do not label unannotated genes as confirmed biological negatives.

## 10. Application-deadline deliverables

The practical first milestone is:

1. reproducible ZFIN snapshot manifest;
2. ontology-filtered cardiovascular evidence table;
3. typed evidence graph;
4. transparent retrieval baseline;
5. retrieval ablation across lexical, structured, and hybrid rankers;
6. calibrated abstention output;
7. evaluation notebook or report;
8. one citation-complete candidate-gene table;
9. one example where the system correctly abstains.

Only measured results should be reported in an application. The completed work can be described as a computational feasibility pilot, not as completed multimodal foundation-model training or experimental validation.

## 11. Scientific and engineering standards

- Preserve source URLs, identifiers, timestamps, and checksums.
- Keep raw data separate from derived data.
- Make every transformation deterministic where practical.
- Record software versions and the exact configuration used.
- Avoid data leakage through publication, figure, gene, and ontology duplicates.
- Maintain a data dictionary and validation tests for every report.
- Do not redistribute data or images without checking their terms.
- Treat uncertainty, missingness, and abstention as first-class outputs.
- Prefer interpretable baselines before adding complex models.
- State what has actually been run and distinguish it from planned work.


## 12. Current implementation status

At the current milestone, the repository has measured and reproducible results for
only the following slice:

- the six-report application snapshot is recorded with checksums and UTC retrieval metadata;
- ontology closure from `ZFA:0000010` using `is_a` and `part of` yields 296 anatomy terms;
- the filtered table contains 1,041 records, 273 genes, and 280 publications;
- a transparent BM25 baseline produces source-linked candidate output for a declared query;
- publication-disjoint proxy evaluation and regularized Platt calibration produce an abstention report;
- a row-level typed provenance graph and five citation-complete evidence cards are generated for the declared query `heart abnormal`;
- a publication-disjoint retrieval ablation compares BM25, structured overlap, and a declared hybrid, with the measured hybrid result documented as non-superior on this snapshot;
- a full local cardiovascular audit scans both anatomy slots in the gene-level report and produces a rarity profile, source-record edge table, and gene-to-phenotype benchmark;
- the gene-to-phenotype benchmark uses deterministic gene-stratified splits, train-only popularity support, unseen-label accounting, per-rarity metrics, publication-overlap diagnostics, and a perturbed-label negative control;
- a metadata-only figure manifest records ZFIN figure links and rights status without downloading or redistributing image bytes;
- a modality and validation audit defines the boundary between the ML workflow, biological review, visual-data permissions, and prospective CRISPR/live-imaging validation.

The evidence table, retrieval ablation, popularity benchmark, and baseline are
not a multimodal model, causal inference system, or experimental validation. The
new gene-level split is not publication-disjoint: its measured publication
overlap is reported rather than hidden. The calibration reports estimate
retrieval or label recoverability on declared benchmarks; they do not estimate
probability of biological truth. Any application statement must preserve this
boundary and identify the snapshot manifest, code commit, query, split, and
reported metrics.
