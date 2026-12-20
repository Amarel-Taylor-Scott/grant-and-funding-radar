"""Unit tests for grant-and-funding-radar."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from grant_funding_radar.engine import export_sqlite_and_csv, score_programs


class TestGrantFundingRadar(unittest.TestCase):
    def test_ev_per_hour_and_non_dilutive_weighting(self) -> None:
        grid = json.loads(Path("config/default_radar_grid.json").read_text(encoding="utf-8"))
        ranked = score_programs(grid["sample_programs"], grid["parameters"])
        self.assertEqual(len(ranked), 3)
        self.assertGreaterEqual(ranked[0]["priority_score"], ranked[1]["priority_score"])
        self.assertGreater(ranked[0]["ev_per_hour_usd"], 0.0)

    def test_sqlite_and_csv_export(self) -> None:
        grid = json.loads(Path("config/default_radar_grid.json").read_text(encoding="utf-8"))
        ranked = score_programs(grid["sample_programs"], grid["parameters"])
        with tempfile.TemporaryDirectory() as td:
            db_p = Path(td) / "radar.sqlite"
            csv_p = Path(td) / "radar.csv"
            export_sqlite_and_csv(ranked, db_p, csv_p)
            self.assertTrue(db_p.is_file())
            self.assertTrue(csv_p.is_file())
            self.assertIn("P01_non_dilutive_sbir", csv_p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
