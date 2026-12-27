import unittest

from cardiozfin.graph import evidence_graph


class GraphTests(unittest.TestCase):
    def test_evidence_nodes_are_unique_by_record_and_source_row(self):
        rows = []
        for source_row in ("10", "11"):
            rows.append({
                "record_id": "7301", "source_row": source_row, "record_sha256": source_row,
                "evidence_text": "heart abnormal", "gene_id": "gene-1", "gene_symbol": "g1",
                "phenotype_keyword_id": "PATO:1", "phenotype_keyword_name": "abnormal",
                "anatomy_subterm_id": "ZFA:1", "anatomy_subterm_name": "heart",
                "fish_id": "fish-1", "fish_display_name": "fish", "publication_id": "pub-1",
                "figure_id": "fig-1", "source_url": "https://zfin.org/7301",
                "gene_url": "https://zfin.org/gene-1", "fish_url": "https://zfin.org/fish-1",
                "publication_url": "https://zfin.org/pub-1", "figure_url": "https://zfin.org/fig-1",
            })
        graph = evidence_graph(rows, {})
        record_nodes = [node for node in graph.nodes.values() if node["type"] == "evidence_record"]
        self.assertEqual(len(record_nodes), 2)
        self.assertTrue(any(node["identifier"].endswith(":10") for node in record_nodes))
        self.assertTrue(any(node["identifier"].endswith(":11") for node in record_nodes))

    def test_graph_edges_retain_report_provenance(self):
        row = {
            "record_id": "7301", "source_row": "10", "record_sha256": "hash",
            "evidence_text": "heart abnormal", "gene_id": "gene-1", "gene_symbol": "g1",
            "phenotype_keyword_id": "PATO:1", "phenotype_keyword_name": "abnormal",
            "anatomy_subterm_id": "ZFA:1", "anatomy_subterm_name": "heart",
            "fish_id": "fish-1", "fish_display_name": "fish", "publication_id": "pub-1",
            "figure_id": "fig-1", "source_url": "https://zfin.org/7301",
            "gene_url": "https://zfin.org/gene-1", "fish_url": "https://zfin.org/fish-1",
            "publication_url": "https://zfin.org/pub-1", "figure_url": "https://zfin.org/fig-1",
        }
        graph = evidence_graph([row], {"phenoGeneCleanData_fish.txt": "filehash"})
        edge = next(iter(graph.edges.values()))
        self.assertEqual(edge["provenance"]["source_sha256"], "filehash")
        self.assertEqual(edge["provenance"]["record_sha256"], "hash")


if __name__ == "__main__":
    unittest.main()
