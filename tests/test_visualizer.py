import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt

from utils.visualizer import Visualizer


class VisualizerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "new"
        self.visits = [
            {"patient": "P1", "station": "Lab", "start": 9, "end": 12},
            {"patient": "P2", "station": "New", "start": 0, "end": 2},
            {"patient": "P2", "station": "Lab", "start": 2, "end": 9},
        ]
        self.history = [{"generation": 0, "average": 15, "best": 12}]

    def test_sorted_output_and_new_station(self):
        viz = Visualizer("Test", self.folder)
        grouped = viz.group_by_station(self.visits)
        self.assertEqual(list(grouped), ["Lab", "New"])
        self.assertEqual(grouped["Lab"], [self.visits[2], self.visits[0]])
        output = StringIO()
        with redirect_stdout(output):
            viz.print_schedule(self.visits)
        self.assertIn("Makespan: 12 minutes", output.getvalue())
        self.assertEqual(self.visits[0]["start"], 9)

    def test_save_only(self):
        viz = Visualizer("Test", self.folder)
        before = plt.get_fignums()
        for path in (viz.plot_gantt_chart(self.visits), viz.plot_convergence(self.history)):
            self.assertTrue(path.read_bytes().startswith(b"\x89PNG"))
        self.assertEqual(before, plt.get_fignums())

    def test_interactive_figures(self):
        viz = Visualizer("Test", self.folder, interactive=True)
        before = set(plt.get_fignums())
        try:
            self.assertTrue(viz.plot_gantt_chart(self.visits).exists())
            self.assertTrue(viz.plot_convergence(self.history).exists())
            self.assertEqual(len(set(plt.get_fignums()) - before), 2)
        finally:
            for number in set(plt.get_fignums()) - before:
                plt.close(number)
