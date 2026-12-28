from models.chromosome import Chromosome
from models.patient import Patient


class Scheduler:
    """Append each visit after the last scheduled visit at its station."""

    def __init__(self, patients: dict[str, Patient]):
        self.patients = patients

    def calculate_lower_bound(self) -> int:
        """Minimum time implied by patient order and single-server capacity."""
        longest_patient = 0
        station_loads = {}

        for patient in self.patients.values():
            total = patient.get_total_service_time()
            longest_patient = max(longest_patient, total)

            # Count every visit, including repeat visits to the same station.
            for operation in patient.operations:
                name = operation.station.name
                station_loads[name] = station_loads.get(name, 0) + operation.duration

        busiest_station = max(station_loads.values())
        return max(longest_patient, busiest_station)

    def decode(self, chromosome: Chromosome) -> list[dict]:
        chromosome.validate(self.patients)
        next_operation = {pid: 0 for pid in self.patients}

        # tracks when each patient finishes its current operation and can proceed to the next one
        patient_free = {pid: 0 for pid in self.patients}
        # tracks when each station finishes its current operation and becomes availabe to serve another patient
        station_free = {}
        schedule = []

        for pid in chromosome.genes:
            operation_index = next_operation[pid]
            operation = self.patients[pid].operations[operation_index]
            station = operation.station.name

            # the start is the max between when the patient is available and station is available
            # so the operation can start only when the patient is free and the station is free.
            start = max(patient_free[pid], station_free.get(station, 0))
            end = start + operation.duration
            schedule.append({
                "patient": pid, "operation_index": operation_index,
                "station": station, "start": start, "end": end,
            })

            patient_free[pid] = end
            station_free[station] = end
            next_operation[pid] += 1

        chromosome.fitness = max(patient_free.values())
        return schedule
