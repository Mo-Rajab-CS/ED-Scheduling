import unittest
from pathlib import Path

from algorithms.genetic_algorithm import GeneticAlgorithm
from algorithms.scheduler import Scheduler
from utils.input_loader import load_instance
from models.chromosome import Chromosome


def load_patients(case):
    path = Path(__file__).resolve().parents[1] / "instances" / f"instance_{case}.json"
    patients, _ = load_instance(path)
    return patients


class GeneticAlgorithmTests(unittest.TestCase):
    def test_operators_preserve_counts_and_parents(self):
        patients = load_patients("b")
        ga = GeneticAlgorithm(patients, crossover_rate=1, mutation_rate=1)
        ga.initialize_population()
        first, second = ga.population[:2]
        before = (first.genes.copy(), second.genes.copy())
        for _ in range(100):
            child = ga.crossover(first, second)
            child.validate(patients)
            ga.mutation(child)
            child.validate(patients)
        self.assertEqual(before, (first.genes, second.genes))

    def test_repeatable_run_and_elitism(self):
        ga = GeneticAlgorithm(load_patients("b"), population_size=15, generations=10)
        first = ga.run()
        history = ga.history.copy()
        second = ga.run()
        self.assertEqual(first.genes, second.genes)
        self.assertEqual(history, ga.history)
        self.assertEqual(len(history), 11)
        self.assertEqual(len(ga.population), 15)
        self.assertEqual(history[-1]["best"], second.fitness)
        for previous, current in zip(history, history[1:]):
            self.assertLessEqual(current["best"], previous["best"])
            self.assertLessEqual(current["best"], current["average"])

    def test_schedules(self):
        for case in "abc":
            with self.subTest(case=case):
                patients = load_patients(case)
                best = GeneticAlgorithm(patients).run()
                fitness = best.fitness
                visits = Scheduler(patients).decode(best)
                self.assertEqual(fitness, max(v["end"] for v in visits))
                for pid, patient in patients.items():
                    seq = [v for v in visits if v["patient"] == pid]
                    self.assertEqual(len(seq), len(patient.operations))
                    for i, (visit, op) in enumerate(zip(seq, patient.operations)):
                        self.assertEqual(visit["operation_index"], i)
                        self.assertEqual(visit["station"], op.station.name)
                        self.assertEqual(visit["end"] - visit["start"], op.duration)
                        self.assertGreaterEqual(visit["start"], seq[i-1]["end"] if i else 0)
                for station in {v["station"] for v in visits}:
                    intervals = sorted((v["start"], v["end"]) for v in visits
                                       if v["station"] == station)
                    for left, right in zip(intervals, intervals[1:]):
                        self.assertLessEqual(left[1], right[0])

    def test_trace_and_zero_generations(self):
        patients = load_patients("a")
        ga = GeneticAlgorithm(patients, generations=0)
        genes = ["P1", "P2", "P3", "P1", "P2", "P3","P1", "P2", "P3", "P1", "P2", "P3"]
        self.assertEqual(ga.evaluate_fitness(Chromosome(genes)), 94)
        best = ga.run()
        self.assertEqual(len(ga.history), 1)
        self.assertEqual(best.fitness, ga.history[0]["best"])
