"""Run the standard genetic algorithm or trace a round-robin chromosome."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from algorithms.genetic_algorithm import GeneticAlgorithm
from algorithms.scheduler import Scheduler
from models.chromosome import Chromosome
from utils.input_loader import load_instance
from utils.validator import Validator
from utils.visualizer import Visualizer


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
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "results")
    parser.add_argument("--no-show", action="store_true", help="Save PNGs without opening charts")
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

    scheduler = Scheduler(patients)
    schedule = scheduler.decode(chromosome)
    lower_bound = scheduler.calculate_lower_bound()
    makespan = max(visit["end"] for visit in schedule)
    gap = makespan - lower_bound
    print(f"{len(patients)} patients, {len(stations)} stations, {len(chromosome.genes)} genes")
    if args.trace:
        print("Gene  Patient  Station        Start   End")
        for i, visit in enumerate(schedule):
            print(f"{i:4}  {visit['patient']:7}  {visit['station']:13} "
                  f"{visit['start']:5} {visit['end']:5}")

    results = Validator(patients).validate_schedule(schedule)
    print("\nSchedule validation")
    for check, errors in results.items():
        print(f"{check}: {'FAILED' if errors else 'PASSED'}")
        for error in errors:
            print(f"  - {error}")

    if gap < 0:
        print(f"Makespan {makespan} is below the lower bound of {lower_bound} minutes.")
    if any(results.values()) or gap < 0:
        print("Schedule status: INVALID")
        raise SystemExit(1)
    print("Schedule status: VALID")

    run_name = "trace" if args.trace else f"seed_{args.seed}"
    label = "Round-robin" if args.trace else f"Seed {args.seed}"
    visualizer = Visualizer(
        f"Instance {args.instance.upper()}   |   {label}",
        args.output / path.stem / run_name,
        interactive=not args.no_show,
    )
    visualizer.print_schedule(schedule)
    print(f"Lower bound: {lower_bound} minutes")
    print(f"Gap above lower bound: {gap} minutes ({gap / lower_bound:.2%})")
    print("Gantt chart:", visualizer.plot_gantt_chart(schedule))
    if not args.trace:
        print("Convergence plot:", visualizer.plot_convergence(ga.history))
    if visualizer.interactive:
        plt.show()


if __name__ == "__main__":
    main()
