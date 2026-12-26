from collections import Counter

from .patient import Patient


class Chromosome:
    """Each occurrence of a patient ID represents that patient's next visit."""

    def __init__(self, genes: list[str]):
        self.genes = genes.copy()
        self.fitness: int | None = None

    def validate(self, patients: dict[str, Patient]) -> None:
        required = {pid: len(p.operations) for pid, p in patients.items()}
        if Counter(self.genes) != required:
            raise ValueError("Each patient needs one gene per operation.")
