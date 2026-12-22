import datetime as dt
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("stats", Path(__file__).resolve().parents[1] / "scripts/visitor_stats.py")
stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stats)

class StatsTests(unittest.TestCase):
    def test_aggregate_counts_only(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "visitor-stats.json"
            with patch.object(stats, "count", side_effect=[18, 3]) as query:
                stats.export("test-token", target, dt.datetime(2026,12,18,12,tzinfo=stats.KST))
            self.assertEqual(query.call_args_list[0].args[1:], ("2026-12-18","2026-12-18"))
            result = json.loads(target.read_text())
            self.assertEqual((result["today"],result["total"]), (3,18))
            self.assertNotIn("test-token", target.read_text())
    def test_no_data_preserves_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "visitor-stats.json"
            target.write_text("prior")
            with patch.object(stats, "count", return_value=0):
                with self.assertRaises(ValueError):
                    stats.export("test-token", target)
            self.assertEqual(target.read_text(), "prior")
    def test_inconsistent_counts_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "visitor-stats.json"
            with patch.object(stats, "count", side_effect=[1,2]):
                with self.assertRaises(ValueError):
                    stats.export("test-token", target)
            self.assertFalse(target.exists())
