import copy
import unittest

from src.data_pipeline import run_pipeline
from src.synthetic_events import GenerationConfig, generate_events, inject_defects


class DataPipelineTests(unittest.TestCase):
    def test_original_indices_and_masking(self):
        events = generate_events(GenerationConfig(7, ("a",), 4))
        wrong = events[2]["result"] % 36 + 1
        defective = inject_defects(events, {1: {"result": True}, 3: {"previous_result": wrong}})
        before = copy.deepcopy(defective)
        result = run_pipeline(defective)
        self.assertEqual(defective, before)
        self.assertEqual([row.index for row in result.rows], [0, 1, 2, 3])
        self.assertEqual(result.validation.invalid_indices, (1,))
        self.assertTrue(result.rows[1].quarantined)
        self.assertIsNone(result.rows[1].label)
        self.assertEqual(result.rows[2].eligibility[0].code, "PREVIOUS_RESULT_UNVERIFIED")
        self.assertIsNone(result.rows[2].candidate_before_result["previous_result"])
        self.assertEqual(result.rows[3].eligibility[0].code, "PREVIOUS_RESULT_CONFLICT")
        self.assertIsNone(result.rows[3].candidate_before_result["previous_result"])
        self.assertEqual(result.rows[3].original["previous_result"], wrong)
        self.assertNotIn("result", result.rows[3].candidate_before_result)
        self.assertNotIn("viewer_count", result.rows[3].candidate_before_result)

    def test_eligible_history_and_session_isolation(self):
        result = run_pipeline(generate_events(GenerationConfig(7, ("a", "b"), 2)))
        self.assertEqual([row.candidate_before_result["previous_result"] for row in result.rows],
                         [None, result.rows[0].label, None, result.rows[2].label])
        self.assertEqual([finding.index for finding in result.validation.eligibility], [1, 3])

    def test_empty_and_quarantined_positions(self):
        self.assertEqual(run_pipeline([]).rows, ())
        events = generate_events(GenerationConfig(7, ("a",), 3))
        defective = inject_defects(events, {1: {"sequence_number": 1}})
        result = run_pipeline(defective)
        self.assertEqual(result.validation.invalid_indices, (0, 1))
        self.assertEqual(result.rows[2].eligibility[0].code, "PREVIOUS_RESULT_UNVERIFIED")
