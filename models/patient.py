from .operation import Operation


class Patient:
    """A patient with an ordered sequence of services and a triage priority."""

    def __init__(self, patient_id: str, operations: list[Operation], priority: int = 3):
        if not isinstance(patient_id, str) or not patient_id.strip():
            raise ValueError("Patient ID must be a non-empty string.")
        if not isinstance(operations, list):
            raise TypeError("Operations must be a list.")
        if not operations:
            raise ValueError("A patient must have at least one operation.")
        for operation in operations:
            if not isinstance(operation, Operation):
                raise TypeError("Each service must be an Operation object.")
        if type(priority) is not int or not 1 <= priority <= 5:
            raise ValueError("Priority must be an integer from 1 to 5.")

        self.patient_id = patient_id.strip()
        self.operations = operations.copy()
        self.priority = priority

    def get_total_service_time(self) -> int:
        """Return total service minutes, excluding waiting time."""
        return sum(operation.duration for operation in self.operations)

    def get_weight(self) -> int:
        """Give the most urgent patients (priority 1) the highest weight."""
        return 6 - self.priority
