# Modality and validation audit

This audit translates the two connected Uppsala PhD postings into an
implementation boundary for CardioZFIN Evidence. It records what is currently
available in the repository, what ZFIN exposes, and what must be verified before
training a multimodal model or proposing an experiment.

## 1. Project boundary

The project is a two-student collaboration. The machine-learning work develops
multimodal retrieval, evidence-grounded reasoning, and uncertainty estimates.
The biology work assembles and quality-checks gene and phenotype data, judges
predictions biologically, and carries out CRISPR and live-imaging validation.
The repository should therefore produce reviewable prediction packages, not
claim independent laboratory validation.

The current repository is a structured-data feasibility pilot. It does not yet
train a multimodal model, redistribute ZFIN images or videos, or provide
experimental results.

## 2. Modality inventory

| Modality | Current evidence | Current status | Required next action |
| --- | --- | --- | --- |
| Phenotype and anatomy text | `phenoGeneCleanData_fish.txt`, anatomy terms, relationships | Implemented for the six-report application snapshot | Extend coverage and retain ontology and row-level provenance |
| Gene, fish, genotype, and mutation metadata | Fish, CRISPR, disease-model, and figure relations are partly represented; genotype feature reports are not in the application snapshot | Partial | Add a declared genotype and allele snapshot, then validate gene-to-fish-to-genotype joins |
| Gene expression annotations | ZFIN exposes expression phenotype, stage-anatomy, assay, and figure relations | Not yet ingested | Add a small cardiovascular expression slice after schema and provenance review |
| Microscopy images and published figures | The repository stores figure identifiers and URLs only | Metadata-only | Audit permissions and access per figure; do not copy or redistribute restricted assets |
| Video and live-imaging data | The project posting identifies video and live heart imaging as project modalities; no video corpus is present here | Not yet available | Obtain the lab-approved source and annotation protocol before implementation |
| Genomic and sequence data | ZFIN exposes gene models, sequence coordinates, marker associations, and orthology resources | Not yet ingested | Define the biological question for each sequence feature before adding it to the model |
| Publications and citations | Publication IDs, URLs, figures, and source checksums are retained | Implemented | Preserve citation-complete evidence cards for every model claim |

ZFIN's downloads page lists phenotype, expression, genotype, figure, sequence,
ontology, and publication resources. ZFIN also states that expression resources
can contain directly submitted images and published figures, but access to a
particular image depends on permission. The authoritative source and current
terms must be checked at snapshot time:

- https://zfin.org/downloads/
- https://zfin.org/ZFIN/help_files/expression_help.html

The posting's description of microscopy images and videos is a project scope,
not evidence that every asset is available for unrestricted bulk training. A
data-use decision is required for each visual source.

## 3. Data model needed for multimodal work

Every future modality record should be joinable through stable identifiers and
retain these fields:

- `gene_id`, `fish_id`, `genotype_id`, and relevant allele or construct IDs;
- phenotype, anatomy, developmental stage, and assay ontology identifiers;
- publication, figure, image, video, and experiment identifiers;
- source URL, source report, source row or object identifier, retrieval time,
  checksum, and access or licence status;
- modality availability, missingness reason, and preprocessing version.

Missing visual or genomic data must remain missing. It must not be converted
into a negative phenotype or a low-confidence label without a declared model.

## 4. Model and evidence handoff

The ML pipeline should pass a structured candidate package to biological review:

1. candidate gene and phenotype hypothesis;
2. ranked evidence records with stable citations;
3. image or video identifiers when access is permitted;
4. uncertainty estimate, calibration set, and abstention reason;
5. conflicting evidence and missing modalities;
6. proposed control and the exact prediction to be tested.

The biology workflow should return an outcome with at least four states:
confirmed, not confirmed, inconclusive, or not tested. The model must not treat
the latter three states as interchangeable negatives.

## 5. Validation design

Before prospective testing, define a locked candidate-selection rule, a held-out
evaluation split, and a laboratory review form. Candidate selection should be
based on evidence and uncertainty thresholds fixed before the experiment. The
validation record should link the tested gene, genotype or CRISPR reagent,
developmental stage, imaging protocol, phenotype assessment, and outcome back
to the model version and input snapshot.

The first defensible experimental milestone is not a claim of discovery. It is
an end-to-end demonstration that one prediction can be traced from source data
through retrieval and uncertainty estimation to a pre-specified biological test.

## 6. Integrated implementation status

The repository now includes a deterministic cardiovascular rarity audit, a
gene-to-phenotype popularity baseline with train-only label support, explicit
publication-overlap diagnostics, a perturbed-label negative control, and a
metadata-only fish-figure manifest. These additions are documented in
`docs/integration_audit.md`. They strengthen the structured-data foundation but
do not constitute multimodal training or experimental validation.

## 7. Immediate implementation priorities

1. Snapshot genotype and expression metadata without copying restricted visual
   assets.
2. Build join and missingness audits for gene, fish, genotype, phenotype, stage,
   publication, and figure identifiers.
3. Define the candidate package and laboratory review schema.
4. Add an approved visual-data ingestion path only after permissions and storage
   constraints are documented.
5. Evaluate multimodal models only after the text and metadata baselines have
   passed the same leakage, citation, and uncertainty checks.

This audit is a planning and provenance document. It does not establish that
ZFIN assets are licensed for redistribution or that any candidate gene is
biologically causal.
