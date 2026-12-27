import csv
import tempfile
import unittest
from pathlib import Path

from scripts.build_image_manifest import main


class ImageManifestTests(unittest.TestCase):
    def test_manifest_is_metadata_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            edges = root / "edges.tsv"
            edges.write_text(
                "fish_id\tgene_id\tpublication_id\nfish-1\tgene-1\tpub-1\n",
                encoding="utf-8",
            )
            fish_figures = root / "fish_figures.tsv"
            fish_figures.write_text("fish-1\tfig-1\n", encoding="utf-8")
            output = root / "manifest.tsv"
            import sys
            old_argv = sys.argv
            try:
                sys.argv = [
                    "build_image_manifest.py", "--edges", str(edges),
                    "--fish-figure", str(fish_figures), "--output", str(output),
                ]
                self.assertEqual(main(), 0)
            finally:
                sys.argv = old_argv
            with output.open(encoding="utf-8", newline="") as handle:
                row = next(csv.DictReader(handle, delimiter="\t"))
            self.assertEqual(row["rights_status"], "unverified")
            self.assertEqual(row["retrieval_status"], "not_downloaded")
            self.assertEqual(row["content_sha256"], "")


if __name__ == "__main__":
    unittest.main()
