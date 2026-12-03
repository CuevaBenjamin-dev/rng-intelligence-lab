import unittest

from src.synthetic_references import fit_reference


class SyntheticReferencesTests(unittest.TestCase):
    def test_smoothing_absent_categories_and_groups(self):
        global_ref = fit_reference("global", (1, 1), ("A", "B"))
        self.assertEqual(global_ref.predict("A")[0], 3 / 38)
        self.assertEqual(global_ref.predict("B")[1], 1 / 38)
        conditional = fit_reference("conditional", (1,), ("A",))
        self.assertEqual(conditional.predict("A")[0], 2 / 37)
        self.assertEqual(conditional.predict("B"), (1 / 36,) * 36)
        self.assertEqual(fit_reference("uniform", (), ()).predict("A"), (1 / 36,) * 36)

    def test_invalid_inputs_and_no_mutation(self):
        labels, groups = [1, 2], ["A", "B"]
        fit_reference("conditional", labels, groups)
        self.assertEqual((labels, groups), ([1, 2], ["A", "B"]))
        for kind, values, conditions, smooth in (("other", labels, groups, 1),
                                                  ("global", [True], ["A"], 1),
                                                  ("global", labels, ["A"], 1),
                                                  ("global", labels, groups, 0),
                                                  ("global", labels, groups, float("nan"))):
            with self.assertRaises(ValueError):
                fit_reference(kind, values, conditions, smooth)
        with self.assertRaises(ValueError):
            fit_reference("global", labels, groups).predict("C")

    def test_huge_smoothing_is_rejected_cleanly(self):
        for smoothing in (10 ** 1000, 1e308):
            with self.assertRaises(ValueError):
                fit_reference("global", (1,), ("A",), smoothing)
        with self.assertRaises(ValueError):
            fit_reference("global", (1,) * 1_000, ("A",) * 1_000, 5e-324)
