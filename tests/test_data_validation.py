import copy
import math
import unittest

from src.data_validation import validate_events


def event(**changes):
    base = {"event_id": "e1", "session_id": "s1", "sequence_number": 1,
            "result_at_utc": "2026-01-01T00:00:10+02:00", "result": 17,
            "source": "synthetic"}
    return {**base, **changes}


class DataValidationTests(unittest.TestCase):
    def test_valid_normalization_and_no_mutation(self):
        original = event(viewer_count=0, observed_at_utc="2026-01-01T00:00:01+02:00",
                         available_at_utc="2026-01-01T00:00:02+02:00",
                         selections_1_to_36=[0] * 36, elapsed_seconds=0.0)
        before = copy.deepcopy(original)
        report = validate_events([original])
        self.assertEqual((report.processed, report.valid_count, report.invalid_count), (1, 1, 0))
        self.assertEqual(original, before)
        self.assertEqual(report.valid_events[0]["result_at_utc"], "2025-12-31T22:00:10Z")
        self.assertIsNone(report.valid_events[0]["participant_count"])
        report.valid_events[0]["selections_1_to_36"][0] = 3
        self.assertEqual(original["selections_1_to_36"][0], 0)

    def test_strict_types_and_limits(self):
        for field, value in (("result", True), ("result", 0), ("result", 37),
                             ("sequence_number", False), ("viewer_count", True),
                             ("participant_count", -1), ("elapsed_seconds", math.nan),
                             ("elapsed_seconds", math.inf),
                             ("elapsed_seconds", -0.1),
                             ("selections_1_to_36", [0] * 35),
                             ("selections_1_to_36", [True] + [0] * 35),
                             ("selections_1_to_36", [0] * 35 + [-1])):
            with self.subTest(field=field, value=value):
                report = validate_events([event(**{field: value})])
                self.assertEqual(report.invalid_count, 1)

    def test_required_optional_and_synthetic_only(self):
        for candidate in (None, {"source": "synthetic"}, event(result_at_utc=None),
                          event(source="authorized_export"), event(extra="x"),
                          event(source_version="")):
            with self.subTest(candidate=candidate):
                self.assertEqual(validate_events([candidate]).invalid_count, 1)
        self.assertEqual(validate_events([event(previous_result=None)]).valid_count, 1)
        self.assertEqual(validate_events([event(elapsed_seconds=10 ** 400,
                                                observed_at_utc="2026-01-01T00:00:01+02:00",
                                                available_at_utc="2026-01-01T00:00:02+02:00")]).valid_count, 1)
        self.assertEqual(validate_events([{**event(), 4: "bad"}]).issues[0].code,
                         "INVALID_FIELD_NAME")
        self.assertRaises(ValueError, validate_events, "not a batch")

    def test_times_and_context(self):
        for candidate in (event(viewer_count=2),
                          event(result_at_utc="2026-01-01T00:00:10"),
                          event(result_at_utc="2026-02-30T00:00:10Z"),
                          event(observed_at_utc="2026-01-01T00:00:05Z"),
                          event(observed_at_utc="2026-01-01T00:00:07+02:00",
                                available_at_utc="2026-01-01T00:00:06+02:00"),
                          event(observed_at_utc="2026-01-01T00:00:05+02:00",
                                available_at_utc="2026-01-01T00:00:11+02:00")):
            with self.subTest(candidate=candidate):
                self.assertEqual(validate_events([candidate]).invalid_count, 1)

    def test_duplicate_conflict_order_sessions_and_simultaneous(self):
        first = event()
        same = copy.deepcopy(first)
        conflicting = event(result=18)
        report = validate_events([first, same, conflicting])
        self.assertEqual(report.invalid_indices, (0, 1, 2))
        self.assertIn("DUPLICATE_ID", [issue.code for issue in report.issues])
        self.assertIn("LABEL_CONFLICT", [issue.code for issue in report.issues])
        self.assertEqual(validate_events([first, same]).invalid_count, 2)
        typed_conflict = validate_events([event(result=1), event(result=True)])
        self.assertIn("LABEL_CONFLICT", [issue.code for issue in typed_conflict.issues])
        simultaneous = event(event_id="e2", sequence_number=2)
        self.assertEqual(validate_events([first, simultaneous]).valid_count, 2)
        self.assertEqual(validate_events([first, event(event_id="e2", sequence_number=0)]).invalid_count, 1)
        self.assertEqual(validate_events([first, event(event_id="e2", sequence_number=2,
                                                      result_at_utc="2025-12-31T21:59:00Z")]).invalid_count, 1)
        self.assertEqual(validate_events([first, event(session_id="s2")]).valid_count, 2)


if __name__ == "__main__":
    unittest.main()
