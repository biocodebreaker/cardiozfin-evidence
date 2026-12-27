import unittest

from cardiozfin.phenotype_benchmark import (
    evaluate_popularity,
    rarity_deciles,
    rarity_profile,
    stratified_gene_split,
)


class PhenotypeBenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.edges = [
            {"gene_id": "g1", "phenotype_label": "heart|small", "publication_id": "p1"},
            {"gene_id": "g1", "phenotype_label": "heart|abnormal", "publication_id": "p1"},
            {"gene_id": "g2", "phenotype_label": "heart|small", "publication_id": "p2"},
            {"gene_id": "g3", "phenotype_label": "heart|abnormal", "publication_id": "p3"},
            {"gene_id": "g4", "phenotype_label": "heart|abnormal", "publication_id": "p4"},
            {"gene_id": "g5", "phenotype_label": "heart|rare", "publication_id": "p5"},
            {"gene_id": "g6", "phenotype_label": "heart|rare", "publication_id": "p6"},
        ]

    def test_rarity_counts_distinct_genes(self):
        profile = rarity_profile(self.edges)
        self.assertEqual(profile["heart|small"]["n_genes"], 2)
        self.assertEqual(profile["heart|abnormal"]["n_records"], 3)

    def test_split_is_deterministic_and_complete(self):
        profile = rarity_profile(self.edges)
        assignments = stratified_gene_split(
            {gene: {edge["phenotype_label"] for edge in self.edges if edge["gene_id"] == gene}
             for gene in {edge["gene_id"] for edge in self.edges}},
            profile,
        )
        self.assertEqual(set(assignments), {f"g{index}" for index in range(1, 7)})
        self.assertEqual(assignments, stratified_gene_split(
            {gene: {edge["phenotype_label"] for edge in self.edges if edge["gene_id"] == gene}
             for gene in {edge["gene_id"] for edge in self.edges}},
            profile,
        ))

    def test_popularity_uses_training_genes_only(self):
        profile = rarity_profile(self.edges)
        profile.update({label: {**value, "rarity_decile": decile} for label, decile in rarity_deciles(profile).items() for value in [profile[label]]})
        assignments = {"g1": "train", "g2": "train", "g3": "dev", "g4": "test", "g5": "test", "g6": "test"}
        result = evaluate_popularity(self.edges, assignments, profile)
        self.assertTrue(result["metrics"]["train_label_support_is_train_only"])
        self.assertEqual(result["metrics"]["known_label_count"], 2)


if __name__ == "__main__":
    unittest.main()
