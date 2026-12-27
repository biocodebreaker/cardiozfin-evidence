import json
import tempfile
import unittest
from pathlib import Path

from cardiozfin.snapshot import load_reports, sha256_file


class SnapshotConfigurationTests(unittest.TestCase):
    def test_report_configuration_is_complete_and_uses_zfin(self):
        config_path = Path(__file__).parents[1] / "config" / "zfin_reports.json"
        reports = load_reports(config_path)
        self.assertGreaterEqual(len(reports), 8)
        self.assertEqual(len({report["filename"] for report in reports}), len(reports))
        self.assertTrue(all(report["url"].startswith("https://zfin.org/") for report in reports))

    def test_sha256_file_is_stable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.txt"
            path.write_bytes(b"cardiozfin")
            self.assertEqual(
                sha256_file(path),
                "01257b563b1b2640b5323285132eb17a03baf9422f002b427db292b4a2a76fba",
            )


if __name__ == "__main__":
    unittest.main()
