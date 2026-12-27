"""Compare mutation rates and population sizes separately on the three standard scheduling instances."""

import csv
from pathlib import Path
from statistics import mean

from matplotlib.figure import Figure

from algorithms.genetic_algorithm import GeneticAlgorithm
from algorithms.scheduler import Scheduler
from utils.input_loader import load_instance
from utils.validator import Validator
from utils.visualizer import Visualizer


ROOT = Path(__file__).resolve().parent
SEEDS = (42, 43, 44, 45, 46)
MUTATION_RATES = (0.01, 0.20, 0.80)
POPULATION_SIZES = (10, 60, 150)
BASE_POPULATION = 60
BASE_MUTATION = 0.20
GENERATIONS = 100
CROSSOVER = 0.90


def save_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def configurations():
    # Reuse the baseline when it belongs to both comparisons.
    mutation = [(rate, BASE_POPULATION) for rate in MUTATION_RATES]
    population = [(BASE_MUTATION, size) for size in POPULATION_SIZES]
    return {"mutation": mutation, "population": population}


def run_once(patients, mutation_rate, population, seed):
    ga = GeneticAlgorithm(
        patients, population_size=population, generations=GENERATIONS,
        crossover_rate=CROSSOVER, mutation_rate=mutation_rate, seed=seed
    )
    best = ga.run()
    schedule = ga.scheduler.decode(best)
    checks = Validator(patients).validate_schedule(schedule)
    errors = [error for messages in checks.values() for error in messages]
    if errors:
        raise ValueError(f"Invalid schedule for seed {seed}: {errors}")

    makespan = max(visit["end"] for visit in schedule)
    if makespan != best.fitness or makespan != ga.history[-1]["best"]:
        raise ValueError(f"Fitness mismatch for seed {seed}")
    return makespan, schedule, ga.history


def summarize(runs):
    # Each row is one independent run of the same configuration.
    winner = min(runs, key=lambda row: row["makespan"])
    gap = winner["makespan"] - winner["lower_bound"]
    return {
        "instance": winner["instance"],
        "mutation_rate": winner["mutation_rate"],
        "population": winner["population"],
        "runs": len(runs),
        "best_seed": winner["seed"],
        "best": winner["makespan"],
        "mean": mean(row["makespan"] for row in runs),
        "mean_first_best_generation": mean(row["first_best_generation"] for row in runs),
        "lower_bound": winner["lower_bound"],
        "gap_minutes": gap,
        "gap_percent": round(100 * gap / winner["lower_bound"], 2),
    }


def compare_instance(case, output):
    patients, _ = load_instance(ROOT / "instances" / f"instance_{case.lower()}.json")
    bound = Scheduler(patients).calculate_lower_bound()
    summaries = []
    all_runs = []
    history_rows = []
    curves = {}

    groups = configurations()
    settings_to_run = dict.fromkeys(groups["mutation"] + groups["population"])
    for rate, population in settings_to_run:
        runs = []
        histories = []
        best_time = float("inf")
        for seed in SEEDS:
            makespan, schedule, history = run_once(patients, rate, population, seed)
            if makespan < bound:
                raise ValueError(f"Instance {case}, seed {seed}: makespan below bound")

            first_best = next(row["generation"] for row in history if row["best"] == makespan)
            settings = {"instance": case, "mutation_rate": rate, "population": population, "seed": seed}
            runs.append({
                **settings, "generations": GENERATIONS,
                "crossover_rate": CROSSOVER, "makespan": makespan,
                "lower_bound": bound, "first_best_generation": first_best, "valid": True,
            })
            histories.append(history)
            for row in history:
                history_rows.append({**settings, **row})

            # Keep the first seed in case of a tie.
            if makespan < best_time:
                best_time = makespan
                best_schedule = schedule
                best_history = history

        summary = summarize(runs)
        summaries.append(summary)
        all_runs.extend(runs)
        title = f"Instance {case} | Mutation {rate:.0%} | Population {population} | Seed {summary['best_seed']}"
        folder = output / f"instance_{case.lower()}" / f"mutation_{rate:.0%}_population_{population}"
        viz = Visualizer(title, folder)
        viz.plot_gantt_chart(best_schedule)
        viz.plot_convergence(best_history)
        ordered = sorted(best_schedule, key=lambda v: (v["station"], v["start"]))
        save_csv(folder / "schedule.csv", ordered)

        # Average the five best-so-far values at each generation.
        curves[rate, population] = [mean(row["best"] for row in generation)
                        for generation in zip(*histories)]
        print(f"{case}  mutation {rate:.0%}  population {population}  best {best_time}  "
              f"mean {summary['mean']:.2f}  LB {bound}  gap {summary['gap_percent']:.2f}%")

    return summaries, all_runs, history_rows, curves


def plot_comparison(curves, output, parameter, settings):
    figure = Figure(figsize=(13, 4.5), layout="constrained")
    axes = figure.subplots(1, len(curves), squeeze=False)[0]
    varying_rate = parameter == "mutation"
    for axis, (case, series) in zip(axes, curves.items()):
        for i, (rate, size) in enumerate(settings):
            label = f"{rate:.0%}" if varying_rate else str(size)
            axis.plot(series[rate, size], label=label, linewidth=1.7,
                      marker="os^"[i % 3], markevery=(3 * i, 10), markersize=5)
        axis.set_xlim(0, GENERATIONS)
        axis.spines[["top", "right"]].set_visible(False)
        axis.set_title(f"Instance {case}")
        axis.set_xlabel("Generation")
        axis.grid(axis="y", alpha=0.25)
        axis.legend(title=parameter.title(), loc="upper right", frameon=False)
    axes[0].set_ylabel("Mean best makespan (minutes)")
    fixed = f"population {BASE_POPULATION}" if varying_rate else f"mutation {BASE_MUTATION:.0%}"
    figure.suptitle(f"{parameter.title()} comparison | Fixed {fixed} | {len(SEEDS)} seeds")
    figure.savefig(output / f"{parameter}_comparison.png", dpi=160)


def main():
    output = ROOT / "results" / "experiments" / "three_settings"
    output.mkdir(parents=True, exist_ok=True)
    summaries, runs, histories = [], [], []
    curves = {}
    for case in "ABC":
        case_summary, case_runs, case_history, curves[case] = compare_instance(case, output)
        summaries.extend(case_summary)
        runs.extend(case_runs)
        histories.extend(case_history)

    save_csv(output / "summary.csv", summaries)
    save_csv(output / "runs.csv", runs)
    save_csv(output / "history.csv", histories)
    for parameter, settings in configurations().items():
        rows = [row for row in summaries
                if (row["mutation_rate"], row["population"]) in settings]
        rows.sort(key=lambda row: (row["instance"], row["population"], row["mutation_rate"]))
        save_csv(output / f"{parameter}_summary.csv", rows)
        plot_comparison(curves, output, parameter, settings)
    print(f"Validated {len(runs)} schedules. Results saved in {output}")


if __name__ == "__main__":
    main()
