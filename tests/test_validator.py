import unittest
from pathlib import Path

from algorithms.scheduler import Scheduler
from main import round_robin
from utils.input_loader import load_instance
from utils.validator import Validator


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "instances" / "instance_a.json"
        patients, _ = load_instance(path)
        self.validator = Validator(patients)
        self.rows = Scheduler(patients).decode(round_robin(patients))

    def test_back_to_back_and_unordered_rows(self):
        self.assertEqual(self.rows[0]["end"], self.rows[2]["start"])
        checks = self.validator.validate_schedule(self.rows[::-1])
        self.assertFalse(any(checks.values()))

    def test_station_overlap(self):
        self.rows[2].update(start=4, end=10)
        errors = self.validator.validate_schedule(self.rows)["Station capacity"]
        self.assertIn("Triage", errors[0])

    def test_patient_order(self):
        self.rows[3].update(start=4, end=16)
        self.assertTrue(self.validator.validate_schedule(self.rows)["Patient order"])

    def test_duration(self):
        self.rows[0]["end"] -= 1
        self.assertTrue(self.validator.validate_schedule(self.rows)["Operation duration"])

    def test_missing_and_duplicate(self):
        self.rows[-1] = self.rows[0].copy()
        errors = self.validator.check_operation_completeness(self.rows)
        self.assertTrue(any("Missing" in error for error in errors))
        self.assertTrue(any("Duplicate" in error for error in errors))

    def test_bad_input(self):
        for change in [{"station": "Lab"}, {"patient": "P99"},
                       {"operation_index": -1}, {"end": None}, {"start": -1}]:
            with self.subTest(change=change):
                rows = [self.rows[0] | change] + self.rows[1:]
                self.assertTrue(any(self.validator.validate_schedule(rows).values()))

    def test_repeated_station_visits(self):
        path = Path(__file__).resolve().parents[1] / "instances" / "instance_b.json"
        patients, _ = load_instance(path)
        rows = Scheduler(patients).decode(round_robin(patients))
        validator = Validator(patients)
        self.assertFalse(any(validator.validate_schedule(rows).values()))
        visits = [v for v in rows if v["patient"] == "P4" and v["station"] == "Physician"]
        visits[1]["operation_index"] = visits[0]["operation_index"]
        self.assertTrue(validator.check_operation_completeness(rows))
