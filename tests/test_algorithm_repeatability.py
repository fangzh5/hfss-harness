"""Search replay and parameter repair contracts. No solver or external data required."""
import copy
import itertools
from types import SimpleNamespace

import numpy as np
import pytest

from optimizer.core.fitness import FitnessCalculator
from optimizer.core.parameter import ParameterManager
from optimizer.task_config import TaskConfigError, validate_task_config
from optimizer.task_runner import create_algorithm, run_task


def _config(method, seed):
    return {
        "name": "seed_test", "task_type": "opt",
        "parameters": [{"name": name, "min": -1., "max": 1., "resolution": 0.01} for name in ("x", "y")],
        "optimization": {"initial_point": {"x": 0.6, "y": -0.4}},
        "target": {"freq_band": [59., 61.], "s11_threshold": -10.},
        "algorithm": {"method": method, "advanced": {"seed": seed}, "population_size": 8,
                      "n_initial": 4, "raw_samples": 32, "num_restarts": 2},
    }


def _trajectory(method, seed, rounds=4):
    cfg = _config(method, seed)
    original = copy.deepcopy(cfg)
    optimizer = create_algorithm(cfg, ParameterManager(cfg["parameters"]))
    assert cfg == original
    points = []
    for i in range(rounds):
        batch = (np.array([optimizer.suggest()]) if method == "bo" else optimizer.suggest_population())
        assert np.all(np.abs(batch) <= 1)
        points.append(batch.copy())
        results = []
        for j, params in enumerate(batch):
            cost = float(params @ params)
            results.append(SimpleNamespace(individual_idx=j, particle_idx=j, params=params.copy(),
                cost=cost, objectives=[cost, float((params[0] - 0.7) ** 2 + params[1] ** 2)],
                constraint_violation=0., valid=True, source_sim_id=i * len(batch) + j + 1))
        optimizer.update(results)
    return np.array(points)


@pytest.mark.parametrize("method", ["de", "pso", "nsga2", "cmaes", "bo"])
def test_seeded_search_replays_full_trajectory_without_changing_numpy_rng(method):
    if method == "bo":
        pytest.importorskip("torch")
    if method == "cmaes":
        pytest.importorskip("cma")
    state = np.random.get_state()
    try:
        np.random.seed(6987)
        first = _trajectory(method, 0)
        actual = np.random.random(10)
        np.testing.assert_array_equal(actual, np.random.RandomState(6987).random(10))
        np.random.seed(9283)
        second = _trajectory(method, 0)
        np.testing.assert_array_equal(first, second)
        np.testing.assert_allclose(first[0, 0], [0.6, -0.4], atol=1e-8)
        assert not np.allclose(first, _trajectory(method, 17))
    finally:
        np.random.set_state(state)


@pytest.mark.parametrize("seed", [-1, 1.1, "1", False, 2**32])
def test_invalid_search_seed_is_rejected_before_launch(seed):
    with pytest.raises(TaskConfigError, match="seed"):
        validate_task_config(_config("de", seed))


@pytest.mark.parametrize("method,size", [("de", 2), ("nsga2", 1), ("pso", 0)])
def test_invalid_population_is_rejected_before_connecting(tmp_path, monkeypatch, method, size):
    cfg = _config(method, 42)
    cfg["algorithm"]["population_size"] = size
    monkeypatch.setattr("optimizer.task_runner.create_adapter", lambda *_: pytest.fail("simulator preflight"))
    with pytest.raises(ValueError, match="population|particles"):
        run_task(cfg, task_output_dir=tmp_path)


@pytest.mark.parametrize("expression,expected", [
    ("x <= 0.34", 0.3), ("x < 0.3", 0.2), ("0.3 >= x", 0.3),
    ("0.1 <= x <= 0.3", 0.3), ("x == 0.3", 0.3), ("x < 0.2 or x == 0.3", 0.3),
])
def test_repair_respects_zero_anchored_manufacturing_grid(expression, expected):
    manager = ParameterManager([{"name": "x", "min": 0.05, "max": 0.85, "resolution": 0.1,
                                 "constraint": expression}])
    result = manager.repair_constraints([0.8])
    assert result[0] == expected
    assert manager.check_constraints(result)
    np.testing.assert_array_equal(manager.quantize_manufacturing(result), result)


@pytest.mark.parametrize("expression,initial,expected", [
    ("x >= 0.731", 0.0, 0.731), ("0.731 <= x", 0.0, 0.731), ("x <= 0.3", 1.0, 0.3),
])
def test_repair_fine_grid_never_materializes_or_scans_every_point(monkeypatch, expression, initial, expected):
    manager = ParameterManager([{"name": "x", "min": 0, "max": 1, "resolution": 1e-10,
                                 "constraint": expression}])
    counter = itertools.count()
    evaluate = manager._eval_constraint
    def bounded(*args):
        assert next(counter) < 64
        return evaluate(*args)
    monkeypatch.setattr(manager, "_eval_constraint", bounded)
    monkeypatch.setattr(np, "arange", lambda *_a, **_kw: pytest.fail("full grid allocation"))
    assert manager.repair_constraints([initial])[0] == expected


def test_bracketing_endpoints_without_any_in_band_samples_are_invalid():
    fitness = FitnessCalculator((59., 61.), -10.).calculate(np.array([58., 62.]), np.array([-30., -30.]))
    assert not fitness.valid and not fitness.target_met and not fitness.stage_met
    assert "sample" in fitness.failure_reason.lower()


@pytest.mark.parametrize("key,value", [
    ("population_size", 0), ("population_size", 2.8), ("population_multiplier", -2),
    ("population_multiplier", True), ("max_simulations", -1), ("max_simulations", False),
    ("max_iterations", "10"), ("max_iterations", 1.5), ("early_stop_patience", -1),
])
def test_invalid_budgets_do_not_reach_solver_or_seed(tmp_path, monkeypatch, key, value):
    cfg = _config("de", 0)
    cfg["algorithm"][key] = value
    monkeypatch.setattr("optimizer.task_runner.create_adapter", lambda *_: pytest.fail("simulator preflight"))
    with pytest.raises(TaskConfigError, match=key):
        run_task(cfg, task_output_dir=tmp_path)


@pytest.mark.parametrize("key,value", [
    ("max_attempts", 0), ("max_consecutive_failures", False),
    ("stop_on_target", "false"), ("save_best_on_exit", "false"),
])
def test_invalid_optimization_controls_rejected_before_run(key, value):
    cfg = _config("de", 0)
    cfg["optimization"][key] = value
    with pytest.raises(TaskConfigError, match=key):
        validate_task_config(cfg)


@pytest.mark.parametrize("band", [[61, 59], [-1, 1], [59], [False, 60], [59, np.inf], "59,61"])
@pytest.mark.parametrize("task", ["opt", "val"])
def test_invalid_target_band_fails_preflight(task, band):
    cfg = _config("de", 0) if task == "opt" else {"task_type": "val", "cases": [{"x": 0.2}], "target": {}}
    cfg["target"]["freq_band"] = band
    with pytest.raises(TaskConfigError, match="freq_band"):
        validate_task_config(cfg)


def test_de_convergence_requires_a_complete_population_with_small_spread():
    from optimizer.algorithms.de import DEOptimizer

    de = DEOptimizer([(-1, 1)], pop_size=4)
    de.best_cost = -3.
    for population in ([-3., 1., 4., 6.], [-3., np.inf, np.inf, np.inf], [-3., -3., -3., np.nan]):
        de.fitness[:] = population
        assert not de.check_convergence()
    de.fitness[:] = [-3., -3.001, -3., -3.]
    assert de.check_convergence()


def test_de_retains_first_best_when_an_equal_cost_parent_replaces_it():
    from optimizer.algorithms.de import DEOptimizer

    de = DEOptimizer([(0, 1)], pop_size=3)
    de.select(0, np.array([0.25]), -3., .55, .9)
    de.select(0, np.array([0.75]), -3., .55, .9)
    assert de.population[0, 0] == .75
    assert de.get_best()[0] == de.suggest()[0] == de.best_params[0] == .25


def test_jade_ranks_population_once_per_generation(monkeypatch):
    from optimizer.algorithms.de import DEOptimizer

    de = DEOptimizer([(-1, 1)] * 4, pop_size=40, strategy="jade", rng=np.random.RandomState(9))
    de.fitness[:] = np.arange(de.pop_size)
    calls = []
    original = np.argsort

    def count(values, *args, **kwargs):
        if values is de.fitness:
            calls.append(1)
        return original(values, *args, **kwargs)

    monkeypatch.setattr(np, "argsort", count)
    trials = de.evolve_generation()
    assert len(calls) == 1
    assert trials.shape == (40, 4) and np.all(np.abs(trials) <= 1)


@pytest.mark.parametrize("strategy,size", [("best1bin", 3), ("rand1bin", 4), ("best1bin", 73), ("rand1bin", 73)])
def test_classic_de_preserves_donor_draws_and_excludes_parent(strategy, size):
    from optimizer.algorithms.de import DEOptimizer

    rng = np.random.RandomState(91)
    de = DEOptimizer([(-1, 1)] * 7, pop_size=size, strategy=strategy, rng=rng)
    de.best_idx = size // 2
    ref = np.random.RandomState()
    ref.set_state(rng.get_state())
    for i in range(size):
        donors = ref.choice([j for j in range(size) if i != j], 2 if strategy == "best1bin" else 3,
                            replace=False)
        base = de.best_idx if strategy == "best1bin" else donors[0]
        a, b = donors[-2:]
        expected = np.clip(de.population[base] + 0.6 * (de.population[a] - de.population[b]), -1, 1)
        np.testing.assert_array_equal(de.mutate(i, 0.6), expected)
    assert rng.random() == ref.random()


@pytest.mark.parametrize("strategy", ["constraint_domination", "lexicographic_feasible_first"])
def test_nsga_front_order_matches_pairwise_definition_including_ties_failures_and_multiple_blocks(strategy):
    from optimizer.algorithms.nsga2 import NSGA2Optimizer

    rng = np.random.RandomState(2026)
    nsga = NSGA2Optimizer([(0, 1)], constraint_strategy=strategy, rng=rng)
    scores = rng.randint(-4, 6, (48, 3)).astype(float)
    violation = rng.choice([0, 1e-12, 1.1e-12, 1, np.inf], len(scores))
    violation[:4] = 0
    scores[1] = scores[0]
    scores[2] = scores[0] + [1e-13, 0, 0.5]
    edges = [[j for j in range(len(scores))
              if nsga._dominates(obj, cv, scores[j], violation[j])]
             for obj, cv in zip(scores, violation)]
    count = np.bincount([j for row in edges for j in row], minlength=len(edges))
    fronts = [np.flatnonzero(count == 0).tolist()]
    while fronts[-1]:
        new = []
        for i in fronts[-1]:
            for j in edges[i]:
                count[j] -= 1
                if count[j] == 0:
                    new.append(j)
        fronts.append(new)
    assert nsga._fast_non_dominated_sort(scores, violation) == fronts[:-1]
    # A strict total order puts adjacent entries on different fronts across blocks.
    data = np.arange(529, dtype=float)[:, None]
    assert nsga._fast_non_dominated_sort(data, np.zeros(len(data))) == [[i] for i in range(529)]


@pytest.mark.parametrize("steps", [None, np.array([0.02, 0.5, 0.1])])
def test_pso_position_and_velocity_limits_match_each_dimension(steps):
    from optimizer.algorithms.pso import PSOOptimizer

    opt = PSOOptimizer([(-1, 2), (10, 10), (0, 0.1)], n_particles=12, step_size=steps,
                       rng=np.random.RandomState(17))
    opt.velocities[:] = np.linspace(-10, 10, opt.velocities.size).reshape(opt.velocities.shape)
    limit = 0.5 if steps is None else 2 * steps
    expected_v = np.clip(opt.w * opt.velocities, -limit, limit)
    expected_pos = np.clip(opt.positions + expected_v, [-1, 10, 0], [2, 10, 0.1])
    opt.update([])
    np.testing.assert_array_equal(opt.velocities, expected_v)
    np.testing.assert_array_equal(opt.positions, expected_pos)
