"""Run the standard genetic algorithm or trace a round-robin chromosome."""

import argparse
from pathlib import Path

from algorithms.genetic_algorithm import GeneticAlgorithm
from algorithms.scheduler import Scheduler
from models.chromosome import Chromosome
from utils.input_loader import load_instance


def round_robin(patients):
    genes = []
    rounds = max(len(patient.operations) for patient in patients.values())
    for index in range(rounds):
        for pid, patient in patients.items():
            if index < len(patient.operations):
                genes.append(pid)
    return Chromosome(genes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", nargs="?", default="a", type=str.lower)
    parser.add_argument("--trace", action="store_true", help="Skip GA and trace round-robin")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--population", type=int, default=60)
    parser.add_argument("--generations", type=int, default=100)
    parser.add_argument("--crossover", type=float, default=0.9)
    parser.add_argument("--mutation", type=float, default=0.2)
    args = parser.parse_args()
    path = Path(__file__).parent / "instances" / f"instance_{args.instance}.json"
    patients, stations = load_instance(path)

    if args.trace:
        chromosome = round_robin(patients)
    else:
        ga = GeneticAlgorithm(patients, population_size=args.population,
                              generations=args.generations, seed=args.seed,
                              crossover_rate=args.crossover, mutation_rate=args.mutation)
        chromosome = ga.run()
        print(f"Seed: {args.seed} | Generations: {args.generations}")
        print(f"Initial population best: {ga.history[0]['best']} minutes")
        print(f"Final population average: {ga.history[-1]['average']:.2f} minutes")

    schedule = Scheduler(patients).decode(chromosome)
    print(f"{len(patients)} patients, {len(stations)} stations, {len(chromosome.genes)} genes")
    print("Gene  Patient  Station        Start   End")
    for i, visit in enumerate(schedule):
        print(f"{i:4}  {visit['patient']:7}  {visit['station']:13} "
              f"{visit['start']:5} {visit['end']:5}")
    print(f"Makespan: {chromosome.fitness} minutes")


if __name__ == "__main__":
    main()
