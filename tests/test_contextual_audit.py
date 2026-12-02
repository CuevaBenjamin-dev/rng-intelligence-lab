import copy
import random
import unittest

from src.contextual_audit import (contingency, context_group, cramers_v, pearson_statistic,
                                  permutation_test, permuted_table, prepare_sample)
from src.contextual_simulation import ContextConfig, generate_contextual_events
from src.data_pipeline import run_pipeline


class ContextualAuditTests(unittest.TestCase):
    def test_known_table_statistic_and_effect(self):
        table = contingency([0] * 10 + [1] * 10, [1] * 10 + [2] * 10)
        self.assertEqual(table[0][:3], (10, 0, 0))
        self.assertEqual(table[1][:3], (0, 10, 0))
        self.assertEqual(pearson_statistic(table), 20)
        self.assertEqual(cramers_v(table), 1)
        self.assertEqual(sum(table[0][2:]) + sum(table[1][2:]), 0)

    def test_permutations_preserve_both_margins(self):
        groups, results = [0, 0, 1, 1], [1, 2, 2, 3]
        original = contingency(groups, results)
        for _ in range(12):
            shuffled = permuted_table(groups, results, random.Random(_))
            self.assertEqual([sum(row) for row in shuffled], [2, 2])
            self.assertEqual([sum(shuffled[group][j] for group in (0, 1)) for j in range(36)],
                             [sum(original[group][j] for group in (0, 1)) for j in range(36)])

    def test_monte_carlo_ties_and_nonzero_p(self):
        groups, results = [0, 0, 1, 1], [1, 1, 1, 1]
        before = copy.deepcopy((groups, results))
        result = permutation_test(groups, results, 7, 19)
        self.assertEqual((groups, results), before)
        self.assertEqual(result.extreme_permutations, 19)
        self.assertEqual(result.p_value, 1)
        self.assertEqual(result.statistic, 0)
        separated = permutation_test([0] * 10 + [1] * 10, [1] * 10 + [2] * 10, 4, 19)
        self.assertGreaterEqual(separated.p_value, 1 / 20)

    def test_invalid_inputs_and_empty_group(self):
        for groups, results in (([], []), ([0], [1, 2]), ([0, 0], [1, 2]),
                                ([0, True], [1, 2]), ([0, 1], [1, 37]),
                                ([0, 1], [1, None])):
            with self.subTest(groups=groups, results=results), self.assertRaises(ValueError):
                contingency(groups, results)
        with self.assertRaises(ValueError):
            pearson_statistic([[0] * 36, [0] * 36])
        with self.assertRaises(ValueError):
            permutation_test([0, 1], [1, 2], 1, 0)
        with self.assertRaises(ValueError):
            permutation_test([0, 1], [1, 2], True)
        self.assertIsNone(context_group({"selections_1_to_36": [0] * 36}, "E04"))
        self.assertIsNone(context_group({"selections_1_to_36": None}, "E04"))

    def test_pipeline_exclusions_indices_and_no_mutation(self):
        events = generate_contextual_events(ContextConfig("E03", "negative", 8, 6))
        events[1]["result"] = True
        events[3]["viewer_count"] = None
        original = copy.deepcopy(events)
        pipeline = run_pipeline(events)
        sample = prepare_sample(pipeline, "E03")
        self.assertEqual(events, original)
        self.assertEqual(sample.indices, (0, 2, 4, 5))
        self.assertEqual(sample.excluded, 2)
        self.assertEqual(sample.results, tuple(events[index]["result"] for index in sample.indices))
        self.assertTrue(all("viewer_count" not in row.candidate_before_result for row in pipeline.rows))
        self.assertTrue(all("result" not in row.candidate_before_result for row in pipeline.rows))

    def test_aggregate_missing_and_invalid_rows_are_excluded(self):
        events = generate_contextual_events(ContextConfig("E04", "negative", 9, 6))
        events[1]["selections_1_to_36"] = None
        events[3]["selections_1_to_36"] = [1] * 35
        sample = prepare_sample(run_pipeline(events), "E04")
        self.assertEqual(sample.indices, (0, 2, 4, 5))
        self.assertEqual(sample.excluded, 2)

    def test_context_classification_does_not_read_result(self):
        event = {"viewer_count": 12, "result": 1}
        self.assertEqual(context_group(event, "E03"), 0)
        event["result"] = 36
        self.assertEqual(context_group(event, "E03"), 0)
        event["viewer_count"] = 12.0
        self.assertIsNone(context_group(event, "E03"))


if __name__ == "__main__":
    unittest.main()
