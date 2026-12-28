# Trustworthy Multimodal Reasoning for Rare Cardiovascular Phenotype Discovery in Zebrafish

## A four-year doctoral research proposal in Machine Learning

**Proposed doctoral subject:** Machine Learning  
**Department:** Department of Information Technology, Uppsala University  
**Research environment:** Uppsala Vision, Language and Learning, Division of Systems and Control, with collaboration from the Department of Immunology, Genetics and Pathology  
**Funding context:** WASP and DDLS project on trustworthy multimodal AI for rare cardiovascular phenotype discovery in zebrafish  
**Proposed study period:** April 2027 to March 2031, subject to appointment and the approved individual study plan  
**Status:** Candidate-prepared working proposal for discussion and subsequent supervisor revision

## Format and institutional alignment

The public vacancy announcement does not list a research proposal among the required application documents. It requests a two-page motivation statement, CV, degree and transcript documents, prior technical or scientific work, and references. The Department of Information Technology states that, after an offer, the doctoral student and supervisors complete the formal admission basis. Uppsala University’s Machine Learning syllabus and doctoral-study guidelines require the research project to be well defined, appropriate for 48 months of net doctoral study, and represented in a timetable with monitorable interim goals. The individual study plan also records courses, supervision, departmental duties, and undertakings by the doctoral student and department.

This document is therefore not presented as an official Uppsala admission form. It is a thesis-oriented research proposal structured to support supervisor discussion and later conversion into an individual study plan. It follows the requested chapter structure while incorporating the official requirements most relevant to this position: scientific problem formulation, independent method development, a four-year timetable, course planning, research ethics, reproducibility, supervision, open-source outputs, and experimentally testable milestones (Uppsala University, 2026a, 2026b, 2026c).

## Executive summary

Scientific archives increasingly combine images, video, genomic annotations, structured phenotypes, and text. This heterogeneity creates an opportunity for discovery, but it also exposes a weakness of current multimodal foundation models: rare cases are often precisely where data are sparse, evidence is distributed, and model confidence is least trustworthy. The proposed PhD will develop methods for evidence-grounded multimodal reasoning over zebrafish archives, with cardiovascular phenotype discovery as a scientifically consequential test case.

The central hypothesis is that multimodal models can be made more useful for rare scientific discovery when their predictions are generated through a provenance-preserving retrieval layer, accompanied by source-linked evidence, and governed by calibrated uncertainty and abstention. The project will develop a sequence of increasingly capable systems rather than treating a large foundation model as the starting point. First, ZFIN records will be normalized into a typed evidence graph and evaluated under strict leakage controls. Second, text, ontology, metadata, image, and eventually video representations will be aligned for rare-case retrieval under missing modalities and distribution shift. Third, a retrieval-augmented vision-language system will generate candidate hypotheses with claim-level citations. Fourth, uncertainty estimates will determine whether the system supports, suggests, or abstains from a claim. Finally, selected predictions will be tested prospectively in collaboration with the experimental laboratory.

The project already has a reproducible structured-data feasibility foundation. A local ZFIN snapshot contains 172,912 source rows. The initial ontology-filtered cardiovascular table contains 1,041 records, 273 genes, 280 publications, and 296 anatomy terms. An integrated two-slot audit contains 1,067 source records, 567 unique gene-phenotype edges, 276 genes, 290 anatomy-quality labels, 511 fish, and 284 publications. Transparent BM25, structured-overlap, and hybrid baselines have been evaluated under publication-bucket splitting, and a separate gene-disjoint rarity benchmark has been constructed with publication-overlap diagnostics. These results demonstrate feasibility and expose the principal risks, but they are not a completed multimodal model, a probability of biological truth, or experimental validation.

The expected thesis will be a compilation thesis with a summary chapter and four connected research papers: an evidence and benchmark paper, a multimodal representation paper, a citation-faithful retrieval-augmented reasoning paper, and an uncertainty and experimental-validation paper. The project will produce open-source software, reproducible benchmark artifacts, evidence packages for biological review, and experimentally testable hypotheses.

# Chapter 1. Background, objectives, and research design

## 1.1 Background and problem statement

Modern biology produces large archives whose information is fragmented across modalities. A developmental phenotype may be represented by a structured anatomy term, a genotype, a fish or line identifier, a figure, a video, a publication, and a textual interpretation. These modalities are complementary. Images and videos capture morphology and dynamics that are difficult to encode in text. Structured annotations provide standardized vocabulary and machine-readable relationships. Genomic and genotype metadata connect observed outcomes to perturbations. Publications provide context, controls, and experimental interpretation.

The same heterogeneity that creates scientific value creates methodological risk. An archive can contain missing modalities, duplicated records, inconsistent terminology, publication bias, and unequal coverage of common and rare phenotypes. A multimodal model can exploit superficial correlations, reproduce annotation frequency rather than biology, or generate a plausible but unsupported explanation. The problem is especially acute for rare cases. Rare cases have fewer training examples, higher uncertainty, more opportunities for distribution shift, and greater potential scientific value because they may represent previously uncharacterized gene functions.

The Uppsala project addresses this problem through trustworthy multimodal AI for rare cardiovascular phenotype discovery in zebrafish. The project description calls for multimodal representation learning, retrieval-augmented reasoning with vision-language models, uncertainty quantification, source citation, and experimental testing. The research challenge is not simply to rank genes. It is to build a decision-support system whose outputs can be inspected, challenged, and converted into a prospective experiment.

ZFIN is an appropriate testbed because it is a curated public zebrafish resource containing genes, mutants, transgenics, phenotypes, genotypes, expression, anatomy, figures, and publications (Howe et al., 2013). The archive is sufficiently structured to support reproducible baselines and sufficiently heterogeneous to expose the problems that motivate the project. The zebrafish cardiovascular domain is also experimentally tractable. Musso et al. (2014) demonstrated that computationally prioritized zebrafish genes can be tested experimentally and that such prioritization can reveal novel cardiac defects. This project extends that principle by adding multimodal evidence, explicit provenance, calibrated uncertainty, and a prospective decision framework.

## 1.2 Overall aim

The overall aim is to develop and experimentally evaluate trustworthy multimodal machine-learning methods that retrieve, explain, and prioritize rare zebrafish cardiovascular gene-phenotype hypotheses while preserving evidence provenance and calibrated uncertainty.

## 1.3 Specific objectives

**Objective 1: Build an auditable scientific evidence substrate.** Integrate approved ZFIN reports into a versioned, ontology-aware evidence graph that preserves source identifiers, publication and figure links, snapshot checksums, modality availability, and missingness reasons.

**Objective 2: Establish leakage-resistant rare-case benchmarks.** Construct evaluation splits that separately measure interpolation, gene-disjoint generalization, publication-disjoint edge recovery, temporal generalization, citation validity, uncertainty calibration, and rare-label performance.

**Objective 3: Develop multimodal representations for scientific evidence.** Learn and compare representations that align structured phenotypes, anatomy ontologies, text, genotype and metadata, images, and approved video or live-imaging data, with explicit handling of missing modalities and distribution shift.

**Objective 4: Develop citation-faithful retrieval-augmented reasoning.** Build a vision-language reasoning system that retrieves evidence records before generating a candidate explanation, links claims to stable source identifiers, reports conflicting or missing evidence, and abstains when support is insufficient.

**Objective 5: Quantify uncertainty for experimental decision support.** Compare ensemble, post-hoc calibration, conformal, and risk-controlling approaches for uncertainty estimation and selective prediction. Optimize the decision rule for the practical objective of identifying useful experimental candidates at a controlled false-support risk.

**Objective 6: Validate predictions prospectively.** In collaboration with the experimental laboratory, test a pre-specified set of high-priority and uncertainty-aware predictions using appropriate zebrafish perturbation and imaging assays, and return the outcomes to a versioned evaluation set.

## 1.4 Research questions

**RQ1. Evidence representation:** How should heterogeneous ZFIN records be represented so that multimodal models can use them while preserving record-level provenance, ontology semantics, source diversity, and modality missingness?

**RQ2. Rare-case representation learning:** Which combinations of structured, textual, genomic, image, and video representations improve retrieval of rare cardiovascular gene-phenotype associations under gene, publication, temporal, and modality-disjoint evaluation?

**RQ3. Retrieval-augmented reasoning:** How can retrieval-augmented vision-language models generate scientifically useful candidate explanations whose claims are supported by identifiable source records and whose unsupported claims are detectable?

**RQ4. Uncertainty and abstention:** Which uncertainty methods best identify out-of-distribution cases, source conflict, weak evidence, and unreliable multimodal predictions, and how should they govern selective prediction or abstention?

**RQ5. Experimental utility:** Does an evidence-grounded, uncertainty-aware ranking yield more experimentally confirmed rare cardiovascular phenotypes per experimental candidate than frequency-based, single-modality, or non-abstaining baselines?

## 1.5 Working hypotheses

**H1:** Ontology-normalized evidence graphs with stable source identifiers will improve reproducibility and evidence retrieval compared with unstructured text-only indexing.

**H2:** Multimodal representations that explicitly model complementary evidence and missing modalities will improve rare-case retrieval and transfer under distribution shift compared with single-modality representations.

**H3:** Retrieval-augmented reasoning with claim-level source links will reduce unsupported statements and improve evidence verification compared with a generative model without retrieval.

**H4:** Uncertainty estimates that combine predictive disagreement, calibration, evidence completeness, and distribution-shift signals will improve risk-coverage performance compared with raw model scores.

**H5:** A locked candidate-selection policy based on evidence and uncertainty will produce a higher yield of experimentally confirmed hypotheses per tested candidate than a popularity prior or uncalibrated top-k ranking.

## 1.6 Scope and boundaries

The primary scientific scope is rare cardiovascular phenotype discovery in zebrafish. The methodological scope includes multimodal representation learning, retrieval-augmented reasoning, uncertainty quantification, provenance, and experimental decision support. The project will use ZFIN as the primary archive and will incorporate additional data only when identifiers, access rights, and scientific relevance are documented.

The project does not claim that every ZFIN image or video is legally available for bulk training. Visual data will be used only after rights and access conditions are checked. The project does not treat absence of an annotation as a biological negative. It does not attempt to establish causal gene function from observational archive associations alone. It does not treat model confidence as the probability that a biological claim is true. It does not replace experimental testing with benchmark performance.

The first implementation milestone is intentionally structured-data focused. This is methodologically necessary because multimodal results are not interpretable if the underlying record joins, ontology filters, leakage controls, and source links are unreliable.

## 1.7 Conceptual framework

The project is organized around a provenance-preserving, uncertainty-aware evidence cycle:

1. **Archive and provenance:** collect versioned records from approved sources and preserve identifiers, URLs, checksums, access status, and timestamps.
2. **Evidence normalization:** map terms to ontology identifiers, construct typed records and graph edges, and retain modality availability and missingness.
3. **Multimodal representation:** encode structured, textual, genomic, image, and video evidence while preserving the distinction between observed data and derived features.
4. **Evidence retrieval:** retrieve source records relevant to a query or candidate gene using transparent and learned rankers.
5. **Grounded reasoning:** use retrieved evidence to generate a candidate hypothesis, with claim-level citations and explicit contradictions.
6. **Uncertainty and decision:** estimate confidence, detect out-of-distribution cases, and choose among supported, suggestive, or abstain states.
7. **Experimental feedback:** test locked predictions, record outcomes, and update the benchmark without changing the original held-out labels.

Three principles govern the framework:

**Provenance over fluency.** A fluent explanation is not evidence. Every scientific claim should be traceable to a source record, and the system should expose when it cannot provide such support.

**Uncertainty over forced completion.** A model should be allowed to abstain when evidence is sparse, contradictory, missing, or outside the evaluation distribution.

**Evaluation over intuition.** Complex models should be introduced only after transparent baselines, leakage audits, and independent evaluation sets are in place.

## 1.8 Study area and scientific setting

The computational study area is the publicly accessible ZFIN zebrafish information ecosystem, with a cardiovascular subset defined by ontology closure from the cardiovascular system root `ZFA:0000010` using `is_a` and `part of` relations. The experimental study area is the collaborating zebrafish laboratory in the Department of Immunology, Genetics and Pathology. The computational work will be conducted in the Uppsala Vision, Language and Learning environment at the Department of Information Technology, with biological interpretation and testing coordinated through the supervisory collaboration.

The project is interdisciplinary by design. Machine learning provides representations, retrieval, reasoning, and uncertainty methods. Biology provides phenotype interpretation, experimental design, assay choice, controls, and validation. Neither component is treated as a substitute for the other.

## 1.9 Study population and units of analysis

The primary study population is not a human cohort. It is a versioned set of ZFIN scientific records and their linked biological entities. The units of analysis are:

- gene identifiers and zebrafish gene records;
- fish, line, genotype, allele, and perturbation identifiers;
- anatomy and phenotype ontology terms;
- composite anatomy-quality labels;
- source records and gene-phenotype edges;
- publications, figures, image objects, and approved video or live-imaging records;
- retrieval queries, candidate evidence packages, and model claims;
- prospective experimental predictions and their outcomes.

The current local snapshot scanned 172,912 rows in the main source report. The initial application evidence table contains 1,041 records, 273 genes, 280 publications, and 296 anatomy terms. The integrated audit contains 1,067 source records, 567 unique gene-phenotype edges, 276 genes, 290 anatomy-quality labels, 511 fish, and 284 publications. These counts describe the current snapshot, not the complete ZFIN archive.

Prospective laboratory validation will define its experimental population, perturbation set, developmental stages, imaging protocol, controls, and phenotyping endpoints with the collaborating laboratory and all required approvals. The model will not independently determine biological ground truth.

## 1.10 Expected scientific contributions

The project is expected to contribute:

1. A principled data and provenance model for multimodal scientific archives.
2. Leakage-resistant benchmarks for rare gene-phenotype retrieval and evidence-grounded reasoning.
3. Multimodal representation-learning methods that account for missing modalities and distribution shift.
4. Retrieval-augmented vision-language methods that cite evidence at the claim level.
5. Uncertainty and abstention methods evaluated by calibration, selective risk, and experimental utility.
6. Open-source software and reproducible artifacts that other scientific archive projects can adapt.
7. Experimentally tested zebrafish hypotheses and a documented computational-to-laboratory handoff.

# Chapter 2. Literature review

## 2.1 Scientific databases and evidence curation

Scientific databases differ from ordinary web corpora because their records have domain-specific semantics, controlled vocabularies, versioned identifiers, and varying levels of curator interpretation. ZFIN supports zebrafish research by curating genes, mutants, transgenics, phenotypes, genotypes, expression, anatomy, and publications, and by providing downloadable reports for computational reuse (Howe et al., 2013). This makes ZFIN a valuable foundation for machine learning, but it also means that a trustworthy model must preserve the structure that makes the archive scientifically meaningful.

The proposed evidence graph follows this principle. A phenotype label is not treated as an isolated sentence. It is connected to anatomy, quality, fish or genotype, gene, publication, figure, and experimental context. The graph will preserve source rows and identifiers so that a researcher can inspect the record behind a model output. This is a prerequisite for reliable retrieval and for distinguishing direct annotation from a model-derived association.

## 2.2 Zebrafish phenotype prediction and experimental validation

The most relevant biological precedent is systematic phenotype prediction followed by experimental testing. Musso et al. (2014) prioritized zebrafish genes for phenotypic assays, focusing on cardiovascular phenotypes. They validated 16 high-confidence cardiac predictions and identified novel physiological defects for 11 tested genes. The study demonstrates that computational prioritization can increase the efficiency of experimental discovery, while also showing that the scientific claim is completed by the assay rather than by the ranking model alone.

The proposed project extends this paradigm in three ways. First, it uses heterogeneous evidence rather than only a single structured association space. Second, it requires predictions to cite their supporting records. Third, it introduces calibrated uncertainty and abstention so that the system can distinguish a well-supported candidate from a rare, unsupported, or out-of-distribution case.

## 2.3 Retrieval-augmented generation and scientific grounding

Retrieval-augmented generation combines a parametric model with an external non-parametric index. Lewis et al. (2020) showed that retrieval can improve knowledge-intensive generation and help address the limitations of information stored only in model parameters. In scientific settings, retrieval is also an accountability mechanism. It provides a path from a generated statement to the record that was supplied to the model.

Scientific grounding requires more than attaching a bibliography to an answer. The system should retrieve evidence before generation, preserve stable identifiers, distinguish supporting from conflicting records, and evaluate whether claims are entailed by the retrieved source. The proposal therefore treats citation faithfulness, evidence coverage, unsupported-claim rate, and contradiction detection as evaluation targets alongside retrieval and language quality.

## 2.4 Multimodal representation learning and missing modalities

Multimodal learning can exploit complementary information, but it can also introduce spurious correlations and modality-specific leakage. A model may learn that a particular publication, laboratory, or image style predicts a label without learning the biological phenomenon. The project will therefore compare modality-specific encoders, late and intermediate fusion, graph-text alignment, and missing-modality strategies under splits that separate genes, publications, figures, and time.

Images and videos require additional governance. ZFIN exposes figure relationships and image links, but the availability of a link does not establish permission to download or redistribute the image. The current repository consequently contains a metadata-only figure manifest, with rights status and retrieval status recorded explicitly. Visual training will begin only after permissions, storage constraints, content hashes, and preprocessing versions are documented.

## 2.5 Uncertainty, calibration, and selective prediction

Predictive uncertainty has at least two relevant components in this project. Aleatoric uncertainty arises from ambiguous phenotypes, noisy measurements, and biological variability. Epistemic uncertainty arises from limited coverage, unfamiliar genes, unseen labels, missing modalities, and distribution shift. Deep ensembles provide a practical approach to predictive uncertainty and can identify out-of-distribution examples with higher uncertainty (Lakshminarayanan et al., 2017). Calibration methods address whether numerical confidence reflects empirical correctness, and temperature scaling or related post-hoc methods can be effective in practical settings (Guo et al., 2017).

The project will also evaluate conformal and risk-controlling methods. Conformal prediction can produce prediction sets with distribution-free coverage guarantees under stated assumptions, and it has extensions for structured outputs, distribution shift, and abstention (Angelopoulos & Bates, 2023). In this setting, the output may be a set of candidate genes or evidence labels rather than a single forced prediction. The assumptions and failure modes will be reported explicitly.

## 2.6 Positive-unlabeled learning and rare scientific labels

Scientific archives are rarely complete enough for ordinary binary classification assumptions. An unannotated gene may be unstudied, uncurated, observed in a different assay, or linked through a term not included in the current ontology closure. Treating unannotated cases as confirmed negatives can reward models for reproducing annotation density and can penalize discovery of rare phenomena. The proposal therefore uses positive-unlabeled reasoning, separate accounting for unseen labels, and out-of-distribution reporting.

The current rarity benchmark illustrates the problem. It contains 47 test genes with at least one label observed in the training index and 17 test genes whose labels are entirely unseen in training. The latter group is reported as unseen rather than converted into a negative class. Future evaluation will add independent experimental labels and carefully defined negative controls where biological non-association has actually been established.

## 2.7 Reproducibility, provenance, and responsible scientific AI

Reproducible scientific machine learning requires more than publishing model code. The data snapshot, transformation steps, identifiers, software environment, random seeds, evaluation splits, and generated evidence must be recoverable. The current repository applies this principle by recording ZFIN endpoints, retrieval timestamps, checksums, source links, code commits, derived reports, and tests, while excluding raw ZFIN files and unapproved image bytes.

Trustworthiness also includes communicating limitations. The final system should state when it lacks evidence, when a claim is based on a proxy benchmark, when a modality is missing, and when a prediction has not been experimentally tested. This proposal treats such statements as part of the scientific output rather than as optional documentation.

## 2.8 Research gap

Existing work establishes important components, including curated zebrafish databases, computational phenotype prioritization, retrieval augmentation, and uncertainty methods. The gap addressed here is their integration under the conditions that matter for scientific discovery: rare cases, heterogeneous modalities, source-level provenance, incomplete labels, distribution shift, and experimental decision-making. The proposed thesis will evaluate the full chain from archive records to experimental hypothesis rather than optimizing an isolated benchmark.

# Chapter 3. Materials and methods

## 3.1 Overall study design

The project uses a staged, mixed computational and experimental design. Each stage has an independent evaluation target and a reproducibility artifact. Later stages will not be used to conceal weaknesses in earlier stages.

**Stage 1: Evidence foundation.** Create a versioned ZFIN snapshot, ontology closure, data dictionary, typed evidence graph, and citation-complete evidence cards.

**Stage 2: Benchmark and baseline evaluation.** Compare popularity, structured, lexical, semantic, graph, and hybrid rankers under gene, publication, figure, and temporal leakage controls.

**Stage 3: Multimodal representation learning.** Add approved images, videos, genomic metadata, and text in a controlled sequence, comparing representations and fusion strategies under missing-modality evaluation.

**Stage 4: Grounded reasoning.** Build retrieval-augmented language and vision-language systems with source identifiers, claim-level citation, contradiction handling, and explicit abstention.

**Stage 5: Uncertainty and decision support.** Calibrate scores, estimate epistemic and aleatoric uncertainty, and optimize risk-coverage behavior for a defined experimental budget.

**Stage 6: Prospective validation.** Lock the candidate-selection rule, test hypotheses with the collaborating laboratory, and analyze outcomes without changing the original evaluation protocol.

## 3.2 Data collection and provenance

Data will be collected only from approved official sources and project-approved laboratory sources. For ZFIN, each report snapshot will record the URL, retrieval time in UTC, byte count, SHA-256 checksum, source report name, and code version. Downloads will be sequential and atomic. Raw report files will remain outside the public repository when redistribution terms, size, or copyright require that boundary. Derived tables will record the input manifest, report checksums, transformation name, software environment, generation timestamp, and validation summary.

The current application snapshot contains six reports: `phenoGeneCleanData_fish`, `genofig_fish`, `fish_model_disease`, `CRISPR`, `anatomy_item`, and `anatomy_relationship`. The broader project configuration declares additional reports for gene expression, bibliography, orthology, and related resources. These will be added only after schema validation and provenance review. Configured reports will not be described as ingested until they are actually downloaded and validated.

Future image and video collection will use a rights-aware manifest. Each object will include source URL, stable identifier, publication or experiment identifier, rights status, retrieval status, content hash, preprocessing version, and missingness reason. Restricted assets will not be copied or redistributed. An approved live-imaging corpus will require a laboratory data-management protocol before model training.

## 3.3 Ontology and evidence normalization

The cardiovascular subset will be defined through ontology closure rather than a fixed keyword list. The current implementation starts from `ZFA:0000010` and follows `is_a` and `part of` relationships, yielding 296 included anatomy terms. Every retained term will preserve its ontology identifier and relationship path.

Phenotype statements will be represented with anatomy and quality components. The initial evidence table retains the first affected anatomy term to provide stable row-level evidence. The integrated audit considers both anatomy slots and creates composite anatomy-quality labels. This distinction is preserved because it affects record counts and prevents accidental comparison of differently defined datasets.

The evidence graph will contain typed nodes for genes, fish, genotypes, alleles, perturbations, phenotypes, anatomy terms, qualities, developmental stages, publications, figures, image objects, video objects, disease terms, orthologues, reagents, source records, and experiments. Edges will retain source report, row or object identifier, publication, retrieval snapshot, and transformation metadata.

## 3.4 Current preliminary implementation

The existing repository provides the first implementation slice:

- a reproducible ZFIN snapshot manifest and provenance policy;
- an ontology-filtered cardiovascular evidence table;
- a typed evidence graph;
- five citation-complete evidence cards for `heart abnormal`;
- transparent BM25, structured-overlap, and hybrid retrieval;
- publication-disjoint retrieval ablation;
- Platt-calibrated retrieval diagnostics and abstention examples;
- a gene-phenotype edge table and rarity profile;
- a gene-disjoint benchmark with train-only label support;
- publication-overlap diagnostics and a perturbed-label negative control;
- a metadata-only figure manifest with no redistributed image bytes;
- tests and documentation for the implemented transformations.

These artifacts establish feasibility and provide baselines for the thesis. They do not constitute a multimodal model, causal inference system, calibrated probability of biological truth, or experimental validation.

## 3.5 Retrieval and representation baselines

The baseline sequence will begin with a degree or frequency prior, then structured ontology retrieval, BM25 or TF-IDF text retrieval, sentence-level semantic retrieval, graph-based ranking, and weighted multimodal fusion. Every method will be evaluated against the same declared splits and evidence units.

The current BM25 implementation uses `k1 = 1.2` and `b = 0.75`. Structured retrieval uses exact token overlap in anatomy and phenotype fields. The current hybrid score is:

\[
S_{hybrid} = 0.60S_{BM25} + 0.25S_{structured} + 0.15S_{diversity}.
\]

Source diversity uses publication presence, figure presence, and a capped source-context count. Gene scores sum the three highest-scoring evidence rows. Future learned rankers will be trained only after the baseline and leakage audits are locked.

## 3.6 Multimodal representation learning

The project will compare modality-specific and fused representations. Candidate components include:

- ontology-aware encoders for anatomy, quality, phenotype, and developmental-stage terms;
- text encoders for annotations, captions, publication metadata, and approved text;
- graph encoders for gene, fish, genotype, phenotype, publication, and experimental relationships;
- genomic or genotype encoders for alleles, perturbations, orthology, and relevant sequence features;
- image encoders for rights-cleared figures or laboratory images;
- temporal encoders for approved video or live-imaging sequences.

Fusion strategies will include late score fusion, shared embedding alignment, cross-attention, and graph-conditioned multimodal fusion. Missing modalities will be represented explicitly with availability masks and missingness reasons. Models will be evaluated with modality ablations and missing-modality stress tests so that performance cannot be attributed to a modality that would not be available at deployment.

## 3.7 Retrieval-augmented reasoning and citation evaluation

The reasoning system will receive a structured query and a retrieved evidence bundle. Each evidence item will include a stable record identifier, source URL, gene and phenotype identifiers, publication and figure identifiers, evidence type, and uncertainty metadata. The model will be instructed to separate direct observations, retrieved evidence, interpretation, and proposed hypothesis.

Evaluation will include:

- retrieval Recall@k, MRR, nDCG, and evidence coverage;
- citation completeness and identifier validity;
- claim-level entailment by expert or rubric-based review;
- unsupported-claim and contradiction rates;
- sensitivity to removal or perturbation of supporting evidence;
- calibration of citation confidence;
- abstention quality for unsupported and out-of-distribution queries.

The primary comparison will be between a model without retrieval, a retrieval-augmented model with source identifiers, and a retrieval-augmented model with structured evidence cards. The goal is not simply to maximize generated-text similarity. It is to improve scientific usefulness while reducing unsupported claims.

## 3.8 Uncertainty quantification and abstention

The project will evaluate uncertainty at several levels:

1. **Model uncertainty:** deep ensembles, stochastic inference, or Bayesian approximations.
2. **Data and evidence uncertainty:** source disagreement, annotation sparsity, label rarity, and modality missingness.
3. **Distribution uncertainty:** gene, publication, temporal, laboratory, and modality shift.
4. **Decision uncertainty:** whether the candidate is safe to present as supported, should be presented as suggestive, or should trigger abstention.

Calibration methods will include Platt or temperature scaling, isotonic alternatives where appropriate, ensemble calibration, and conformal or risk-controlling prediction sets. Calibration data will remain separate from final test data. The project will report reliability diagrams, Brier score, expected calibration error, risk-coverage curves, selective risk, selective accuracy, out-of-distribution detection, and bootstrap intervals where sample sizes permit.

The operational states will be:

- **Supported:** the evidence and calibrated decision rule meet a pre-specified threshold, with citation-complete support.
- **Suggestive:** evidence exists but is incomplete, dependent, rare, or below the supported threshold.
- **Abstain:** the system detects insufficient evidence, contradiction, or out-of-distribution behavior.

These states describe model support under a declared evaluation distribution. They do not state whether a biological mechanism is true.

## 3.9 Evaluation design

At least four complementary splits will be maintained:

**Random or record-level split:** used only for debugging and comparison with prior work, never as the sole evidence of generalization.

**Gene-disjoint split:** holds out entire genes to test transfer to genes not observed during training.

**Publication and figure-disjoint split:** prevents the same experimental source from appearing on both sides of evaluation.

**Temporal split:** trains on older records and evaluates on later records to approximate forward discovery.

The current publication-bucket benchmark uses SHA-256 publication buckets with 611 training rows, 220 calibration rows, and 210 test rows. BM25 achieved Recall@10 of 0.500, Recall@50 of 1.000, and MRR of 0.179 on 20 evaluable queries. Structured overlap achieved Recall@10 of 0.409 and MRR of 0.201 on 22 evaluable queries. The hybrid achieved Recall@10 of 0.381 and MRR of 0.131 on 21 evaluable queries. The hybrid did not improve the BM25 baseline.

The current gene-disjoint rarity benchmark contains 189 training genes, 23 development genes, and 64 test genes. Among the test genes, 47 have at least one known label and 17 have only unseen labels. The train-only popularity baseline achieved Recall@10 of 0.290, Recall@25 of 0.451, Recall@50 of 0.586, and MRR of 0.231 on the evaluable known-label cases. Publication overlap was observed for 24 of 64 test genes, a rate of 0.375, and is reported rather than hidden. The perturbed negative control compared 90 true cases with 90 randomly perturbed cases; mean true rank percentile was 0.710 versus 0.474 for the random control.

The project will not convert unrecoverable or unseen targets into confirmed negatives. Where experimentally confirmed negatives become available, they will be versioned separately from unannotated cases.

## 3.10 Experimental validation design

Experimental validation will be planned with the collaborating laboratory after the computational selection rule and candidate package are approved. The initial design will include:

1. a locked model version and input snapshot;
2. a pre-specified candidate ranking and uncertainty threshold;
3. a limited number of high-priority and uncertainty-calibration candidates;
4. appropriate perturbation and control conditions;
5. predefined developmental stages, imaging protocols, and phenotype endpoints;
6. blinded or independently reviewed phenotype assessment where feasible;
7. outcome states of confirmed, not confirmed, inconclusive, or not tested;
8. a versioned link from each experimental outcome to the model prediction and evidence package.

The first experimental milestone is an end-to-end traceability demonstration from source record to candidate package to pre-specified biological test. A positive result will not be generalized beyond the tested assay and conditions without additional evidence.

## 3.11 Data analysis and statistics

Primary ranking outcomes will be Recall@10, Recall@25, Recall@50, MRR, nDCG, and rare-stratum performance. Primary grounding outcomes will be citation completeness, evidence coverage, claim-level support, unsupported-claim rate, and contradiction rate. Primary uncertainty outcomes will be Brier score, ECE, calibration curves, risk-coverage, selective risk, and out-of-distribution detection. Primary experimental outcomes will be confirmation yield per tested candidate, with uncertainty and evidence strata pre-specified.

Comparisons will use paired bootstrap confidence intervals or other suitable resampling methods when sample size permits. Multiple random seeds will be used for learned models. Results will be stratified by rarity, gene novelty, publication novelty, modality availability, and evidence type. The project will avoid p-values as a substitute for effect sizes and will report the practical magnitude and uncertainty of improvements.

## 3.12 Reproducibility and software engineering

All transformations will be deterministic where practical. The repository will store configuration, schemas, tests, derived reports, model cards, evaluation protocols, and exact code commits. Large raw files and restricted visual assets will remain outside Git with checksums and retrieval manifests. Every candidate result will be accompanied by its source identifiers, query, snapshot, split, model version, and uncertainty state.

The public repository currently contains the evidence table, graph, candidate cards, retrieval ablation, baseline evaluation, rarity benchmark, figure manifest, research plan, methodology, provenance policy, and modality audit. The thesis software will extend this structure without silently changing existing benchmark definitions.

## 3.13 Ethics, governance, and responsible use

The current computational work uses public or project-approved archive records and does not involve human participants. Experimental zebrafish work will require compliance with applicable Swedish regulations, institutional approvals, animal welfare requirements, and the principles of replacement, reduction, and refinement. The model will prioritize hypotheses; it will not autonomously authorize an experiment.

Data governance will cover image and video rights, access control, model training permissions, sharing of derived embeddings, and secure handling of laboratory data. Source URLs and citations will be retained even when an asset cannot be redistributed. The project will document failures, abstentions, and negative or inconclusive experimental outcomes.

Uppsala’s Machine Learning syllabus states that material used for examination must be produced independently by the doctoral student and that any generative AI use must be reported with the tool, version, purpose, and extent. The final thesis text and examined submissions will therefore be independently authored and reviewed in accordance with university rules. This working proposal is a planning artifact and must be revised with supervisors before being used as an official study document.

# Chapter 4. Work packages, thesis architecture, and timeframe

## 4.1 Work packages

### WP1. Evidence infrastructure and governance

**Purpose:** Build the versioned archive interface, data dictionary, ontology closure, evidence graph, provenance manifest, modality inventory, and rights-aware data policy.

**Deliverables:** ZFIN snapshot protocol, validated schemas, cardiovascular evidence table, graph, evidence cards, modality audit, and open-source package.

**Success criteria:** Every retained evidence row has a traceable source; raw and derived data are separated; joins and ontology decisions have tests; missing and restricted modalities are explicit.

### WP2. Leakage-resistant benchmarks and transparent baselines

**Purpose:** Establish reproducible rankers and benchmarks for rare phenotype retrieval, evidence recovery, citation validity, and uncertainty.

**Deliverables:** gene, publication, figure, and temporal splits; baseline evaluation report; rarity and missingness profiles; calibration protocol.

**Success criteria:** Baselines are reproducible across seeds; publication and figure leakage are measured; unseen labels are not treated as negatives; confidence intervals are reported when feasible.

### WP3. Multimodal representation learning

**Purpose:** Align structured, text, graph, genotype, image, and approved video evidence for rare-case retrieval.

**Deliverables:** modality-specific encoders, fusion models, missing-modality analysis, ablation study, and representation-learning paper.

**Success criteria:** Improvements are measured under strict splits; gains persist after controlling for source and publication shortcuts; model cards describe modality limits and failure cases.

### WP4. Citation-faithful retrieval-augmented reasoning

**Purpose:** Develop a system that retrieves evidence records and generates candidate hypotheses with source identifiers and explicit contradiction handling.

**Deliverables:** retrieval-augmented language or vision-language model, evidence-grounding evaluator, candidate packages, and reasoning paper.

**Success criteria:** Citation completeness and claim-level support improve over non-retrieval baselines; unsupported claims and contradictions are quantified; abstention is available.

### WP5. Uncertainty and experimental decision support

**Purpose:** Develop calibrated prediction sets and risk-aware candidate selection for prospective experiments.

**Deliverables:** ensemble and calibration comparison, conformal or risk-controlling method, risk-coverage analysis, selection protocol, and uncertainty paper.

**Success criteria:** The selected operating point has a pre-specified risk interpretation; out-of-distribution cases are detected better than raw-score baselines; candidate packages communicate evidence and uncertainty to the laboratory.

### WP6. Prospective validation and thesis synthesis

**Purpose:** Test selected predictions, analyze experimental utility, and integrate the papers into a coherent thesis.

**Deliverables:** locked experimental protocol, laboratory outcomes, validation analysis, compilation thesis, public software release, and Swedish popular-science summary.

**Success criteria:** At least one end-to-end prediction is traceable to a pre-specified test; experimental outcomes are versioned; the thesis distinguishes independent doctoral contributions from collaboration; all degree and course requirements are documented.

## 4.2 Four-year timetable

The timetable assumes 48 months of net doctoral study. Up to 20% departmental duties may be scheduled separately and may affect the calendar duration. The official individual study plan will be agreed with the supervisors and revised at least annually.

| Period | Research and training focus | Monitorable milestones and outputs |
|---|---|---|
| Year 1, Q1-Q2 | Research ethics, statistical machine learning, probabilistic ML, deep learning, scientific writing; ZFIN snapshot and governance | Approved data-management and ethics plan; versioned snapshot; data dictionary; ontology closure; reproducibility tests |
| Year 1, Q3-Q4 | Evidence graph, candidate cards, transparent retrieval, initial benchmark | Evidence infrastructure release; baseline paper draft; publication-disjoint and gene-disjoint benchmark protocols; annual review |
| Year 2, Q1-Q2 | Missingness, rarity, publication and temporal leakage; approved expression, genotype, and metadata extensions | Leakage audit; benchmark release; calibrated baseline; half-time research package |
| Year 2, Q3-Q4 | Text, graph, metadata, and approved visual representation learning | Multimodal representation prototype; modality ablations; Paper 1 or Paper 2 submission; half-time seminar if scheduled |
| Year 3, Q1-Q2 | Retrieval-augmented reasoning with evidence cards and stable citations | Claim-level grounding evaluator; retrieval-augmented prototype; citation and contradiction results |
| Year 3, Q3-Q4 | Deep ensembles, calibration, conformal or risk-controlling uncertainty; experimental pilot design | Locked candidate-selection protocol; uncertainty paper draft; laboratory review and approval of experimental plan |
| Year 4, Q1-Q2 | Prospective validation, outcome analysis, robustness and external replication | Experimental validation report; updated evidence and outcome schema; final model card; software release |
| Year 4, Q3-Q4 | Thesis integration, summary chapter, papers, defense preparation, Swedish popular-science summary | Compilation thesis; supervisor and internal review; final repository archive; public defence preparation |

## 4.3 Doctoral courses and professional development

The Machine Learning general study syllabus specifies mandatory subject-specific coursework in statistical machine learning, deep learning, probabilistic machine learning, and reinforcement learning totaling 20 credits, together with relevant breadth in mathematics, statistics, algorithms, and programming. Research ethics of at least 2 credits is mandatory for the doctoral degree. Scientific writing is recommended, and higher-education teaching training is relevant if departmental teaching duties are assigned (Uppsala University, 2026b).

The initial individual study plan should select courses in consultation with the supervisors and the professor responsible for doctoral studies. The project should also include seminars in multimodal learning, probabilistic modeling, computer vision, scientific machine learning, developmental biology, and research data governance. The doctoral student will use the WASP Graduate School and relevant interdisciplinary DDLS training for broader research development.

## 4.4 Thesis architecture

The expected thesis format is a compilation thesis. The precise paper set will be agreed with the supervisors, but a coherent provisional structure is:

**Summary chapter:** scientific motivation, conceptual framework, integrated methods, contribution statement, limitations, ethical considerations, and synthesis of computational and experimental evidence.

**Paper 1.** Provenance-preserving and leakage-aware benchmarks for evidence-grounded zebrafish phenotype retrieval.

**Paper 2.** Multimodal representation learning for rare cardiovascular gene-phenotype discovery under missing modalities and distribution shift.

**Paper 3.** Citation-faithful retrieval-augmented vision-language reasoning over heterogeneous scientific archives.

**Paper 4.** Calibrated uncertainty, abstention, and prospective experimental utility for rare phenotype prioritization.

**Open-source contribution:** versioned software, benchmark protocols, data schemas, evidence-card format, model cards, and reproducibility documentation.

The final thesis will include a contribution statement for every co-authored paper. The Faculty of Science and Technology requires a Swedish popular-science summary of at least two pages for the doctoral thesis, which will be planned in the final year.

# Chapter 5. Risks, limitations, and alternatives

## 5.1 Data coverage and schema risk

**Risk:** ZFIN report schemas, identifiers, or access conditions change, or the local snapshot does not cover enough rare cardiovascular cases.

**Mitigation:** versioned manifests, checksums, schema tests, snapshot-specific reports, broader approved reports, and explicit uncertainty about coverage. If a report is unavailable, the project will narrow the claim rather than silently impute data.

## 5.2 Label incompleteness and positive-unlabeled risk

**Risk:** missing annotations are mistaken for biological negatives, leading to biased evaluation.

**Mitigation:** positive-unlabeled framing, unseen-label accounting, experimental labels where possible, and separate negative controls with documented biological meaning.

## 5.3 Leakage and shortcut learning

**Risk:** a model exploits publication, laboratory, figure, or duplicate-record signals rather than biological evidence.

**Mitigation:** publication, figure, gene, and temporal splits; duplicate audits; source-overlap reporting; modality ablation; counterfactual or perturbed controls; and expert review of representative predictions.

## 5.4 Visual-data rights and availability

**Risk:** linked images or videos cannot be legally redistributed or are not available in sufficient quantity.

**Mitigation:** rights-aware manifests, metadata-only baselines, open-access or laboratory-approved visual data, and a valid text-graph-genotype pathway that remains scientifically useful without restricted assets.

## 5.5 Computational cost

**Risk:** large vision-language models or video encoders exceed available compute.

**Mitigation:** start with compact baselines, freeze encoders where appropriate, use parameter-efficient adaptation, log compute and energy, and design experiments that distinguish scientific gains from scale effects.

## 5.6 Calibration under distribution shift

**Risk:** calibration on a benchmark does not transfer to new genes, publications, laboratories, or assays.

**Mitigation:** independent calibration sets, temporal and gene-disjoint evaluation, conformal or risk-controlling methods, recalibration policies, and experimental utility analysis.

## 5.7 Experimental uncertainty

**Risk:** a model prediction is not confirmed because of assay limitations, developmental timing, perturbation efficiency, or biological heterogeneity.

**Mitigation:** pre-specified controls, replicate design, blinded assessment where feasible, outcome categories that include inconclusive and not tested, and interpretation limited to the tested assay.

## 5.8 Scope management

**Risk:** the project attempts to ingest every modality and develop every model family within four years.

**Mitigation:** staged work packages, milestone gates, a structured baseline that is publishable on its own, and annual revision of the individual study plan. The thesis can make a contribution even if one visual or video modality remains unavailable.

# Chapter 6. Expected outputs and impact

## 6.1 Scientific outputs

The project aims to produce four peer-reviewed research papers, a coherent doctoral thesis, open-source software, benchmark and evaluation protocols, and experimentally tested candidate hypotheses. The papers will target leading machine-learning and interdisciplinary scientific venues appropriate to the actual contribution and evaluation maturity.

## 6.2 Methodological impact

The project will provide a reusable pattern for trustworthy machine learning over scientific archives: preserve source records, normalize domain ontologies, evaluate under leakage-resistant splits, retrieve before reasoning, cite claims, calibrate uncertainty, and validate decisions prospectively. This pattern should transfer beyond zebrafish to other biological and scientific archives with heterogeneous evidence.

## 6.3 Biological and translational impact

The immediate biological output is a better prioritization of experiments, not an autonomous diagnosis or causal claim. By making uncertainty and evidence visible, the system can help the laboratory allocate finite experimental effort to candidates that are both scientifically interesting and appropriately supported. The project may identify novel cardiovascular gene functions, but every such claim will remain conditional on experimental validation.

## 6.4 Open science and reproducibility

The repository will release code, schemas, benchmark protocols, derived reports where permitted, evidence-card formats, model cards, and documentation. Restricted raw files and image bytes will remain outside the repository with checksums and source links. Each release will state the exact data snapshot, code commit, software environment, and known limitations.

# Conclusion

This proposal defines a four-year research programme for trustworthy multimodal reasoning over zebrafish scientific archives. It starts from a measured and reproducible structured-data foundation, then builds toward multimodal representation learning, citation-faithful retrieval-augmented reasoning, calibrated uncertainty, and prospective experimental validation. The programme is ambitious but staged. It protects scientific validity by treating provenance, missingness, leakage, abstention, and experimental confirmation as central design requirements rather than afterthoughts.

The current repository demonstrates that the first foundation is feasible: cardiovascular evidence can be extracted from a dated ZFIN snapshot, linked to source records, ranked with transparent baselines, and evaluated with explicit rarity and leakage diagnostics. The PhD contribution will be to develop the next layers of this system and test whether they improve both computational reliability and experimental discovery.

# References

Angelopoulos, A. N., & Bates, S. (2023). Conformal prediction: A gentle introduction. *Foundations and Trends in Machine Learning, 16*(4), 494–591. https://doi.org/10.1561/2200000101

Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. *Proceedings of the 34th International Conference on Machine Learning, 70*, 1321–1330. https://proceedings.mlr.press/v70/guo17a.html

Howe, D. G., Bradford, Y. M., Conlin, T., Eagle, A. E., Fashena, D., Frazer, K., Knight, J., Mani, P., Martin, R., Moxon, S. A., Paddock, H., Pich, C., Ramachandran, S., Ruef, B. J., Ruzicka, L., Schaper, K., Shao, X., Singer, A., Sprunger, B., Van Slyke, C. E., & Westerfield, M. (2013). ZFIN, the Zebrafish Model Organism Database: Increased support for mutants and transgenics. *Nucleic Acids Research, 41*(D1), D854–D860. https://doi.org/10.1093/nar/gks938

Lakshminarayanan, B., Pritzel, A., & Blundell, C. (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. *Advances in Neural Information Processing Systems, 30*. https://proceedings.neurips.cc/paper/2017/hash/9ef2ed4b7fd2c810847ffa5fa85bce38-Abstract.html

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems, 33*. https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

Musso, G., Tasan, M., Mosimann, C., Beaver, J. E., Plovie, E., Carr, L. A., Chua, H. N., Dunham, J., Zuberi, K., Rodriguez, H., Morris, Q., Zon, L., Roth, F. P., & MacRae, C. A. (2014). Novel cardiovascular gene functions revealed via systematic phenotype prediction in zebrafish. *Development, 141*(1), 224–235. https://doi.org/10.1242/dev.099796

Uppsala University. (2026a). *Doctoral studies: Department of Information Technology*. https://www.uu.se/en/department/information-technology/doctoral-studies

Uppsala University. (2026b). *General study syllabus for Machine Learning*. Faculty of Science and Technology. https://www.uu.se/en/staff/faculty/science-and-technology/education-and-teaching/doctoral-studies/subjects-and-study-plans/subjects/machine-learning

Uppsala University. (2026c). *Guidelines for doctoral studies at Uppsala University*. https://www.uu.se/en/staff/organisation-and-governance/regulations/guidelines-for-doctoral-studies-at-uppsala-university

Uppsala University. (2026d). *PhD student in Machine Learning focusing on Multimodal Learning* [Job advertisement]. https://www.uu.se/en/about-uu/join-us/jobs-and-vacancies/job-details?query=997533

biocodebreaker. (2026). *CardioZFIN Evidence: Reproducible provenance-preserving ZFIN evidence retrieval pilot* [Computer software]. GitHub. https://github.com/biocodebreaker/cardiozfin-evidence
