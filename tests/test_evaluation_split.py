import unittest
from copy import deepcopy

from src.data_pipeline import run_pipeline
from src.evaluation_simulation import SimulationConfig, generate_batch
from src.evaluation_split import split_pipeline


class EvaluationSplitTests(unittest.TestCase):
    def setUp(self):
        self.batch = generate_batch(SimulationConfig("uniform", 17, 12, 4, 8))

    def test_disjoint_original_indices(self):
        split = split_pipeline(run_pipeline(self.batch.events), 4, 8, require_complete=True)
        self.assertEqual((tuple(r.index for r in split.train), tuple(r.index for r in split.validation),
                          tuple(r.index for r in split.test)),
                         (tuple(range(4)), tuple(range(4, 8)), tuple(range(8, 12))))
        self.assertEqual(split.excluded, (0, 0, 0))

    def test_quarantine_does_not_move_cuts_or_mutate(self):
        events = deepcopy(self.batch.events)
        events[2]["result"] = 0
        events[6]["result"] = False
        before = deepcopy(events)
        split = split_pipeline(run_pipeline(events), 4, 8)
        self.assertEqual(split.boundaries, (4, 8, 12))
        self.assertEqual(split.effective, (3, 3, 4))
        self.assertEqual(split.excluded, (1, 1, 0))
        self.assertEqual(events, before)
        with self.assertRaises(ValueError):
            split_pipeline(run_pipeline(events), 4, 8, require_complete=True)

    def test_empty_small_and_multiple_sessions_rejected(self):
        with self.assertRaises(ValueError):
            split_pipeline(run_pipeline([]), 0, 0)
        for cuts in ((0, 8), (4, 4), (4, 12), (True, 8)):
            with self.assertRaises(ValueError):
                split_pipeline(run_pipeline(self.batch.events), *cuts)
        events = deepcopy(self.batch.events)
        events[8]["session_id"] = "another-session"
        with self.assertRaises(ValueError):
            split_pipeline(run_pipeline(events), 4, 8)
        events[8]["session_id"] = []
        with self.assertRaises(ValueError):
            split_pipeline(run_pipeline(events), 4, 8)
