import numpy as np
from typing import List

from .base import OptimizationAlgorithm


class DEOptimizer(OptimizationAlgorithm):
    """Differential evolution optimizer with optional JADE-style adaptation."""

    def __init__(
        self,
        bounds: List[tuple],
        pop_size: int = 30,
        F: float = 0.7,
        CR: float = 0.7,
        strategy: str = "best1bin",
        tol: float = 0.005,
        step_size: np.ndarray = None,
        initial_population: np.ndarray = None,
        pbest_rate: float = 0.15,
        c: float = 0.1,
        archive_size: int = None,
        rng=None,
    ):
        super().__init__(bounds, pop_size, rng=rng)
        self.pop_size = pop_size
        self.F = float(F)
        self.CR = float(CR)
        self.strategy = str(strategy or "best1bin").lower()
        strategies = {"best1bin", "rand1bin", "jade", "current-to-pbest/1/bin", "current_to_pbest_1_bin"}
        if self.strategy not in strategies:
            raise ValueError(f"Unsupported DE strategy: {strategy}")
        minimum = 4 if self.strategy == "rand1bin" else 3
        if type(pop_size) is not int or pop_size < minimum:
            raise ValueError(f"DE {self.strategy} requires a population of at least {minimum}")
        # For small classic DE runs an explicit pool avoids per-draw index
        # remapping. Cap it at 64 x 63 indices, even for very large populations.
        self._donor_pools = None
        if not self._use_jade() and pop_size <= 64:
            ranks = np.arange(pop_size - 1)
            self._donor_pools = ranks + (ranks >= np.arange(pop_size)[:, None])
        self.tol = float(tol)
        self.step_size = step_size
        self.n_dims = len(bounds)
        limits = np.asarray(bounds, dtype=float)
        if (self.n_dims == 0 or limits.shape != (self.n_dims, 2)
                or not np.all(np.isfinite(limits)) or np.any(limits[:, 0] > limits[:, 1])):
            raise ValueError("DE requires finite ordered bounds for every dimension")
        self._lower, self._upper = limits.T
        if not np.isfinite(self.tol) or self.tol < 0:
            raise ValueError("DE tolerance must be finite and nonnegative")
        if not (0 < self.F <= 2 and 0 <= self.CR <= 1):
            raise ValueError("DE mutation must be in (0, 2] and recombination in [0, 1]")

        self.mu_f = float(F)
        self.mu_cr = float(CR)
        self.adaptation_rate = float(c)
        self.pbest_rate = float(np.clip(pbest_rate, 0.05, 0.5))
        if not 0 <= self.adaptation_rate <= 1 or not np.isfinite(self.pbest_rate):
            raise ValueError("JADE requires a finite pbest rate and an adaptation rate in [0, 1]")
        if archive_size is not None and (type(archive_size) is not int or archive_size < 0):
            raise ValueError("DE archive_size must be a nonnegative integer")
        self.archive_size = pop_size if archive_size is None else archive_size
        self.archive = np.zeros((0, self.n_dims), dtype=float)

        self.population = self._init_population(initial_population)
        self.mutation = np.zeros_like(self.population)
        self.trial = np.zeros_like(self.population)
        self.fitness = np.full(pop_size, float("inf"))
        self.best_idx = 0

        self.trial_population = self.population.copy()
        self.trial_f = np.full(pop_size, self.F, dtype=float)
        self.trial_cr = np.full(pop_size, self.CR, dtype=float)
        self.success_f: list[float] = []
        self.success_cr: list[float] = []

    def _init_population(self, initial_population: np.ndarray = None) -> np.ndarray:
        """Initialize the initial population within bounds."""
        if initial_population is not None:
            pop = np.asarray(initial_population, dtype=float)
            expected_shape = (self.pop_size, self.n_dims)
            if pop.shape != expected_shape or not np.all(np.isfinite(pop)):
                raise ValueError(f"DE initial population must be finite with shape {expected_shape}")
            return np.clip(pop, self._lower, self._upper)

        population = np.zeros((self.pop_size, self.n_dims))
        for i, (low, high) in enumerate(self.bounds):
            population[:, i] = self._rng.uniform(low, high, self.pop_size)
        return population

    def suggest(self) -> np.ndarray:
        """Return the current best accepted individual."""
        return self.get_best()

    def suggest_population(self) -> np.ndarray:
        """Return the batch that should be evaluated next."""
        return self.trial_population.copy()

    def update(self, fitness_results: List):
        """Update accepted individuals and explicitly build the next generation."""
        self.success_f = []
        self.success_cr = []

        for result in fitness_results:
            if not getattr(result, "valid", True) or not hasattr(result, "cost") or not np.isfinite(result.cost):
                continue

            cost = result.cost
            idx = getattr(result, "individual_idx", None)

            if idx is None:
                if cost < self.best_cost and hasattr(result, "params"):
                    self.best_cost = cost
                    self.best_params = result.params.copy()
                continue

            if not 0 <= idx < self.pop_size:
                continue

            trial = self.trial_population[idx] if idx < len(self.trial_population) else self.population[idx]
            self.select(idx, trial, cost, self.trial_f[idx], self.trial_cr[idx])

        self._update_control_parameters()
        self.evolve_generation()

    def _sample_f_cr(self) -> tuple[float, float]:
        if self._use_jade():
            f = self.mu_f + 0.1 * self._rng.standard_cauchy()
            tries = 0
            while (f <= 0.0 or f > 1.0) and tries < 20:
                f = self.mu_f + 0.1 * self._rng.standard_cauchy()
                tries += 1
            f = float(np.clip(f, 0.05, 1.0))

            cr = self._rng.normal(self.mu_cr, 0.1)
            cr = float(np.clip(cr, 0.0, 1.0))
            return f, cr

        return self.F, self.CR

    def _use_jade(self) -> bool:
        return self.strategy in {"jade", "current-to-pbest/1/bin", "current_to_pbest_1_bin"}

    def _pbest_pool(self) -> np.ndarray:
        """Rank the accepted parents once while generating a JADE batch."""
        top_k = max(2, int(np.ceil(self.pbest_rate * self.pop_size)))
        ranked = np.argsort(self.fitness)
        return ranked[np.isfinite(self.fitness[ranked])][:top_k]

    def mutate(self, idx: int, f_value: float, *, pbest_pool=None) -> np.ndarray:
        """Generate a mutant vector."""
        if self._use_jade():
            pool = self._pbest_pool() if pbest_pool is None else pbest_pool
            pbest_idx = int(self._rng.choice(pool)) if pool.size else self.best_idx

            # Sample the same ordered pools as choice([i for i ...]), skipping
            # excluded ranks without building lists or copying the archive.
            r1 = int(self._rng.randint(self.pop_size - 1))
            r1 += int(r1 >= idx)
            first, second = sorted((idx, r1))
            r2 = int(self._rng.randint(self.pop_size + len(self.archive) - 2))
            r2 += int(r2 >= first)
            r2 += int(r2 >= second)

            current = self.population[idx]
            pbest = self.population[pbest_idx]
            x_r1 = self.population[r1]
            x_r2 = self.population[r2] if r2 < self.pop_size else self.archive[r2 - self.pop_size]
            mutant = current + f_value * (pbest - current) + f_value * (x_r1 - x_r2)
        else:
            # Sample ranks in the same ordered pool without constructing it for
            # every target. Ranks at or above idx skip the excluded parent.
            use_best = self.strategy == "best1bin"
            pool = self.pop_size - 1 if self._donor_pools is None else self._donor_pools[idx]
            donors = self._rng.choice(pool, 2 if use_best else 3, replace=False)
            if self._donor_pools is None:
                donors += donors >= idx
            if use_best:
                base = self.best_idx
                r1, r2 = donors
            else:
                base, r1, r2 = donors
            mutant = self.population[base] + f_value * (self.population[r1] - self.population[r2])

        return np.clip(mutant, self._lower, self._upper)

    def crossover(self, target: np.ndarray, mutant: np.ndarray, cr_value: float) -> np.ndarray:
        """Generate a trial vector by crossover."""
        trial = target.copy()
        j_rand = self._rng.randint(self.n_dims)

        for j in range(self.n_dims):
            if j == j_rand or self._rng.random() < cr_value:
                trial[j] = mutant[j]
        return trial

    def _push_archive(self, parent: np.ndarray) -> None:
        if self.archive_size <= 0:
            return

        if len(self.archive) == 0:
            self.archive = parent.reshape(1, -1).copy()
        else:
            self.archive = np.vstack([self.archive, parent.reshape(1, -1)])

        if len(self.archive) > self.archive_size:
            keep = self._rng.choice(len(self.archive), self.archive_size, replace=False)
            self.archive = self.archive[keep]

    def select(self, idx: int, trial: np.ndarray, trial_cost: float, f_value: float, cr_value: float) -> bool:
        """Select the trial vector if it is better than the current parent."""
        current_cost = self.fitness[idx]
        if trial_cost <= current_cost:
            previous_parent = self.population[idx].copy()
            self.population[idx] = trial
            self.fitness[idx] = trial_cost
            if np.isfinite(current_cost):
                self._push_archive(previous_parent)
            self.success_f.append(float(f_value))
            self.success_cr.append(float(cr_value))
            if trial_cost < self.best_cost:
                self.best_idx = idx
                self.best_params = trial.copy()
                self.best_cost = trial_cost
            return True
        return False

    def _update_control_parameters(self) -> None:
        if not self._use_jade():
            return
        if not self.success_f:
            return

        success_f = np.asarray(self.success_f, dtype=float)
        success_cr = np.asarray(self.success_cr, dtype=float)

        denom = np.sum(success_f)
        if denom > 1e-12:
            lehmer_f = float(np.sum(success_f ** 2) / denom)
            self.mu_f = (1.0 - self.adaptation_rate) * self.mu_f + self.adaptation_rate * lehmer_f

        self.mu_cr = (1.0 - self.adaptation_rate) * self.mu_cr + self.adaptation_rate * float(np.mean(success_cr))
        self.mu_f = float(np.clip(self.mu_f, 0.05, 1.0))
        self.mu_cr = float(np.clip(self.mu_cr, 0.0, 1.0))

    def evolve_generation(self) -> np.ndarray:
        """Build the next trial population from the accepted parents."""
        next_population = np.zeros_like(self.population)
        next_f = np.zeros(self.pop_size, dtype=float)
        next_cr = np.zeros(self.pop_size, dtype=float)

        pbest_pool = self._pbest_pool() if self._use_jade() else None
        for i in range(self.pop_size):
            f_value, cr_value = self._sample_f_cr()
            mutant = self.mutate(i, f_value, pbest_pool=pbest_pool)
            trial = self.crossover(self.population[i], mutant, cr_value)
            next_population[i] = trial
            next_f[i] = f_value
            next_cr[i] = cr_value

        self.trial_population = next_population
        self.trial_f = next_f
        self.trial_cr = next_cr
        return self.trial_population.copy()

    def get_best(self) -> np.ndarray:
        """Keep the first best stable when a parent is replaced at equal cost."""
        if self.best_params is not None:
            return self.best_params.copy()
        return self.population[self.best_idx].copy()

    def check_convergence(self) -> bool:
        """Costs may be negative. Only a fully evaluated population can converge."""
        if not np.all(np.isfinite(self.fitness)):
            return False
        return bool(np.std(self.fitness) < self.tol)

    @property
    def name(self) -> str:
        return "JADE" if self._use_jade() else "DE"
