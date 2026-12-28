# CardioZFIN Evidence: A Provenance-Preserving and Leakage-Aware Feasibility Pilot for Evidence-Grounded Cardiovascular Gene–Phenotype Retrieval in Zebrafish

**Author:** [Author name to be completed]

## Abstract

Multimodal scientific archives create an opportunity to discover rare biological phenomena, but they also create a high-risk setting for machine learning: incomplete annotations, heterogeneous evidence, distribution shift, and models that produce plausible explanations without reliable provenance. We report a reproducible feasibility pilot for evidence-grounded cardiovascular gene–phenotype retrieval from the Zebrafish Information Network (ZFIN). The pilot was designed as the first implementation slice of a larger programme on multimodal representation learning, retrieval-augmented reasoning, and uncertainty quantification for scientific archives. We retrieved a dated ZFIN snapshot, applied a transparent cardiovascular ontology filter, retained source identifiers and URLs, constructed a typed evidence graph, and evaluated lexical and structured retrieval under publication-bucket and gene-disjoint splits. The local snapshot contained 172,912 source rows. The initial ontology-filtered evidence table contained 1,041 records, 273 genes, 280 publications, and 296 included anatomy terms. An integrated two-slot audit produced 1,067 source records, 567 unique gene–phenotype edges, 276 genes, 290 anatomy-quality labels, 511 fish, and 284 publications. On a publication-disjoint edge-recovery benchmark, BM25 achieved Recall@10 of 0.500, Recall@50 of 1.000, and mean reciprocal rank of 0.179 over 20 evaluable test queries. A structured matcher and a hybrid scorer did not improve the BM25 baseline. A separate gene-disjoint rarity-aware benchmark achieved Recall@10 of 0.290, Recall@25 of 0.451, Recall@50 of 0.586, and mean reciprocal rank of 0.231 for 47 test genes with labels observed in training; 17 additional test genes had only unseen labels and were reported as such rather than converted into biological negatives. The resulting uncertainty metrics are diagnostic rather than biological validation: the calibration benchmark had 190 out-of-distribution or unrecoverable queries, zero supported queries under the current threshold, and no selective-accuracy estimate. The work therefore establishes a reproducible, auditable substrate and exposes the principal evaluation risks, but it does not yet constitute a multimodal model, a calibrated biological predictor, or experimental validation. We specify the remaining steps required to develop and test those components, including broader ZFIN ingestion, image and video governance, leakage-resistant multimodal evaluation, distribution-free uncertainty sets, and prospective laboratory validation.

**Keywords:** zebrafish; ZFIN; scientific machine learning; retrieval-augmented generation; evidence provenance; uncertainty quantification; gene–phenotype prediction; multimodal learning; reproducibility

## 1. Introduction

Scientific discovery frequently depends on observations that are rare, weakly standardized, or distributed across multiple evidence modalities. A single biological claim may be supported by an image, a video sequence, a genotype, a phenotype annotation, a publication, and a textual description. These sources are valuable precisely because they capture different aspects of an experiment, but they are difficult to search and combine with conventional information retrieval. Multimodal foundation models appear promising for this setting, yet fluent generation is not equivalent to scientific correctness. In particular, a model can be overconfident when a relevant case is rare, when evidence is absent, or when several records are only superficially similar.

The zebrafish is a particularly suitable model organism for developing trustworthy methods of this kind. Its experimental tractability, genetic manipulability, and extensive phenotypic annotation support systematic investigation of gene function. ZFIN is a major public resource for zebrafish biology. It curates genes, mutants, transgenics, phenotypes, genotypes, expression, anatomy, and publications, and provides downloadable reports that support computational reuse (Howe et al., 2013). These properties make ZFIN a realistic testbed for evidence-grounded machine learning, while its incomplete and heterogeneous annotations make it a realistic test of scientific robustness.

There is a strong biological precedent for computational prioritization followed by experimental testing. Musso et al. (2014) used machine learning to prioritize zebrafish genes for phenotypic assays and experimentally evaluated 16 high-confidence cardiovascular predictions. Detailed follow-up identified novel cardiac defects for 11 tested genes. That study illustrates the practical value of ranking candidates for finite experimental resources. It also establishes an important standard for the present project: model outputs should be treated as experimentally testable hypotheses, not as biological conclusions.

The machine learning literature provides complementary methodological guidance. Retrieval-augmented generation combines a learned generator with an external non-parametric index, enabling access to information not stored in model parameters (Lewis et al., 2020). In scientific applications, however, retrieval must preserve the identity of the supporting record and distinguish direct evidence from model interpretation. Uncertainty must also be evaluated separately from ranking quality. Deep ensembles provide a practical route to predictive uncertainty and can signal distribution shift (Lakshminarayanan et al., 2017), while calibration methods address whether numerical confidence corresponds to empirical correctness (Guo et al., 2017). Conformal prediction offers distribution-free prediction sets under stated exchangeability conditions, including extensions for structured outputs and abstention (Angelopoulos & Bates, 2023).

This paper reports the work completed so far toward that broader objective. The contribution is deliberately narrower than the final PhD programme. We establish a reproducible structured-data pilot that can be inspected record by record, generate cardiovascular evidence packages, compare transparent retrieval baselines, audit rarity and leakage, and define the boundary between what is currently supported and what remains to be built. The paper makes four contributions:

1. A dated, provenance-preserving cardiovascular evidence extraction pipeline for a local ZFIN snapshot, with ontology filtering, source identifiers, URLs, and reproducible derived reports.
2. A typed evidence graph and candidate evidence-card representation for the query `heart abnormal`.
3. Publication-disjoint retrieval and uncertainty diagnostics that expose out-of-distribution cases rather than treating missing annotations as biological negatives.
4. A gene-disjoint, rarity-aware gene–phenotype benchmark with an explicit publication-overlap audit and a perturbed negative control.

The central claim is methodological: transparent evidence engineering and leakage-aware evaluation are necessary foundations for trustworthy multimodal reasoning over scientific archives. We do not claim that the current pilot solves multimodal representation learning, calibrated biological prediction, causal inference, or laboratory validation.

## 2. Background and related work

### 2.1 ZFIN as a scientific evidence archive

ZFIN provides a curated information layer for zebrafish research rather than a single homogeneous table. Its records connect biological entities, anatomical terms, phenotype descriptors, fish or line identifiers, publications, and experimental context. Such a resource is useful for machine learning only if these links are retained. Flattening the archive into a list of gene names would destroy the provenance needed to verify a prediction and would make it difficult to distinguish direct annotations from derived associations.

The present pilot therefore treats a ZFIN record as an evidence-bearing object. Each derived row retains the relevant gene, anatomy, phenotype, fish, publication, source report, and ZFIN identifiers where available. The resulting table is not intended to be a complete representation of zebrafish cardiovascular biology. It is a reproducible view of a defined snapshot and a defined ontology closure.

### 2.2 Computational prioritization and experimental follow-up

Musso et al. (2014) demonstrated a workflow in which computational ranking was used to allocate experimental effort. Their cardiovascular validation is relevant for two reasons. First, it shows that prioritization can be scientifically useful even when the model is not a mechanistic explanation. Second, it makes clear that the final assessment of a novel prediction requires a prospective assay with appropriate controls. The current work follows the first part of that workflow while explicitly reserving the second part for collaboration with an experimental laboratory.

### 2.3 Retrieval, provenance, and uncertainty

Retrieval-augmented systems are attractive for scientific archives because they can cite records at inference time. The scientific requirement is stronger than ordinary answer retrieval: the system should identify the exact supporting evidence, report when the evidence is weak or absent, and avoid converting an annotation gap into a negative result. Calibration and abstention are therefore first-class objectives. A confidence score that is not evaluated against a held-out correctness target should not be described as a probability of biological truth.

## 3. Materials and methods

### 3.1 Study design and reproducibility

The repository, `cardiozfin-evidence`, contains the source code, configuration, derived reports, tests, documentation, and research plan for this pilot. The implementation targets Python 3.11 or later and has no external runtime dependencies in its project metadata. The repository records the code state used to generate the current reports. The most recent public provenance commit at the time of writing is `fc3b819`.

Raw ZFIN report files are not committed to the public repository. The repository instead contains retrieval configuration, checksums and provenance documentation, deterministic scripts, and derived tabular or JSON reports. This choice limits redistribution of source material while preserving a route for independent regeneration. No image or video bytes were committed. All generated analyses use explicit deterministic seeds where a split is required: 20261227 for the publication-bucket retrieval benchmark and 20261228 for the gene-disjoint rarity benchmark.

### 3.2 Data sources and snapshot scope

The local application snapshot was retrieved on 27 December 2026 and included six report classes: `phenoGeneCleanData_fish`, `genofig_fish`, `fish_model_disease`, `CRISPR`, `anatomy_item`, and `anatomy_relationship`. The broader configuration declares additional ZFIN reports, but those reports were not treated as ingested data for this paper. The main source report contained 172,912 rows in the local snapshot. The distinction between configured and ingested reports is recorded to prevent an apparently complete configuration from being mistaken for complete coverage.

### 3.3 Cardiovascular ontology filtering

The cardiovascular subset was defined using ZFIN anatomical ontology root `ZFA:0000010`, cardiovascular system. The ontology closure followed `is_a` and `part of` relations. The resulting closure contained 296 included anatomy terms. The initial evidence-table pipeline retained the first affected anatomy term in the source record to create a stable evidence row. The later integrated audit examined both affected-anatomy slots, which is why its record and label counts differ from the initial evidence-table counts.

The integrated audit represented phenotype labels as an anatomy-quality composite, `anatomy_id|quality_id`, and retained the source gene, phenotype label, fish, and publication. This representation preserves the distinction between an anatomical location and a quality such as increased, decreased, abnormal, or absent. It also permits a rarity analysis based on how many distinct genes support each composite label.

### 3.4 Evidence table, graph, and evidence cards

The primary evidence table stores row-level provenance, including source report, source row identifier where available, gene identifier, anatomy identifiers, phenotype identifiers, fish identifier, publication identifier, and source URL. Context indicators record whether the row is associated with CRISPR information, fish-figure metadata, or a disease-model context.

The evidence graph contains typed nodes and edges for genes, anatomy terms, phenotype terms, fish, publications, source records, and evidence links. Evidence cards are compact machine-readable packages that group a candidate gene with the supporting records and URLs used to justify its retrieval. These cards are intended as an intermediate interface between retrieval and future language or vision-language reasoning. They are not generated prose and do not imply that every linked publication directly proves the candidate claim.

For a concrete end-to-end query, the pipeline processed `heart abnormal`. It returned 25 candidate genes and generated a candidate summary and evidence-card outputs. The candidate `support_score` is an uncalibrated evidence-support heuristic. It is not a probability of biological truth, causal effect, or experimental success.

### 3.5 Retrieval baselines

Three transparent retrieval methods were compared. The first was BM25 with `k1 = 1.2` and `b = 0.75` over an ontology-filtered evidence-text field. The second used exact token overlap in structured anatomy and phenotype fields. The third was a hybrid score formed from min-max-normalized BM25, structured overlap, and source diversity:

\[
S_{hybrid} = 0.60S_{BM25} + 0.25S_{structured} + 0.15S_{diversity}.
\]

Source diversity incorporated publication presence, figure presence, and a capped count of source-context indicators. Candidate genes were ranked by the sum of their three highest-scoring evidence-row scores. This aggregation rewards multiple strong records without allowing a large number of weak records to dominate the ranking.

### 3.6 Publication-disjoint retrieval benchmark

The first evaluation measured held-out edge recovery rather than biological truth. Publications were assigned to deterministic SHA-256 buckets. Rows with bucket values below 0.60 formed the training set, values from 0.60 up to but excluding 0.80 formed calibration, and the remaining rows formed the test set. The split contained 611 training rows, 220 calibration rows, and 210 test rows.

For each test annotation, the target gene was temporarily held out and the query was constructed from the held-out annotation. A query was evaluable only when the target gene was recoverable from the training index. Genes absent from the training index were reported as out-of-distribution or unrecoverable, not as biological negatives. Retrieval quality was summarized with Recall@10, Recall@50, and mean reciprocal rank. The benchmark is therefore a publication-disjoint edge-recovery proxy and should not be interpreted as experimental validation.

### 3.7 Calibration and abstention diagnostics

The baseline applied Platt logistic calibration to retrieval scores using the 220-row calibration split. The calibrated score was used with a target risk of 0.2 and a support threshold of 1.0. We recorded the Brier score, expected calibration error, citation completeness, the number of supported queries, and whether an abstention decision was produced for out-of-distribution examples. Calibration was evaluated against top-ranked retrieval correctness in the generated benchmark. It was not evaluated against biological truth.

### 3.8 Gene-disjoint rarity-aware benchmark

The integrated benchmark used source-level gene–phenotype edges from the cardiovascular audit. It contained 1,067 source records and 567 unique gene–phenotype edges. Labels were ranked by the number of distinct supporting genes and assigned deterministic rarity deciles, with decile 0 representing the rarest labels and decile 9 the most common labels.

Genes were split deterministically into 70% training, 10% development, and 20% test partitions, stratified by the minimum rarity decile of each gene’s labels. The resulting partitions contained 189 training genes, 23 development genes, and 64 test genes. The popularity prior was fitted on training genes only. Test genes with labels seen in training were evaluated on known labels. Test genes whose labels were all unseen in training were reported separately. This distinction is essential in a positive-unlabeled scientific archive: failure to retrieve an unobserved label does not establish that the gene lacks that phenotype.

The benchmark reported Recall@10, Recall@25, Recall@50, and mean reciprocal rank. It also recorded publication overlap between training records and test genes. As a simple negative control, true labels were compared with randomly perturbed labels using rank percentiles. The control was diagnostic of ranking signal, not a substitute for prospective validation.

### 3.9 Visual-data governance

The project generated a metadata-only figure manifest containing figure identifiers, fish identifiers, gene identifiers, publication identifiers, source URLs, rights status, retrieval status, and content hashes where available. The current manifest contains 1,466 metadata rows. Image rights remain unverified, retrieval status remains `not_downloaded`, and no image bytes are included in the repository. Consequently, the current paper reports no image encoder, visual representation learning result, video analysis, or multimodal fusion experiment.

### 3.10 Statistical interpretation

The analyses are descriptive feasibility evaluations. No confidence intervals, hypothesis tests, or external replication estimates were computed in the current pilot. Metrics are reported at their generated precision and rounded in the narrative for readability. We avoid causal language and treat annotation labels as observed evidence rather than ground-truth biological states. Future evaluations will require multiple seeds, bootstrap intervals, publication-disjoint and temporal splits, and a pre-specified experimental validation protocol.

## 4. Results

### 4.1 Snapshot and evidence coverage

The source-level scan processed 172,912 rows. The initial cardiovascular evidence table contained 1,041 evidence rows, 273 genes, 280 publications, and 296 included anatomy terms. The integrated audit, which considered both affected-anatomy slots and composite anatomy-quality labels, contained 1,067 source records, 567 unique gene–phenotype edges, 276 genes, 290 anatomy-quality labels, 511 fish, and 284 publications. It identified 342 duplicate source record-edge combinations under the audit’s duplicate definition.

The evidence distribution was highly uneven. Of the composite labels, 195 were supported by only one gene, and 118 were supported by only one source record. This establishes a concrete rare-event setting for uncertainty and abstention research. It also shows why aggregate accuracy alone would be inadequate: a model can perform well on frequent labels while failing on the sparse cases most relevant to discovery.

### 4.2 Candidate evidence package

The query `heart abnormal` returned 25 candidate genes under the transparent ontology-filtered ranking. The output included candidate summaries, evidence cards, a graph representation, and row-level cardiovascular evidence. Each candidate was linked to source records rather than presented as an unsupported model statement. The resulting package is suitable for human inspection and for use as a retrieval layer in a future language or vision-language system.

### 4.3 Publication-disjoint retrieval

Table 1 reports retrieval performance. BM25 had the highest Recall@10 and MRR among the three methods. All methods reached Recall@50 of 1.000 on their respective evaluable queries, but the number of evaluable queries differed because unrecoverable targets were excluded from the ranking metric and reported separately.

| Method | Evaluable test queries | Recall@10 | Recall@50 | MRR |
|---|---:|---:|---:|---:|
| BM25 | 20 | 0.500 | 1.000 | 0.179 |
| Structured overlap | 22 | 0.409 | 1.000 | 0.201 |
| Hybrid | 21 | 0.381 | 1.000 | 0.131 |

The hybrid method did not improve the lexical baseline in this small benchmark. This negative result is informative. Source diversity and exact structured overlap did not automatically produce better held-out ranking, and the weights were not learned or tuned against an independent validation target. The result supports retaining BM25 as a transparent baseline while more carefully designing learned multimodal and graph-aware methods.

The benchmark recorded 190, 188, and 189 unrecoverable or out-of-distribution queries for BM25, structured overlap, and the hybrid method, respectively. These cases are not failures that can be safely relabeled as negative biology. They are evidence that the current index and split do not provide support for many held-out query targets.

### 4.4 Calibration and abstention

The Platt-calibrated baseline produced a Brier score of 0.000342 and an expected calibration error of 0.0185 on the generated retrieval benchmark. These values should not be interpreted as evidence that the system is biologically calibrated. The calibration target was top-ranked retrieval correctness, only 20 test queries were evaluable for retrieval, and the uncertainty report contained zero supported queries under the current support threshold. Selective accuracy was therefore not estimable.

The system did produce explicit abstention examples when the target gene was absent from the training index. This behavior is preferable to silently returning a confident biological claim, but it is only a basic out-of-distribution guard. A scientifically useful abstention policy will require evaluation across confidence, evidence completeness, source disagreement, rarity, and distribution shift, followed by prospective testing of the resulting candidate sets.

### 4.5 Gene-disjoint rarity benchmark

On the gene-disjoint benchmark, 47 test genes had at least one known label in the training index and 17 test genes had only unseen labels. Among the 47 evaluable genes, the train-only popularity baseline achieved Recall@10 of 0.290, Recall@25 of 0.451, Recall@50 of 0.586, and MRR of 0.231. The baseline therefore recovered some labels but left substantial room for methods that use evidence semantics, graph structure, genotype context, and visual or temporal information.

The test set contained 64 genes, of which 24 shared at least one publication with the training partition. The observed publication-overlap rate was 0.375. This audit prevents the gene-disjoint split from being described as fully publication-independent. It also motivates a stricter future benchmark in which publication overlap is removed or explicitly modeled.

The perturbed negative control contained 90 true and 90 randomly perturbed cases. Mean true rank percentile was 0.710, compared with 0.474 for the random control. This provides a modest diagnostic that the ranking contains signal beyond the perturbation baseline. It does not establish generalization, biological validity, or superiority to a stronger baseline.

Performance was not uniform across rarity deciles. The rarest decile contained only three test genes and had Recall@10 of 0.067, whereas the most common decile contained 19 test genes and had Recall@10 of 0.526. These strata are too small and imbalanced for strong conclusions, but the pattern is consistent with the central motivation for the project: rare labels are both scientifically important and statistically difficult.

## 5. Discussion

This pilot establishes the infrastructure needed to study evidence-grounded reasoning in a scientific archive without prematurely claiming a solved multimodal problem. The main result is not that a simple ranker is state of the art. It is that a transparent pipeline can expose the evidence boundary, preserve record-level provenance, distinguish known from unseen labels, and reveal where evaluation is vulnerable to leakage or out-of-distribution behavior.

The retrieval experiment produced a useful negative finding. Adding structured overlap and a hand-designed source-diversity term did not improve the BM25 baseline on publication-disjoint edge recovery. This suggests that the next method should not simply add more heuristic features. It should learn representations that align phenotype language, anatomy ontology, genotype context, and experimental evidence, while maintaining an explicit retrieval path to source records. A future model should be compared against the current BM25 baseline under identical splits and should report both ranking quality and evidence faithfulness.

The rarity benchmark further clarifies the scientific objective. The current popularity baseline retrieves frequent labels more effectively than rare labels, but its outputs are not biological discoveries. They are hypotheses generated from observed annotation structure. A useful future system should prioritize candidates that are both biologically plausible and under-supported, then communicate the uncertainty and evidence gap to a researcher. The correct output for an unsupported case may be an abstention or a proposed experiment, not a fabricated explanation.

The design is aligned with the precedent of experimental zebrafish prioritization. Musso et al. (2014) showed that computational prioritization can guide assays, but the scientific value came from experimental testing. The future endpoint for this project should therefore be a prospective, pre-specified validation study in collaboration with the experimental laboratory. Candidate selection, controls, phenotyping endpoints, and stopping rules should be defined before the test set is opened to avoid post hoc confirmation.

## 6. Work remaining

The following work is required before the project can support claims about trustworthy multimodal reasoning or biological discovery:

1. **Complete and audit data integration.** Ingest the remaining approved ZFIN reports, especially fish-level, genotype, expression, publication, and experimental-context records. Validate many-to-many joins and preserve record-level identifiers through every transformation.
2. **Strengthen benchmark design.** Add publication-disjoint, temporal, gene-disjoint, and cross-context splits. Use multiple seeds, bootstrap confidence intervals, and pre-specified comparisons. Treat unseen labels and missing annotations as positive-unlabeled or out-of-distribution cases rather than negatives.
3. **Develop multimodal representations.** Add rights-cleared images and videos only after provenance, access rights, and content hashes are verified. Compare modality-specific encoders with graph, text, and metadata fusion. Evaluate whether each modality improves rare-case retrieval under strict leakage controls.
4. **Build evidence-grounded reasoning.** Use retrieval-augmented generation or a vision-language model that receives evidence records with stable identifiers. Require claim-level citations and evaluate citation completeness, entailment, contradiction, and unsupported-claim rates, not only answer similarity.
5. **Implement calibrated uncertainty.** Compare deep ensembles, post-hoc calibration, distribution-free conformal sets, and abstention policies. Report reliability diagrams, Brier score, ECE, risk-coverage curves, selective risk, and out-of-distribution detection, all on independent evaluation data.
6. **Conduct prospective experimental validation.** Pre-register a candidate selection rule, select a manageable number of hypotheses, define appropriate controls and phenotyping endpoints, and test the highest-priority candidates experimentally. Feed the resulting outcomes back into a versioned evaluation set without changing the original test labels.

## 7. Limitations

First, this is a structured-data feasibility pilot, not a completed multimodal foundation-model study. No image encoder, video model, multimodal fusion model, or vision-language generator was trained or evaluated. The figure manifest contains metadata only, and image rights have not been verified.

Second, the data are a dated local snapshot rather than a continuously synchronized representation of ZFIN. The current application snapshot includes six report classes, while the broader configuration declares additional reports that were not ingested. The conclusions therefore apply only to the documented snapshot and schema.

Third, ZFIN annotations are not exhaustive biological negatives. An absent annotation may reflect an untested gene, an uncurated result, a different experimental context, or an ontology mismatch. The benchmark explicitly separates unseen labels and unrecoverable targets, but the current evaluation remains limited by the available positive evidence.

Fourth, the publication-disjoint retrieval benchmark has few evaluable queries because many held-out targets are absent from the training index. The gene-disjoint benchmark audits publication overlap but does not remove it. The resulting metrics are useful diagnostics, not final estimates of generalization.

Fifth, the calibration values are easy to overinterpret. The Brier score and ECE were computed against a generated retrieval correctness target, not experimental truth. There were zero supported queries under the current threshold, and selective accuracy was not available. A future calibration study must use larger, independently held-out targets and a clinically or experimentally meaningful decision rule.

Sixth, the analysis reports no confidence intervals, external dataset replication, causal estimates, or prospective experimental outcomes. The popularity prior and the perturbed negative control are baselines for auditability, not evidence of biological mechanism. The rarest strata are especially small, so their metrics should not be generalized.

## 8. Conclusion

We developed a reproducible, provenance-preserving feasibility pilot for cardiovascular gene–phenotype retrieval from a ZFIN snapshot. The work yields a structured evidence table, typed graph, candidate evidence cards, transparent retrieval baselines, publication-disjoint edge-recovery diagnostics, a rarity-aware gene-disjoint benchmark, and an explicit visual-data governance boundary. The results show measurable but limited label recoverability, weaker performance on rare strata, substantial out-of-distribution behavior, and no evidence that the current hand-designed hybrid improves BM25.

The principal scientific contribution at this stage is an auditable foundation for the larger project. The next advances must come from complete data integration, multimodal representation learning, citation-faithful reasoning, calibrated abstention, and prospective laboratory validation. Until those steps are completed, the system should be used to organize and prioritize evidence, not to assert biological truth.

## Data and code availability

Code, configuration, documentation, tests, and derived reports are available in the public repository `https://github.com/biocodebreaker/cardiozfin-evidence`. Raw ZFIN reports are excluded from version control, and no image or video bytes are distributed. The repository records the retrieval configuration, local checksums where available, generated report schemas, and the code commit used for the current public state. The comparison material attributed by the user to Wajo.ai is recorded as user-provided provenance in the repository’s integration audit and is not treated as an independent scientific data source.

## References

Angelopoulos, A. N., & Bates, S. (2023). Conformal prediction: A gentle introduction. *Foundations and Trends in Machine Learning, 16*(4), 494–591. https://doi.org/10.1561/2200000101

Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. *Proceedings of the 34th International Conference on Machine Learning, 70*, 1321–1330. https://proceedings.mlr.press/v70/guo17a.html

Howe, D. G., Bradford, Y. M., Conlin, T., Eagle, A. E., Fashena, D., Frazer, K., Knight, J., Mani, P., Martin, R., Moxon, S. A., Paddock, H., Pich, C., Ramachandran, S., Ruef, B. J., Ruzicka, L., Schaper, K., Shao, X., Singer, A., Sprunger, B., Van Slyke, C. E., & Westerfield, M. (2013). ZFIN, the Zebrafish Model Organism Database: Increased support for mutants and transgenics. *Nucleic Acids Research, 41*(D1), D854–D860. https://doi.org/10.1093/nar/gks938

Lakshminarayanan, B., Pritzel, A., & Blundell, C. (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. *Advances in Neural Information Processing Systems, 30*. https://proceedings.neurips.cc/paper/2017/hash/9ef2ed4b7fd2c810847ffa5fa85bce38-Abstract.html

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems, 33*. https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

Musso, G., Tasan, M., Mosimann, C., Beaver, J. E., Plovie, E., Carr, L. A., Chua, H. N., Dunham, J., Zuberi, K., Rodriguez, H., Morris, Q., Zon, L., Roth, F. P., & MacRae, C. A. (2014). Novel cardiovascular gene functions revealed via systematic phenotype prediction in zebrafish. *Development, 141*(1), 224–235. https://doi.org/10.1242/dev.099796
