"""Trace one standard chromosome before running a genetic search."""

import argparse
from pathlib import Path

from algorithms.scheduler import Scheduler
from models.chromosome import Chromosome
from utils.input_loader import load_instance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", nargs="?", default="a", type=str.lower)
    args = parser.parse_args()
    path = Path(__file__).parent / "instances" / f"instance_{args.instance}.json"
    patients, stations = load_instance(path)

    # Take one visit per patient each round, skipping finished patients.
    genes = []
    rounds = max(len(patient.operations) for patient in patients.values())
    for index in range(rounds):
        for pid, patient in patients.items():
            if index < len(patient.operations):
                genes.append(pid)

    chromosome = Chromosome(genes)
    schedule = Scheduler(patients).decode(chromosome)
    print(f"{len(patients)} patients, {len(stations)} stations, {len(genes)} genes")
    print("Gene  Patient  Station        Start   End")
    for i, visit in enumerate(schedule):
        print(f"{i:4}  {visit['patient']:7}  {visit['station']:13} "
              f"{visit['start']:5} {visit['end']:5}")
    print(f"Makespan: {chromosome.fitness} minutes")


if __name__ == "__main__":
    main()
