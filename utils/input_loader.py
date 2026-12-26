import json
from pathlib import Path

from models.operation import Operation
from models.patient import Patient
from models.station import Station


def load_instance(path: str | Path) -> tuple[dict[str, Patient], dict[str, Station]]:
    """Build patients in input order, sharing one Station per name."""
    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or not data:
        raise ValueError("An instance must contain at least one patient.")

    patients = {}
    stations = {}
    for patient_id, services in data.items():
        operations = []
        for service in services:
            name = service["station"].strip()
            if name not in stations:
                stations[name] = Station(name)
            operations.append(Operation(stations[name], service["duration"]))

        patient = Patient(patient_id, operations)
        if patient.patient_id in patients:
            raise ValueError(f"Duplicate patient ID: {patient.patient_id}")
        patients[patient.patient_id] = patient

    return patients, stations
