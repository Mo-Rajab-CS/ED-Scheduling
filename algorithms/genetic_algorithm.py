import random
from statistics import mean

from algorithms.scheduler import Scheduler
from models.chromosome import Chromosome
from models.patient import Patient


class GeneticAlgorithm:
    """Search for a chromosome with a small makespan."""

    def __init__(self, patients: dict[str, Patient], population_size: int = 60,
                 generations: int = 100, crossover_rate: float = 0.9,
                 mutation_rate: float = 0.2, seed: int = 42):
        if not patients:
            raise ValueError("At least one patient is required.")
        if type(population_size) is not int or population_size < 2:
            raise ValueError("Population size must be an integer of at least 2.")
        if type(generations) is not int or generations < 0:
            raise ValueError("Generations must be a nonnegative integer.")
        if not (0 <= crossover_rate <= 1 and 0 <= mutation_rate <= 1):
            raise ValueError("Rates must be between 0 and 1.")

        self.patients = patients
        self.scheduler = Scheduler(patients)
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.seed = seed
        self.rng = random.Random(seed)
        self.population = []
        self.history = []

    def initialize_population(self):
        # Each patient needs one gene for every required operation.
        genes = []
        for patient_id, patient in self.patients.items():
            genes.extend([patient_id] * len(patient.operations))

        self.population = []
        for _ in range(self.population_size):
            self.rng.shuffle(genes)
            # Chromosome copies the list, so the next shuffle is safe.
            self.population.append(Chromosome(genes))

    def evaluate_fitness(self, chromosome: Chromosome) -> int:
        self.scheduler.decode(chromosome)
        return chromosome.fitness

    def selection(self) -> Chromosome:
        """Pick the lowest makespan in a random tournament."""
        contestants = self.rng.sample(self.population, min(3, self.population_size))
        return min(contestants, key=lambda candidate: candidate.fitness)

    def crossover(self, first: Chromosome, second: Chromosome) -> Chromosome:
        """Keep selected patients in place and fill gaps in second-parent order."""
        ids = list(self.patients)
        if len(ids) == 1 or self.rng.random() >= self.crossover_rate:
            return Chromosome(first.genes)

        count = self.rng.randint(1, len(ids) - 1)
        keep = set(self.rng.sample(ids, count))
        remaining = iter(pid for pid in second.genes if pid not in keep)
        genes = []
        for pid in first.genes:
            if pid in keep:
                genes.append(pid)
            else:
                genes.append(next(remaining))
        return Chromosome(genes)

    def mutation(self, child: Chromosome):
        """Swap two positions without changing any patient's gene count."""
        genes = child.genes
        if len(genes) >= 2 and self.rng.random() < self.mutation_rate:
            i, j = self.rng.sample(range(len(genes)), 2)
            genes[i], genes[j] = genes[j], genes[i]
            child.fitness = None

    def run(self) -> Chromosome:
        self.rng.seed(self.seed)
        self.history = []
        self.initialize_population()
        for candidate in self.population:
            self.evaluate_fitness(candidate)

        # Generation zero records the starting population before evolution.
        for generation in range(self.generations + 1):
            best = min(self.population, key=lambda candidate: candidate.fitness)
            average = mean(candidate.fitness for candidate in self.population)
            self.history.append({"generation": generation, "best": best.fitness,
                                 "average": average})
            if generation == self.generations:
                break

            # Elitism: keep the best unchanged. Only new children are mutated.
            next_population = [best]
            while len(next_population) < self.population_size:
                first = self.selection()
                second = self.selection()
                child = self.crossover(first, second)
                self.mutation(child)
                self.evaluate_fitness(child)
                next_population.append(child)
            self.population = next_population

        return best
