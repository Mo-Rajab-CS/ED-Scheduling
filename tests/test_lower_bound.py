import unittest
from pathlib import Path

from algorithms.scheduler import Scheduler
from models.operation import Operation
from models.patient import Patient
from models.station import Station
from utils.input_loader import load_instance


class LowerBoundTests(unittest.TestCase):
    def test_assignment_instances(self):
        folder = Path(__file__).resolve().parents[1] / "instances"
        for case, expected in [("a", 64), ("b", 103), ("c", 272)]:
            with self.subTest(case=case):
                patients, _ = load_instance(folder / f"instance_{case}.json")
                self.assertEqual(Scheduler(patients).calculate_lower_bound(), expected)

    def test_repeat_visits_to_new_station(self):
        mri = Station("MRI")
        patients = {
            "P1": Patient("P1", [Operation(mri, 5), Operation(Station("Lab"), 2),
                                 Operation(mri, 4)]),
            "P2": Patient("P2", [Operation(mri, 6)]),
        }
        self.assertEqual(Scheduler(patients).calculate_lower_bound(), 15)
