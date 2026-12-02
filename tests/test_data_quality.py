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

    def test_session_marker_cannot_collide_with_invalid_identifiers(self):
        marker = "<sin sesión válida>"
        valid = generate_events(GenerationConfig(2, (marker,), 1))[0]
        blank = {**valid, "event_id": "blank", "session_id": ""}
        spaces = {**valid, "event_id": "spaces", "session_id": "   "}
        report = quality_report(run_pipeline([valid, blank, spaces]))
        self.assertEqual(report["sessions"][marker]["processed"], 1)
        self.assertEqual(report["rows_without_valid_session"]["processed"], 2)
        self.assertEqual(report["rows_without_valid_session"]["invalid"], 2)
        self.assertEqual(json.loads(json.dumps(report))["sessions"][marker]["valid"], 1)

    def test_original_presence_valid_coverage_and_eligibility_are_distinct(self):
        events = generate_events(GenerationConfig(3, ("a",), 3))
        events[1]["viewer_count"] = None
        events[2]["previous_result"] = events[1]["result"] % 36 + 1
        events[0]["result"] = True
        report = quality_report(run_pipeline(events))
        self.assertEqual(report["original_presence_by_optional_field"]["viewer_count"],
                         {"present": 2, "denominator": 3})
        self.assertEqual(report["valid_nonnull_by_optional_field"]["viewer_count"],
                         {"present": 1, "denominator": 2})
        self.assertEqual(report["previous_result_eligibility"],
                         {"eligible": 0, "denominator_valid_nonnull": 2})
        self.assertEqual(report["previous_result_excluded_by_eligibility"], 2)

    def test_interleaved_sessions_do_not_form_pairs(self):
        events = generate_events(GenerationConfig(2, ("a", "b"), 2))
        for event in events:
            event["result"] = 5
            event["previous_result"] = None
        grouped = quality_report(run_pipeline(events))
        interleaved = quality_report(run_pipeline([events[0], events[2], events[1], events[3]]))
        self.assertEqual(grouped["adjacent_valid_pair_count"], 2)
        self.assertEqual(interleaved["valid"], 4)
        self.assertEqual(interleaved["adjacent_valid_pair_count"], 0)
        self.assertEqual(interleaved["adjacent_repeat_count"], 0)
        self.assertEqual(interleaved["sessions"]["a"]["sequence_gaps"], 0)
