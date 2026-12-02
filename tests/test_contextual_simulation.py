import copy
import unittest

from src.contextual_audit import context_group, prepare_sample
from src.contextual_experiment import run_scenario
from src.contextual_simulation import ContextConfig, _probabilities, generate_contextual_events
from src.data_pipeline import run_pipeline


class ContextualSimulationTests(unittest.TestCase):
    def test_reproducibility_balance_and_validity(self):
        for experiment in ("E03", "E04"):
            with self.subTest(experiment=experiment):
                config = ContextConfig(experiment, "positive", 17, 72)
                events = generate_contextual_events(config)
                self.assertEqual(events, generate_contextual_events(config))
                self.assertNotEqual(events, generate_contextual_events(ContextConfig(experiment, "positive", 18, 72)))
                self.assertEqual(len({event["event_id"] for event in events}), 72)
                self.assertEqual([context_group(event, experiment) for event in events].count(0), 36)
                self.assertEqual([context_group(event, experiment) for event in events].count(1), 36)
                self.assertEqual(run_pipeline(events).validation.valid_count, 72)
                sample = prepare_sample(run_pipeline(events), experiment)
                self.assertEqual(sample.excluded, 0)
                self.assertTrue(all(event["observed_at_utc"] < event["available_at_utc"] < event["result_at_utc"]
                                    for event in events))

    def test_conditional_probabilities_and_uniform_marginal(self):
        for experiment in ("E03", "E04"):
            low, high = _probabilities(experiment, 0), _probabilities(experiment, 1)
            self.assertAlmostEqual(sum(low), 1)
            self.assertAlmostEqual(sum(high), 1)
            self.assertTrue(all(abs((a + b) / 2 - 1 / 36) < 1e-12 for a, b in zip(low, high)))
            self.assertNotEqual(low, high)

    def test_invalid_configuration_and_no_shared_mutable_context(self):
        for config in (ContextConfig("E05", "positive", 1, 2), ContextConfig("E04", "marginal_bias", 1, 2),
                       ContextConfig("E03", "negative", True, 2), ContextConfig("E03", "negative", 1, 3),
                       ContextConfig("E03", "negative", 1, 0)):
            with self.subTest(config=config), self.assertRaises(ValueError):
                generate_contextual_events(config)
        events = generate_contextual_events(ContextConfig("E04", "negative", 7, 4))
        before = copy.deepcopy(events[1]["selections_1_to_36"])
        events[0]["selections_1_to_36"][0] = 100
        self.assertEqual(events[1]["selections_1_to_36"], before)

    def test_small_integration_is_reproducible(self):
        first = run_scenario("E03", "negative", runs=2, observations=72, permutations=19, seed=5)
        self.assertEqual(first, run_scenario("E03", "negative", runs=2, observations=72,
                                             permutations=19, seed=5))
        self.assertEqual([sum(row) for row in first.frequencies_by_group], [72, 72])
        self.assertEqual(first.excluded, 0)


if __name__ == "__main__":
    unittest.main()
