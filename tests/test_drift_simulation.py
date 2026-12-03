import unittest

from src.data_pipeline import run_pipeline
from src.drift_simulation import DriftConfig, generate_drift_events, probabilities


class DriftSimulationTests(unittest.TestCase):
    def test_probabilities_and_stationary_controls(self):
        for scenario in ("uniform", "stationary_bias", "abrupt", "gradual", "dependent_stationary"):
            for position in (0, 3, 7):
                distribution = probabilities(scenario, position, 8)
                self.assertEqual(len(distribution), 36)
                self.assertAlmostEqual(sum(distribution), 1)
                self.assertTrue(all(0 <= value <= 1 for value in distribution))
        self.assertEqual(probabilities("uniform", 0, 8), probabilities("uniform", 7, 8))
        self.assertEqual(probabilities("stationary_bias", 0, 8),
                         probabilities("stationary_bias", 7, 8))
        self.assertEqual(probabilities("stationary_bias", 0, 8)[0], 0.08)
        self.assertEqual(probabilities("dependent_stationary", 0, 8),
                         probabilities("uniform", 0, 8))

    def test_predefined_abrupt_and_gradual_change(self):
        self.assertEqual(probabilities("abrupt", 0, 8), probabilities("abrupt", 3, 8))
        self.assertEqual(probabilities("abrupt", 4, 8), probabilities("abrupt", 7, 8))
        self.assertLess(probabilities("abrupt", 3, 8)[0], probabilities("abrupt", 4, 8)[0])
        gradual = [probabilities("gradual", position, 8)[0] for position in range(8)]
        self.assertEqual(gradual, sorted(gradual))
        self.assertAlmostEqual((gradual[0] + gradual[-1]) / 2, 1 / 36)

    def test_population_window_effects_match_protocol(self):
        for scenario, expected in (("abrupt", 0.15), ("gradual", 0.25 * 1800 / 3599)):
            windows = []
            for start in (0, 1800):
                windows.append([sum(probabilities(scenario, position, 3600)[category]
                                    for position in range(start, start + 1800)) / 1800
                                for category in range(36)])
            variation = 0.5 * sum(abs(a - b) for a, b in zip(*windows))
            self.assertAlmostEqual(variation, expected)

    def test_generation_reproducibility_validity_and_separate_sessions(self):
        for scenario in ("uniform", "stationary_bias", "abrupt", "gradual", "dependent_stationary"):
            config = DriftConfig(scenario, 42, 72, 3)
            events = generate_drift_events(config)
            self.assertEqual(events, generate_drift_events(config))
            self.assertNotEqual(events, generate_drift_events(DriftConfig(scenario, 43, 72, 3)))
            self.assertEqual(len({event["event_id"] for event in events}), 72)
            self.assertEqual([event["sequence_number"] for event in events], list(range(1, 73)))
            self.assertEqual(run_pipeline(events).validation.valid_count, 72)
            self.assertTrue(all(1 <= event["result"] <= 36 for event in events))
            other_run = generate_drift_events(DriftConfig(scenario, 42, 72, 4))
            self.assertNotEqual(events[0]["session_id"], other_run[0]["session_id"])
            self.assertNotEqual(events[0]["event_id"], other_run[0]["event_id"])

    def test_invalid_parameters(self):
        for config in (DriftConfig("unknown", 1, 4), DriftConfig("uniform", True, 4),
                       DriftConfig("uniform", 1, 0), DriftConfig("uniform", 1, 3),
                       DriftConfig("uniform", 1, 4, -1)):
            with self.subTest(config=config), self.assertRaises(ValueError):
                generate_drift_events(config)
        for args in (("unknown", 0, 4), ("uniform", True, 4),
                     ("uniform", 4, 4), ("gradual", 0, 3)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                probabilities(*args)


if __name__ == "__main__":
    unittest.main()
