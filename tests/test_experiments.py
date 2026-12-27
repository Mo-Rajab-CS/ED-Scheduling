import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

import experiments


class ExperimentTests(unittest.TestCase):
    def test_summary_uses_best_run_for_gap_and_first_seed_in_tie(self):
        rows = [
            {"instance": "A", "mutation_rate": 0.1, "population": 60, "seed": seed,
             "makespan": time, "lower_bound": 64, "first_best_generation": seed}
            for seed, time in enumerate([78, 72, 72])
        ]
        result = experiments.summarize(rows)
        self.assertEqual(result["mean_first_best_generation"], 1)
        self.assertEqual(result["best_seed"], 1)
        self.assertEqual(result["mean"], 74)
        self.assertEqual(result["gap_minutes"], 8)
        self.assertEqual(result["gap_percent"], 12.5)

    @patch.object(experiments, "GENERATIONS", 2)
    def test_paired_seeds_and_saved_results(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            summary, runs, history, curves = experiments.compare_instance("B", folder)
            self.assertEqual(len(summary), 5)
            self.assertEqual(len(runs), 25)
            self.assertEqual(len(history), 75)
            expected = {(0.01, 60), (0.2, 60), (0.8, 60), (0.2, 10), (0.2, 150)}
            self.assertEqual(set(curves), expected)
            for rate, size in expected:
                seeds = [run["seed"] for run in runs
                         if (run["mutation_rate"], run["population"]) == (rate, size)]
                self.assertEqual(seeds, list(experiments.SEEDS))
                self.assertEqual(len(curves[rate, size]), 3)
                path = folder / "instance_b" / f"mutation_{rate:.0%}_population_{size}"
                for name in ("gantt.png", "convergence.png", "schedule.csv"):
                    self.assertTrue((path / name).is_file())
            self.assertEqual(len({curves[r, 60][0] for r in experiments.MUTATION_RATES}), 1)

    def test_shared_baseline(self):
        groups = experiments.configurations()
        self.assertEqual(groups["mutation"], [(0.01, 60), (0.2, 60), (0.8, 60)])
        self.assertEqual(groups["population"], [(0.2, 10), (0.2, 60), (0.2, 150)])
