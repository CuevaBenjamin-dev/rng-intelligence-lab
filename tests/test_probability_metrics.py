import math
import unittest

from src.probability_metrics import score_predictions, validate_probabilities


class ProbabilityMetricsTests(unittest.TestCase):
    def test_uniform_reference_exact_values_and_empty_bins(self):
        uniform = (1 / 36,) * 36
        summary = score_predictions((1, 2), (uniform, uniform))
        self.assertAlmostEqual(summary.log_loss, math.log(36))
        self.assertAlmostEqual(summary.brier, 35 / 36)
        self.assertEqual(summary.top1, 0.5)
        self.assertEqual(tuple(bin.count for bin in summary.calibration), (2, 0, 0, 0))
        self.assertIsNone(summary.calibration[1].accuracy)

    def test_known_one_hot_ties_and_zero_policy(self):
        one = (1.0,) + (0.0,) * 35
        self.assertEqual(score_predictions((1,), (one,)).log_loss, 0)
        self.assertEqual(score_predictions((2,), (one,)).log_loss, math.inf)
        self.assertEqual(score_predictions((2,), (one,)).brier, 2)
        tie = (0.5, 0.5) + (0.0,) * 34
        self.assertEqual(score_predictions((2,), (tie,)).top1, 0)
        self.assertEqual(score_predictions((1,), (tie,)).top1, 1)

    def test_invalid_probabilities_labels_and_lengths(self):
        valid = (1 / 36,) * 36
        for vector in (valid[:-1], (float("nan"),) + valid[1:],
                       (float("inf"),) + valid[1:], (-0.1,) + valid[1:],
                       (True,) + valid[1:], (0,) * 36):
            with self.assertRaises(ValueError):
                validate_probabilities(vector)
        for label in (True, 0, 37, 1.0):
            with self.assertRaises(ValueError):
                score_predictions((label,), (valid,))
        for labels, vectors in (((), ()), ((1,), ()), ((1, 2), (valid,))):
            with self.assertRaises(ValueError):
                score_predictions(labels, vectors)

    def test_rejects_component_over_one_and_huge_integer(self):
        for vector in ((1.00000000005,) + (0.0,) * 35,
                       (10 ** 1000,) + (0,) * 35):
            with self.assertRaises(ValueError):
                validate_probabilities(vector)

    def test_no_mutation(self):
        vector = [1 / 36] * 36
        predictions = [vector]
        labels = [1]
        score_predictions(labels, predictions)
        self.assertEqual(labels, [1])
        self.assertEqual(predictions, [[1 / 36] * 36])
