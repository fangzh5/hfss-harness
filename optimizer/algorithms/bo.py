from __future__ import annotations

import warnings
from threading import Lock
from typing import List

import numpy as np

from .base import OptimizationAlgorithm


_TORCH_RNG_LOCK = Lock()


class DuplicateCandidateExhausted(RuntimeError):
    """Raised when BO cannot produce a new quantized candidate in the current region."""


class BOOptimizer(OptimizationAlgorithm):
    """Minimal sequential Bayesian optimizer backed by BoTorch."""

    def __init__(
        self,
        bounds: List[tuple],
        n_initial: int = 8,
        strategy: str = "tr",
        acquisition: str = "log_ei",
        raw_samples: int = 128,
        num_restarts: int = 8,
        neighbor_tolerance: List[float] | None = None,
        max_duplicate_retries: int = 50,
        seed: int | None = None,
    ):
        super().__init__(bounds, n_initial, rng=np.random.RandomState(seed) if seed is not None else None)
        self._seed = seed
        self.n_dims = len(bounds)
        self.n_initial = max(int(n_initial), 1)
        self.strategy = str(strategy or "tr").strip().lower()
        if self.strategy not in {"global", "tr"}:
            raise ValueError(f"Unsupported BO strategy: {strategy}")
        self.acquisition = str(acquisition or "log_ei").strip().lower()
        if self.acquisition != "log_ei":
            raise ValueError(f"Unsupported BO acquisition: {self.acquisition}")
        self.raw_samples = max(int(raw_samples), 16)
        self.num_restarts = max(int(num_restarts), 1)
        self.max_duplicate_retries = max(int(max_duplicate_retries), 1)
        self.seed_point = None
        self._seed_point_used = False
        self._initial_samples_drawn = 0
        self._sobol_engine = None
        self._pending_diagnostics = None
        self._proposal_model = None
        self._bo_observations = 0
        self._bo_abs_error_sum = 0.0
        self._bo_coverage_hits = 0
        self.history_loaded_count = 0
        self._blocked_candidates = np.zeros((0, self.n_dims), dtype=float)
        self._tr_fraction = 0.5
        self._tr_min_fraction = 0.1
        self._tr_max_fraction = 1.0
        self._tr_expand_factor = 1.25
        self._tr_shrink_factor = 0.5
        self._tr_failure_tolerance = 3
        self._tr_failure_streak = 0

        self.X_train = np.zeros((0, self.n_dims), dtype=float)
        self.y_train = np.zeros((0,), dtype=float)
        self._bounds_array = np.asarray(bounds, dtype=float)
        tolerance = np.asarray(neighbor_tolerance if neighbor_tolerance is not None else np.zeros(self.n_dims), dtype=float)
        if tolerance.shape != (self.n_dims,):
            raise ValueError("neighbor_tolerance must match the dimensionality of bounds.")
        if not np.isfinite(tolerance).all() or (tolerance < 0).any():
            raise ValueError("neighbor_tolerance must be finite and nonnegative.")
        self._neighbor_thresholds = 0.5 * tolerance

    def _random_sample_in_bounds(self, lows: np.ndarray, highs: np.ndarray) -> np.ndarray:
        return self._rng.uniform(lows, highs).astype(float)

    def _random_sample(self) -> np.ndarray:
        lows = self._bounds_array[:, 0]
        highs = self._bounds_array[:, 1]
        return self._random_sample_in_bounds(lows, highs)

    def _sobol_sample(self) -> np.ndarray:
        try:
            import torch
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "BoTorch dependencies are missing. Install the project with the 'bo' extra."
            ) from exc

        if self._sobol_engine is None:
            self._sobol_engine = torch.quasirandom.SobolEngine(
                dimension=self.n_dims,
                scramble=True,
                seed=0 if self._seed is None else self._seed,
            )

        sample = self._sobol_engine.draw(1).detach().cpu().numpy().reshape(-1)
        lows = self._bounds_array[:, 0]
        highs = self._bounds_array[:, 1]
        return lows + sample * (highs - lows)

    def _clip(self, params: np.ndarray) -> np.ndarray:
        lows = self._bounds_array[:, 0]
        highs = self._bounds_array[:, 1]
        return np.clip(np.asarray(params, dtype=float), lows, highs)

    def _is_near_existing(self, params: np.ndarray) -> bool:
        candidate = self._clip(params).reshape(1, -1)
        thresholds = self._neighbor_thresholds
        if self.X_train.size > 0:
            train_deltas = np.abs(self.X_train - candidate)
            if np.any(np.all(train_deltas <= thresholds, axis=1)):
                return True
        if self._blocked_candidates.size > 0:
            blocked_deltas = np.abs(self._blocked_candidates - candidate)
            if np.any(np.all(blocked_deltas <= thresholds, axis=1)):
                return True
        return False

    def register_existing_candidate(self, params: np.ndarray) -> None:
        candidate = self._clip(np.asarray(params, dtype=float)).reshape(1, -1)
        if self._blocked_candidates.size == 0:
            self._blocked_candidates = candidate
            return
        if self._is_near_existing(candidate.reshape(-1)):
            return
        self._blocked_candidates = np.vstack([self._blocked_candidates, candidate])

    def _sample_unique_candidate(self, sampler) -> tuple[np.ndarray, dict]:
        last_diagnostics = {}
        for _ in range(self.max_duplicate_retries):
            sampled = sampler()
            if isinstance(sampled, tuple) and len(sampled) == 2:
                candidate, diagnostics = sampled
            else:
                candidate = sampled
                diagnostics = {
                    "phase": "",
                    "candidate_source": "",
                    "pred_mean": None,
                    "pred_std": None,
                    "acq_value": None,
                }
            last_diagnostics = diagnostics
            if not np.isfinite(candidate).all():
                continue
            candidate = self._clip(candidate)
            if not self._is_near_existing(candidate):
                return candidate, diagnostics
        return self._unique_random_fallback(last_diagnostics.get("phase") or "fallback")

    def _unique_random_fallback(self, phase: str) -> tuple[np.ndarray, dict]:
        fallback_lows, fallback_highs = self._candidate_bounds()
        for _ in range(self.max_duplicate_retries):
            candidate = self._clip(self._random_sample_in_bounds(fallback_lows, fallback_highs))
            if not np.isfinite(candidate).all() or self._is_near_existing(candidate):
                continue
            fallback_diagnostics = {
                "phase": phase,
                "candidate_source": "fallback_random",
                "pred_mean": None,
                "pred_std": None,
                "acq_value": None,
            }
            return candidate, fallback_diagnostics

        raise DuplicateCandidateExhausted(
            f"Unable to find a new BO candidate after {self.max_duplicate_retries} retries."
        )

    def _candidate_bounds(self) -> tuple[np.ndarray, np.ndarray]:
        lows = self._bounds_array[:, 0].copy()
        highs = self._bounds_array[:, 1].copy()
        if self.strategy != "tr" or self.best_params is None:
            return lows, highs

        center = self._clip(self.best_params)
        spans = highs - lows
        half_width = 0.5 * self._tr_fraction * spans
        local_lows = np.maximum(lows, center - half_width)
        local_highs = np.minimum(highs, center + half_width)
        return local_lows, local_highs

    def _build_model(self):
        try:
            import torch
            from botorch.fit import fit_gpytorch_mll
            from botorch.models import SingleTaskGP
            from botorch.models.transforms import Normalize, Standardize
            from gpytorch.mlls import ExactMarginalLogLikelihood
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "BoTorch dependencies are missing. Install the project with the 'bo' extra."
            ) from exc

        train_x = torch.tensor(self.X_train, dtype=torch.double)
        train_y = torch.tensor(self.y_train.reshape(-1, 1), dtype=torch.double)
        model = SingleTaskGP(
            train_x,
            train_y,
            input_transform=Normalize(d=self.n_dims),
            outcome_transform=Standardize(m=1),
        )
        mll = ExactMarginalLogLikelihood(model.likelihood, model)
        fit_gpytorch_mll(mll)
        return model

    def _optimize_log_ei(self):
        if self._seed is None:
            return self._fit_and_optimize()
        import torch

        # BoTorch's CPU acquisition restarts draw from the default generator.
        # Isolate each draw from other seeded runs and restore the caller's RNG.
        with _TORCH_RNG_LOCK, torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(int(self._rng.randint(2**31)))
            return self._fit_and_optimize()

    def _fit_and_optimize(self):
        # Retry acquisition restarts against the same observations. Never carry
        # this fitted model across suggestions or objective-stage boundaries.
        if self._proposal_model is None:
            self._proposal_model = self._build_model()
        return self._acquire(self._proposal_model)

    def _best_unseen(self, points, scores, lows, highs):
        """Pick a feasible restart, preserving the original order for ties."""
        points = np.asarray(points, dtype=float).reshape(-1, self.n_dims)
        scores = np.asarray(scores, dtype=float).reshape(-1)
        if len(points) != len(scores):
            raise ValueError("Each BO restart requires one acquisition score.")
        for index in np.argsort(-scores, kind="stable"):
            point = points[index]
            if (np.isfinite(scores[index]) and np.all(np.isfinite(point))
                    and np.all(point >= lows) and np.all(point <= highs)
                    and not self._is_near_existing(point)):
                return index
        return None

    def _acquire(self, model):
        try:
            import torch
            from botorch.acquisition import LogExpectedImprovement
            from botorch.optim import optimize_acqf
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "BoTorch dependencies are missing. Install the project with the 'bo' extra."
            ) from exc

        candidate_lows, candidate_highs = self._candidate_bounds()
        bounds = torch.tensor(np.vstack([candidate_lows, candidate_highs]), dtype=torch.double)
        best_f = torch.tensor(float(np.min(self.y_train)), dtype=torch.double)
        acqf = LogExpectedImprovement(model=model, best_f=best_f, maximize=False)
        candidates, scores = optimize_acqf(
            acq_function=acqf,
            bounds=bounds,
            q=1,
            num_restarts=self.num_restarts,
            raw_samples=self.raw_samples,
            return_best_only=False,
        )
        # The acquisition optimum can be an existing point after manufacturing
        # quantization. Rank the other restarts before running the optimizer again.
        candidates = candidates.reshape(-1, 1, self.n_dims)
        index = self._best_unseen(candidates.detach().cpu().numpy(), scores.detach().cpu().numpy(),
                                  candidate_lows, candidate_highs)
        source = "bo"
        with torch.no_grad():
            if index is None:
                # Score a fresh, bounded pool in one call when all local optima
                # coincide with observations. Use the same GP and log-EI objective.
                engine = torch.quasirandom.SobolEngine(
                    dimension=self.n_dims, scramble=True, seed=int(self._rng.randint(2**31)))
                sample = engine.draw(self.raw_samples, dtype=bounds.dtype)
                candidates = (bounds[0] + sample * (bounds[1] - bounds[0])).unsqueeze(1)
                scores = acqf(candidates)
                index = self._best_unseen(candidates.cpu().numpy(), scores.cpu().numpy(),
                                          candidate_lows, candidate_highs)
                source = "bo_sobol"
                if index is None:
                    # Signal a rejected proposal to the bounded outer retry loop.
                    return np.full(self.n_dims, np.nan), {"phase": "bo", "candidate_source": source}
            candidate = candidates[index]
            posterior = model.posterior(candidate)
            pred_mean = float(posterior.mean.reshape(-1)[0])
            pred_std = float(torch.sqrt(posterior.variance.clamp_min(0.0)).reshape(-1)[0])
            acq_value = float(scores.reshape(-1)[index])
        return candidate.detach().cpu().numpy().reshape(-1), {
            "phase": "bo",
            "candidate_source": source,
            "pred_mean": pred_mean,
            "pred_std": pred_std,
            "acq_value": acq_value,
        }

    def _rolling_summary(self) -> dict:
        if self._bo_observations <= 0:
            return {
                "observations": 0,
                "mae": None,
                "coverage_2sigma": None,
                "history_loaded": int(self.history_loaded_count),
            }
        return {
            "observations": int(self._bo_observations),
            "mae": float(self._bo_abs_error_sum / self._bo_observations),
            "coverage_2sigma": float(self._bo_coverage_hits / self._bo_observations),
            "history_loaded": int(self.history_loaded_count),
        }

    def preload_history(self, params_matrix: np.ndarray, costs: np.ndarray) -> int:
        params_array = np.asarray(params_matrix, dtype=float)
        costs_array = np.asarray(costs, dtype=float).reshape(-1)

        if params_array.ndim != 2 or params_array.shape[1] != self.n_dims:
            raise ValueError("History params must have shape (n, n_dims).")
        if params_array.shape[0] != costs_array.shape[0]:
            raise ValueError("History params/cost lengths do not match.")
        if not np.all(np.isfinite(params_array)) or not np.all(np.isfinite(costs_array)):
            raise ValueError("History parameters and costs must be finite.")
        if any(np.any(params_array[:, i] < low) or np.any(params_array[:, i] > high)
               for i, (low, high) in enumerate(self.bounds)):
            raise ValueError("History parameters must be inside bounds, never clipped.")
        if params_array.shape[0] == 0:
            return 0

        clipped = self._clip(params_array)
        self.X_train = np.vstack([self.X_train, clipped])
        self.y_train = np.append(self.y_train, costs_array.astype(float))
        self.history_loaded_count += int(clipped.shape[0])

        best_idx = int(np.argmin(self.y_train))
        self.best_params = self.X_train[best_idx].copy()
        self.best_cost = float(self.y_train[best_idx])

        if self.seed_point is not None:
            clipped_seed = self._clip(self.seed_point)
            if np.any(np.all(np.isclose(self.X_train, clipped_seed, atol=1e-12, rtol=0.0), axis=1)):
                self._seed_point_used = True

        return int(clipped.shape[0])

    def attach_result_diagnostics(self, result) -> dict:
        diagnostics = dict(self._pending_diagnostics or {})
        self._pending_diagnostics = None
        phase = diagnostics.get("phase", "")
        candidate_source = diagnostics.get("candidate_source", "")
        pred_mean = diagnostics.get("pred_mean")
        pred_std = diagnostics.get("pred_std")
        acq_value = diagnostics.get("acq_value")
        abs_error = None
        within_2sigma = None

        if pred_mean is not None and hasattr(result, "cost"):
            observed_cost = float(result.cost)
            abs_error = abs(observed_cost - float(pred_mean))
            std_value = float(pred_std) if pred_std is not None else None
            if std_value is not None and std_value > 0.0:
                within_2sigma = abs_error <= 2.0 * std_value
            self._bo_observations += 1
            self._bo_abs_error_sum += float(abs_error)
            if within_2sigma:
                self._bo_coverage_hits += 1

        payload = {
            "phase": str(phase or ""),
            "candidate_source": str(candidate_source or ""),
            "pred_mean": float(pred_mean) if pred_mean is not None else None,
            "pred_std": float(pred_std) if pred_std is not None else None,
            "acq_value": float(acq_value) if acq_value is not None else None,
            "abs_error": float(abs_error) if abs_error is not None else None,
            "within_2sigma": within_2sigma,
            "summary": self._rolling_summary(),
        }

        extra_metrics = getattr(result, "extra_metrics", None)
        if not isinstance(extra_metrics, dict):
            extra_metrics = {}
            result.extra_metrics = extra_metrics
        extra_metrics["bo_diagnostics"] = payload
        return payload

    def suggest(self) -> np.ndarray:
        self._pending_diagnostics = None
        if self.seed_point is not None and not self._seed_point_used:
            self._seed_point_used = True
            self._pending_diagnostics = {
                "phase": "seed",
                "candidate_source": "seed",
                "pred_mean": None,
                "pred_std": None,
                "acq_value": None,
            }
            return self._clip(self.seed_point)

        if len(self.X_train) < self.n_initial:
            self._initial_samples_drawn += 1
            candidate, diagnostics = self._sample_unique_candidate(
                lambda: (
                    self._sobol_sample(),
                    {
                        "phase": "initial",
                        "candidate_source": "initial",
                        "pred_mean": None,
                        "pred_std": None,
                        "acq_value": None,
                    },
                ),
            )
            self._pending_diagnostics = diagnostics
            return candidate

        try:
            candidate, diagnostics = self._sample_unique_candidate(
                self._optimize_log_ei,
            )
            self._pending_diagnostics = diagnostics
            return self._clip(candidate)
        except (DuplicateCandidateExhausted, ImportError):
            raise
        except (ArithmeticError, RuntimeError, ValueError, np.linalg.LinAlgError) as exc:
            if isinstance(exc.__cause__, ImportError):
                raise
            warnings.warn(f"BO acquisition failed ({type(exc).__name__}). Trying a unique random point "
                          "within the current search region.", RuntimeWarning, stacklevel=2)
            candidate, self._pending_diagnostics = self._unique_random_fallback("fallback")
            return candidate
        finally:
            self._proposal_model = None

    def update(self, fitness_results: List):
        for result in fitness_results:
            if not getattr(result, "valid", True) or not hasattr(result, "params") or not hasattr(result, "cost") or not np.isfinite(result.cost):
                continue

            params = self._clip(np.asarray(result.params, dtype=float))
            cost = float(result.cost)
            self.X_train = np.vstack([self.X_train, params.reshape(1, -1)])
            self.y_train = np.append(self.y_train, cost)
            improved = self.update_best(params, cost)

            if self.strategy == "tr":
                if improved:
                    self._tr_failure_streak = 0
                    self._tr_fraction = min(
                        self._tr_max_fraction,
                        self._tr_fraction * self._tr_expand_factor,
                    )
                else:
                    self._tr_failure_streak += 1
                    if self._tr_failure_streak >= self._tr_failure_tolerance:
                        self._tr_fraction = max(
                            self._tr_min_fraction,
                            self._tr_fraction * self._tr_shrink_factor,
                        )
                        self._tr_failure_streak = 0

    def get_best(self) -> np.ndarray:
        if self.best_params is not None:
            return self.best_params.copy()
        return self._random_sample()

    @property
    def name(self) -> str:
        return "BO"
