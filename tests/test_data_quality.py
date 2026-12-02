import json
import unittest

from src.data_pipeline import run_pipeline
from src.data_quality import quality_report
from src.synthetic_events import GenerationConfig, generate_events, inject_defects


class DataQualityTests(unittest.TestCase):
    def test_empty_report_and_json(self):
        report = quality_report(run_pipeline([]))
        self.assertEqual((report["processed"], report["valid"], report["invalid"]), (0, 0, 0))
        self.assertIsNone(report["validity_rate"])
        self.assertIsNone(report["adjacent_repeat_rate"])
        self.assertEqual(len(report["result_frequencies"]), 36)
        self.assertEqual(sum(report["result_frequencies"].values()), 0)
        self.assertEqual(json.loads(json.dumps(report))["rate_denominator"], 0)

    def test_counts_missing_and_denominators(self):
        events = generate_events(GenerationConfig(7, ("a", "b"), 3, missing_rate=0))
        defects = inject_defects(events, {1: {"result": True},
                                          4: {"sequence_number": 1, "event_id": events[3]["event_id"]}})
        report = quality_report(run_pipeline(defects))
        self.assertEqual(report["processed"], 6)
        self.assertEqual(report["valid"] + report["invalid"], 6)
        self.assertGreater(report["issue_count"], report["invalid"])
        self.assertEqual(sum(report["result_frequencies"].values()), report["valid"])
        self.assertEqual(report["result_frequency_denominator"], report["valid"])
        self.assertEqual(report["original_missing_by_optional_field"]["previous_result"], 2)
        self.assertGreater(report["previous_result_excluded_by_eligibility"], 0)
        self.assertEqual(report["sessions"]["a"]["processed"], 3)
        self.assertEqual(report["sessions"]["b"]["processed"], 3)
        self.assertEqual(json.loads(json.dumps(report))["processed"], 6)

    def test_repeats_only_adjacent_valid_same_session(self):
        events = generate_events(GenerationConfig(2, ("a", "b"), 3))
        for event in events:
            event["result"] = 5
            event["previous_result"] = None
        report = quality_report(run_pipeline(events))
        self.assertEqual((report["adjacent_valid_pair_count"], report["adjacent_repeat_count"]), (4, 4))
        defective = inject_defects(events, {1: {"result": True}})
        report = quality_report(run_pipeline(defective))
        self.assertEqual((report["adjacent_valid_pair_count"], report["adjacent_repeat_count"]), (2, 2))
        self.assertEqual(report["sequence_gaps"][0]["missing_positions"], 1)
