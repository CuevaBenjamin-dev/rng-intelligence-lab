import copy
import random
import unittest
from unittest.mock import patch

from src.contextual_audit import permuted_table
from src.data_pipeline import run_pipeline
from src.drift_audit import audit_windows, prepare_windows, total_variation
from src.drift_simulation import DriftConfig, generate_drift_events
from src.experiment_e05 import run_scenario


class DriftAuditTests(unittest.TestCase):
    def test_known_table_and_total_variation(self):
        left = [10] + [0] * 35
        right = [0, 10] + [0] * 34
        self.assertEqual(total_variation((left, right)), 1)
        same = [3, 7] + [0] * 34
        self.assertEqual(total_variation((same, same)), 0)
        with self.assertRaises(ValueError):
            total_variation(([0] * 36, [0] * 36))

    def test_fixed_original_cut_exclusions_no_mutation(self):
        events = generate_drift_events(DriftConfig("uniform", 5, 6))
        events[1]["result"] = None
        before = copy.deepcopy(events)
        sample = prepare_windows(run_pipeline(events), 3)
        self.assertEqual(events, before)
        self.assertEqual(sample.cutoff, 3)
        self.assertEqual(sample.indices, ((0, 2), (3, 4, 5)))
        self.assertEqual(sample.effective, (2, 3))
        self.assertEqual(sample.excluded, (1, 0))
        self.assertEqual(sample.original_total, 6)
        with self.assertRaises(ValueError):
            audit_windows(sample, calibration="iid", seed=4, permutations=19)

    def test_empty_windows_and_session_isolation(self):
        events = generate_drift_events(DriftConfig("uniform", 5, 4))
        with self.assertRaises(ValueError):
            prepare_windows(run_pipeline(events), 0)
        with self.assertRaises(ValueError):
            prepare_windows(run_pipeline(events), 4)
        events[0]["result"] = True
        events[1]["result"] = True
        sample = prepare_windows(run_pipeline(events), 2)
        with self.assertRaises(ValueError):
            audit_windows(sample)
        events = generate_drift_events(DriftConfig("uniform", 5, 4))
        events[2]["session_id"] = "another"
        with self.assertRaises(ValueError):
            prepare_windows(run_pipeline(events), 2)

    def test_single_observed_category_convention_and_ties(self):
        events = generate_drift_events(DriftConfig("uniform", 7, 4))
        for event in events:
            event["result"] = 1
        sample = prepare_windows(run_pipeline(events), 2)
        result = audit_windows(sample, calibration="iid", seed=8, permutations=19)
        self.assertEqual(result.statistic, 0)
        self.assertEqual(result.p_value, 1)
        self.assertIsNone(result.cramers_v)
        self.assertEqual(result.total_variation, 0)
        self.assertEqual(result.extreme_permutations, 19)

    def test_descriptive_dependency_has_no_inference(self):
        events = generate_drift_events(DriftConfig("dependent_stationary", 8, 72))
        sample = prepare_windows(run_pipeline(events), 36)
        result = audit_windows(sample)
        self.assertIsNone(result.p_value)
        self.assertIsNone(result.rejects)
        self.assertIsNone(result.permutations)
        with self.assertRaises(ValueError):
            audit_windows(sample, calibration="iid")
        with self.assertRaises(ValueError):
            audit_windows(sample, calibration="unknown", seed=7)

    def test_permutation_margins_and_nonzero_p(self):
        groups = [0, 0, 1, 1]
        values = [1, 2, 2, 3]
        shuffled = permuted_table(groups, values, random.Random(4))
        self.assertEqual([sum(row) for row in shuffled], [2, 2])
        self.assertEqual([sum(shuffled[group][i] for group in (0, 1)) for i in range(36)],
                         [1, 2, 1] + [0] * 33)
        events = generate_drift_events(DriftConfig("uniform", 8, 20))
        result = audit_windows(prepare_windows(run_pipeline(events), 10),
                               calibration="iid", seed=2, permutations=19)
        self.assertGreaterEqual(result.p_value, 1 / 20)
        self.assertLessEqual(result.p_value, 1)

    def test_small_scenario_reproducibility_and_nonconforming_rejection(self):
        first = run_scenario("uniform", runs=2, observations=72, permutations=19, seed=5)
        self.assertEqual(first, run_scenario("uniform", runs=2, observations=72,
                                             permutations=19, seed=5))
        self.assertEqual([sum(row) for row in first.frequencies_by_window], [72, 72])
        self.assertEqual(first.excluded, (0, 0))
        dependent = run_scenario("dependent_stationary", runs=2, observations=72,
                                 permutations=19, seed=5)
        self.assertIsNone(dependent.rejections)
        self.assertTrue(all(metric.p_value is None for metric in dependent.run_metrics))
        original = generate_drift_events(DriftConfig("uniform", 5, 72))
        original[2]["result"] = True
        with patch("src.experiment_e05.generate_drift_events", return_value=original):
            with self.assertRaises(RuntimeError):
                run_scenario("uniform", runs=1, observations=72, permutations=19, seed=5)
        for kwargs in ({"runs": 0}, {"observations": 3}, {"permutations": True}, {"seed": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                run_scenario("uniform", **kwargs)


if __name__ == "__main__":
    unittest.main()
