# CardioZFIN Evidence

CardioZFIN Evidence is a reproducible pilot for evidence-grounded retrieval of zebrafish genes associated with cardiovascular phenotypes.

The first milestone creates a provenance-preserving local snapshot of the official ZFIN reports needed for gene, phenotype, anatomy, figure, publication, human-disease, and CRISPR evidence integration. The research plan defines the next retrieval, calibration, and abstention milestones.

## Status

- Step 1: ZFIN report configuration and sequential snapshot downloader.
- Step 2: ontology-filtered cardiovascular evidence table, transparent BM25 baseline, and publication-disjoint abstention evaluation.
- Step 3: typed provenance graph and citation-complete evidence cards.
- Step 4: publication-disjoint ablation of BM25, structured, and hybrid retrieval.
- Step 5: modality and experimental-validation audit for the ML and biology workflows.
- Step 6: full local cardiovascular rarity audit, gene-to-phenotype benchmark, leakage diagnostics, and metadata-only figure manifest.
- Research plan: available in `RESEARCH_PLAN.md`.
- Raw ZFIN reports: intentionally not committed because they are large and ZFIN controls their distribution and update schedule.

## Reproduce the snapshot

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
.venv/bin/cardiozfin-snapshot --config config/zfin_reports.json --output data/raw --manifest data/raw/manifest.json
```

The downloader processes one report at a time, writes through a temporary file, computes SHA-256 checksums, and records the UTC retrieval time and source URL in the manifest. Re-running the command preserves existing files unless `--force` is supplied.

## Data and provenance

ZFIN reports are tab-delimited and are updated daily. The exact source endpoints and the provenance policy are documented in `config/zfin_reports.json` and `docs/data-provenance.md`. The manifest produced by the snapshot command is the authoritative record of the local input state.

ZFIN image files are not mirrored by this project. The initial pipeline stores figure and image identifiers and source links only; any later visual processing must use material whose reuse rights are documented.

## Implemented research slice

The current pilot produces an ontology-filtered evidence table, typed provenance graph, citation-complete evidence cards, ranked candidate genes, a publication-disjoint calibration report, a reproducible retrieval ablation, and a separate gene-to-phenotype rarity benchmark. Reproduce it with the commands in `docs/methodology.md`. Its scores are retrieval and evidence-support measurements, not claims of causal biological truth.

## Planned research slice

The next research target is multimodal evidence integration with experimentally defined validation. The modality and validation boundary is documented in `docs/modality_and_validation_audit.md`; the integrated rarity and leakage audit is documented in `docs/integration_audit.md`. The retrieval ablation and popularity benchmark are measurements, not evidence that a model is biologically correct or that the hybrid ranker is superior. See `RESEARCH_PLAN.md` for the full methodology and evaluation design.

## License

The code and documentation in this repository are released under the MIT License. ZFIN data remain subject to ZFIN's own terms and provenance requirements.
