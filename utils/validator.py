from collections import defaultdict

from models.patient import Patient


class Validator:
    """Check a standard single-server schedule against the input patients."""

    def __init__(self, patients: dict[str, Patient]):
        self.required = {}
        for patient_id, patient in patients.items():
            for index, operation in enumerate(patient.operations):
                self.required[patient_id, index] = operation

    def check_station_capacity(self, schedule: list[dict]) -> list[str]:
        errors = []
        by_station = defaultdict(list)
        for visit in schedule:
            by_station[visit["station"]].append(visit)

        for station, visits in by_station.items():
            visits.sort(key=lambda visit: visit["start"])
            previous = None
            for visit in visits:
                if previous and visit["start"] < previous["end"]:
                    errors.append(
                        f"{station}: {previous['patient']} and {visit['patient']} "
                        f"overlap at minute {visit['start']}."
                    )
                # Keep the latest end time even if one visit contains another.
                if previous is None or visit["end"] > previous["end"]:
                    previous = visit
        return errors

    def check_patient_order(self, schedule: list[dict]) -> list[str]:
        errors = []
        by_patient = defaultdict(list)
        for visit in schedule:
            by_patient[visit["patient"]].append(visit)

        for patient_id, visits in by_patient.items():
            visits.sort(key=lambda visit: visit["operation_index"])
            for previous, current in zip(visits, visits[1:]):
                if current["start"] < previous["end"]:
                    errors.append(
                        f"{patient_id}: operation {current['operation_index'] + 1} "
                        f"starts at {current['start']} before operation "
                        f"{previous['operation_index'] + 1} ends at {previous['end']}."
                    )
        return errors

    def check_operation_duration(self, schedule: list[dict]) -> list[str]:
        errors = []
        for visit in schedule:
            pid, index = visit["patient"], visit["operation_index"]
            operation = self.required.get((pid, index))
            duration = visit["end"] - visit["start"]
            if visit["start"] < 0 or duration <= 0:
                errors.append(f"{pid} operation {index + 1}: invalid time interval.")
            elif operation and duration != operation.duration:
                errors.append(
                    f"{pid} operation {index + 1}: expected {operation.duration} "
                    f"minutes, got {duration}."
                )
        return errors

    def check_operation_completeness(self, schedule: list[dict]) -> list[str]:
        errors = []
        seen = set()
        for visit in schedule:
            pid, index = visit["patient"], visit["operation_index"]
            key = (pid, index)
            label = f"{pid} operation {index + 1}"
            if key not in self.required:
                errors.append(f"Unknown {label}.")
                continue
            if key in seen:
                errors.append(f"Duplicate {label}.")
            seen.add(key)
            expected = self.required[key].station.name
            if visit["station"] != expected:
                errors.append(f"{label}: expected {expected}, got {visit['station']}.")

        for pid, index in self.required:
            if (pid, index) not in seen:
                errors.append(f"Missing {pid} operation {index + 1}.")
        return errors

    def validate_schedule(self, schedule: list[dict]) -> dict[str, list[str]]:
        """Return errors grouped by check. Empty lists indicate success."""
        rows = []
        malformed = []
        fields = {"patient": str, "operation_index": int, "station": str,
                  "start": int, "end": int}
        for number, visit in enumerate(schedule, start=1):
            if not isinstance(visit, dict) or any(
                type(visit.get(field)) is not kind for field, kind in fields.items()
            ):
                malformed.append(f"Row {number}: missing or incorrectly typed fields.")
            else:
                rows.append(visit)

        return {
            "Station capacity": self.check_station_capacity(rows),
            "Patient order": self.check_patient_order(rows),
            "Operation duration": self.check_operation_duration(rows),
            "Operation completeness": malformed + self.check_operation_completeness(rows),
        }
