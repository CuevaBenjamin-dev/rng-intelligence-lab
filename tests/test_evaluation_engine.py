import unittest
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from src.data_pipeline import run_pipeline
from src.evaluation_engine import evaluate_batch, evaluate_frozen, fit_and_select, run_scenario
from src.evaluation_simulation import (SCENARIOS, SimulationBatch, SimulationConfig,
                                       generate_batch, mechanism_probabilities)
from src.evaluation_split import split_pipeline
from src.experiment_e06 import main


class EvaluationEngineTests(unittest.TestCase):
    def test_generation_reproducibility_balance_timing_and_validity(self):
        for scenario in SCENARIOS:
            config = SimulationConfig(scenario, 30, 20, 12, 16)
            batch = generate_batch(config)
            self.assertEqual(batch, generate_batch(config))
            self.assertEqual(run_pipeline(batch.events).validation.valid_count, 20)
            for start, end in ((0, 12), (12, 16), (16, 20)):
                self.assertEqual(batch.groups[start:end].count("A"), (end - start) // 2)
            self.assertTrue(all(event["available_at_utc"] < event["result_at_utc"]
                                for event in batch.events))

    def test_mechanisms_and_parameters(self):
        self.assertEqual(mechanism_probabilities("uniform", "A", 0, 16), (1 / 36,) * 36)
        self.assertEqual(mechanism_probabilities("stationary_bias", "A", 0, 16)[0], 0.08)
        self.assertEqual(mechanism_probabilities("distribution_shift", "A", 16, 16)[1], 0.08)
        a = mechanism_probabilities("context_signal", "A", 0, 16)
        b = mechanism_probabilities("context_signal", "B", 0, 16)
        self.assertTrue(all(abs((x + y) / 2 - 1 / 36) < 1e-12 for x, y in zip(a, b)))
        for config in (SimulationConfig("bad", 1, 20, 12, 16),
                       SimulationConfig("uniform", True, 20, 12, 16),
                       SimulationConfig("uniform", 1, 19, 11, 15)):
            with self.assertRaises(ValueError):
                generate_batch(config)

    def test_test_labels_cannot_change_selection_or_fitted_parameters(self):
        batch = generate_batch(SimulationConfig("context_signal", 91, 40, 24, 32))
        split = split_pipeline(run_pipeline(batch.events), 24, 32, require_complete=True)
        frozen = fit_and_select(split, batch.groups)
        altered = deepcopy(batch.events)
        for event in altered[32:]:
            event["result"] = 1
        changed = split_pipeline(run_pipeline(altered), 24, 32, require_complete=True)
        self.assertEqual(frozen, fit_and_select(changed, batch.groups))
        self.assertEqual(frozen.fit_fingerprint, fit_and_select(changed, batch.groups).fit_fingerprint)
        before = deepcopy(frozen)
        self.assertNotEqual(evaluate_frozen(frozen, split, batch.groups).metrics["uniform"].top1,
                            evaluate_frozen(frozen, changed, batch.groups).metrics["uniform"].top1)
        self.assertEqual(frozen, before)

    def test_future_events_do_not_change_earlier_preparation(self):
        batch = generate_batch(SimulationConfig("uniform", 41, 20, 12, 16))
        changed = deepcopy(batch.events)
        changed[-1]["result"] = 36 if changed[-1]["result"] != 36 else 1
        original = split_pipeline(run_pipeline(batch.events), 12, 16)
        modified = split_pipeline(run_pipeline(changed), 12, 16)
        self.assertEqual(original.train, modified.train)
        self.assertEqual(original.validation, modified.validation)

    def test_invalid_interleaved_row_no_cut_shift_and_main_rejects(self):
        batch = generate_batch(SimulationConfig("uniform", 51, 20, 12, 16))
        original = deepcopy(batch.events)
        damaged = deepcopy(batch.events)
        damaged[14]["result"] = 0
        changed = SimulationBatch(tuple(damaged), batch.groups, batch.config)
        with self.assertRaises(ValueError):
            evaluate_batch(changed)
        split = split_pipeline(run_pipeline(changed.events), 12, 16)
        self.assertEqual(split.excluded, (0, 1, 0))
        self.assertEqual(tuple(row.index for row in split.test), tuple(range(16, 20)))
        self.assertEqual(batch.events, tuple(original))

    def test_future_duplicates_cannot_produce_partial_evaluation(self):
        batch = generate_batch(SimulationConfig("uniform", 51, 20, 12, 16))
        for field, value in (("event_id", batch.events[1]["event_id"]),
                             ("sequence_number", batch.events[1]["sequence_number"])):
            events = deepcopy(batch.events)
            events[18][field] = value
            changed = SimulationBatch(tuple(events), batch.groups, batch.config)
            split = split_pipeline(run_pipeline(changed.events), 12, 16)
            self.assertTrue(split.excluded[0] >= 1)
            self.assertTrue(split.excluded[2] >= 1)
            with self.assertRaises(ValueError):
                evaluate_batch(changed)
            with self.assertRaises((TypeError, ValueError)):
                evaluate_batch(changed, require_complete=False)

    def test_future_group_invalidates_batch_but_not_fit_inputs(self):
        batch = generate_batch(SimulationConfig("uniform", 52, 20, 12, 16))
        split = split_pipeline(run_pipeline(batch.events), 12, 16, require_complete=True)
        groups = list(batch.groups)
        groups[18] = "invalid"
        self.assertEqual(fit_and_select(split, batch.groups), fit_and_select(split, tuple(groups)))
        with self.assertRaises(ValueError):
            evaluate_batch(SimulationBatch(batch.events, tuple(groups), batch.config))

    def test_frozen_identity_rejects_other_run_and_modified_fit_data(self):
        batch = generate_batch(SimulationConfig("uniform", 53, 20, 12, 16, run_id=0))
        split = split_pipeline(run_pipeline(batch.events), 12, 16, require_complete=True)
        frozen = fit_and_select(split, batch.groups)
        other = generate_batch(SimulationConfig("uniform", 54, 20, 12, 16, run_id=1))
        other_split = split_pipeline(run_pipeline(other.events), 12, 16, require_complete=True)
        with self.assertRaises(ValueError):
            evaluate_frozen(frozen, other_split, other.groups)
        for index in (1, 13):
            events = deepcopy(batch.events)
            events[index]["result"] = events[index]["result"] % 36 + 1
            changed = split_pipeline(run_pipeline(events), 12, 16, require_complete=True)
            with self.assertRaises(ValueError):
                evaluate_frozen(frozen, changed, batch.groups)
        events = deepcopy(batch.events)
        events[1]["event_id"] = "synthetic-altered-training-id"
        changed = split_pipeline(run_pipeline(events), 12, 16, require_complete=True)
        with self.assertRaises(ValueError):
            evaluate_frozen(frozen, changed, batch.groups)
        groups = list(batch.groups)
        groups[1] = "B" if groups[1] == "A" else "A"
        with self.assertRaises(ValueError):
            evaluate_frozen(frozen, split, tuple(groups))

    def test_report_includes_calibration_for_each_reference(self):
        summary = run_scenario("uniform", runs=1, observations=20, seed=72)
        output = StringIO()
        with patch("src.experiment_e06.SCENARIOS", ("uniform",)), patch(
                "src.experiment_e06.run_scenario", return_value=summary), redirect_stdout(output):
            main()
        self.assertEqual(output.getvalue().count("calibración top1"), 16)
        self.assertIn("n=0", output.getvalue())

    def test_small_integration_paired_and_independent_seeds(self):
        first = run_scenario("uniform", runs=2, observations=20, seed=72)
        self.assertEqual(first, run_scenario("uniform", runs=2, observations=20, seed=72))
        self.assertNotEqual(first, run_scenario("uniform", runs=2, observations=20, seed=73))
        self.assertEqual(first.effective_test, 8)
        self.assertEqual(first.exclusions, (0, 0, 0))
        self.assertEqual(sum(first.selected_counts.values()), 2)
        for run in first.run_results:
            self.assertEqual(run.metrics["selected"].count, 4)
        for comparison in first.paired_log_loss.values():
            self.assertLessEqual(comparison.interval_95[0], comparison.mean)
            self.assertGreaterEqual(comparison.interval_95[1], comparison.mean)

    def test_invalid_scenario_runs_and_group_metadata(self):
        for scenario, runs, observations in (("bad", 1, 20), ("uniform", 0, 20),
                                             ("uniform", 1, 21)):
            with self.assertRaises(ValueError):
                run_scenario(scenario, runs=runs, observations=observations)
        batch = generate_batch(SimulationConfig("uniform", 5, 20, 12, 16))
        malformed = SimulationBatch(batch.events, batch.groups[:-1], batch.config)
        with self.assertRaises(ValueError):
            evaluate_batch(malformed)
        late = deepcopy(batch.events)
        late[0]["available_at_utc"] = late[0]["result_at_utc"]
        with self.assertRaises(ValueError):
            evaluate_batch(SimulationBatch(tuple(late), batch.groups, batch.config))
