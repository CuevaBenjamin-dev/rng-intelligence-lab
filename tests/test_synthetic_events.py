import copy
import unittest

from src.data_validation import validate_events
from src.synthetic_events import GenerationConfig, generate_events, inject_defects


class SyntheticEventsTests(unittest.TestCase):
    def test_reproducible_valid_scenarios(self):
        for scenario in ("uniform", "biased", "dependent"):
            with self.subTest(scenario=scenario):
                config = GenerationConfig(12, ("a", "b"), 8, scenario)
                events = generate_events(config)
                self.assertEqual(events, generate_events(config))
                self.assertEqual(len(events), 16)
                self.assertEqual(validate_events(events).valid_count, 16)
                self.assertEqual(len({e["event_id"] for e in events}), 16)
                self.assertNotEqual(events, generate_events(GenerationConfig(13, ("a", "b"), 8, scenario)))

    def test_missing_and_empty(self):
        config = GenerationConfig(3, ("a", "b"), 3, missing_rate=1.0)
        events = generate_events(config)
        self.assertTrue(all(e["viewer_count"] is None and e["previous_result"] is None for e in events))
        self.assertEqual(validate_events(events).valid_count, 6)
        self.assertEqual(generate_events(GenerationConfig(3, (), 0)), [])

    def test_invalid_configuration_and_isolated_defect_injection(self):
        for config in (GenerationConfig(True, ("a",), 2), GenerationConfig(1, ("a", "a"), 2),
                       GenerationConfig(1, ("a",), -1), GenerationConfig(1, ("a",), 2, missing_rate=2)):
            with self.subTest(config=config):
                with self.assertRaises(ValueError):
                    generate_events(config)
        source = generate_events(GenerationConfig(1, ("a",), 2))
        before = copy.deepcopy(source)
        changed = inject_defects(source, {1: {"result": True}})
        self.assertEqual(source, before)
        self.assertEqual(validate_events(source).valid_count, 2)
        self.assertEqual(validate_events(changed).invalid_count, 1)
        with self.assertRaises(ValueError):
            inject_defects(source, {2: {"result": True}})
