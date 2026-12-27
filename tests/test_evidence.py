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


if __name__ == "__main__":
    unittest.main()
