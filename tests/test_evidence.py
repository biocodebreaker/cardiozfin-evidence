import unittest

from cardiozfin.evidence import ontology_closure, tokenize
from cardiozfin.retrieval import rank_candidates


class EvidenceTests(unittest.TestCase):
    def test_ontology_closure_follows_declared_relations(self):
        edges = [
            ("root", "heart", "part of"),
            ("heart", "ventricle", "is_a"),
            ("root", "unrelated", "develops from"),
        ]
        self.assertEqual(
            ontology_closure(["root"], edges, ["is_a", "part of"]),
            {"root", "heart", "ventricle"},
        )

    def test_tokenization_is_case_insensitive(self):
        self.assertEqual(tokenize("Heart valve; ABNORMAL"), ["heart", "valve", "abnormal"])

    def test_bm25_aggregates_to_gene(self):
        records = [
            {"gene_id": "gene-a", "gene_symbol": "a", "evidence_text": "heart abnormal", "record_id": "1", "publication_id": "p1", "figure_id": "f1", "source_context_count": "1"},
            {"gene_id": "gene-b", "gene_symbol": "b", "evidence_text": "kidney normal", "record_id": "2", "publication_id": "p2", "figure_id": "f2", "source_context_count": "0"},
        ]
        self.assertEqual(rank_candidates(records, "heart abnormal", 1)[0].gene_id, "gene-a")

    def test_structured_retrieval_uses_anatomy_and_phenotype_fields(self):
        records = [
            {
                "gene_id": "gene-a", "gene_symbol": "a",
                "evidence_text": "generic text", "anatomy_subterm_name": "heart",
                "anatomy_term_name": "heart", "anatomy_superterm_name": "cardiovascular system",
                "phenotype_keyword_name": "abnormal", "phenotype_tag": "abnormal",
                "record_id": "1", "publication_id": "p1", "figure_id": "f1",
                "source_context_count": "0",
            },
            {
                "gene_id": "gene-b", "gene_symbol": "b",
                "evidence_text": "heart abnormal", "anatomy_subterm_name": "kidney",
                "anatomy_term_name": "kidney", "anatomy_superterm_name": "renal system",
                "phenotype_keyword_name": "normal", "phenotype_tag": "normal",
                "record_id": "2", "publication_id": "p2", "figure_id": "f2",
                "source_context_count": "0",
            },
        ]
        self.assertEqual(
            rank_candidates(records, "heart abnormal", 1, method="structured")[0].gene_id,
            "gene-a",
        )

    def test_bm25_default_is_unchanged_and_hybrid_is_deterministic(self):
        records = [
            {
                "gene_id": "gene-a", "gene_symbol": "a", "evidence_text": "heart abnormal",
                "anatomy_subterm_name": "heart", "anatomy_term_name": "heart",
                "anatomy_superterm_name": "cardiovascular system",
                "phenotype_keyword_name": "abnormal", "phenotype_tag": "abnormal",
                "record_id": "1", "publication_id": "p1", "figure_id": "f1",
                "source_context_count": "1",
            },
            {
                "gene_id": "gene-b", "gene_symbol": "b", "evidence_text": "heart",
                "anatomy_subterm_name": "kidney", "anatomy_term_name": "kidney",
                "anatomy_superterm_name": "renal system",
                "phenotype_keyword_name": "normal", "phenotype_tag": "normal",
                "record_id": "2", "publication_id": "p2", "figure_id": "f2",
                "source_context_count": "0",
            },
        ]
        self.assertEqual(
            rank_candidates(records, "heart abnormal", 2)[0].gene_id,
            rank_candidates(records, "heart abnormal", 2, method="bm25")[0].gene_id,
        )
        first = rank_candidates(records, "heart abnormal", 2, method="hybrid")
        second = rank_candidates(records, "heart abnormal", 2, method="hybrid")
        self.assertEqual(first, second)

    def test_publication_split_keeps_each_publication_in_one_partition(self):
        from cardiozfin.evaluation import split_records

        records = [
            {"record_id": "1", "publication_id": "p1"},
            {"record_id": "2", "publication_id": "p1"},
            {"record_id": "3", "publication_id": "p2"},
            {"record_id": "4", "publication_id": "p3"},
        ]
        partitions = split_records(records, seed=20261227)
        locations = {}
        for index, partition in enumerate(partitions):
            for record in partition:
                previous = locations.setdefault(record["publication_id"], index)
                self.assertEqual(previous, index)


if __name__ == "__main__":
    unittest.main()
