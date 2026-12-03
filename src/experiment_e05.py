"""E05: calibración sintética de un contraste marginal entre dos periodos fijos."""

from dataclasses import dataclass
from random import Random

from src.data_pipeline import run_pipeline
from src.drift_audit import DriftResult, audit_windows, prepare_windows
from src.drift_simulation import DriftConfig, SCENARIOS, generate_drift_events
from src.experiment_e02 import wilson_interval

RUNS = 100
OBSERVATIONS = 3_600
PERMUTATIONS = 199
ALPHA = 0.05
SEEDS = {
    "uniform": 2026120501,
    "stationary_bias": 2026120502,
    "abrupt": 2026120503,
    "gradual": 2026120504,
    "dependent_stationary": 2026120505,
}


@dataclass(frozen=True)
class RunMetrics:
    statistic: float
    p_value: float | None
    cramers_v: float | None
    total_variation: float
    effective: tuple[int, int]
    excluded: tuple[int, int]


@dataclass(frozen=True)
class ScenarioSummary:
    scenario: str
    seed: int
    runs: int
    observations_per_run: int
    permutations: int | None
    rejections: int | None
    wilson_95: tuple[float, float] | None
    mean_cramers_v: float | None
    mean_total_variation: float
    mean_statistic: float
    frequencies_by_window: tuple[tuple[int, ...], tuple[int, ...]]
    excluded: tuple[int, int]
    run_metrics: tuple[RunMetrics, ...]

    @property
    def rejection_rate(self) -> float | None:
        return None if self.rejections is None else self.rejections / self.runs


def _metrics(result: DriftResult) -> RunMetrics:
    return RunMetrics(result.statistic, result.p_value, result.cramers_v,
                      result.total_variation, result.sample.effective, result.sample.excluded)


def run_scenario(scenario: str, *, runs: int = RUNS, observations: int = OBSERVATIONS,
                 permutations: int = PERMUTATIONS, seed: int | None = None) -> ScenarioSummary:
    if scenario not in SEEDS:
        raise ValueError("unknown scenario")
    if type(runs) is not int or runs < 1 or type(permutations) is not int or permutations < 1:
        raise ValueError("runs and permutations must be positive integers")
    if type(observations) is not int or observations < 2 or observations % 2:
        raise ValueError("observations must be an even integer >= 2")
    actual_seed = SEEDS[scenario] if seed is None else seed
    if type(actual_seed) is not int:
        raise ValueError("seed must be an integer")
    master = Random(actual_seed)
    aggregate = [[0] * 36 for _ in range(2)]
    metrics: list[RunMetrics] = []
    for run_id in range(runs):
        generation_seed, permutation_seed = master.getrandbits(64), master.getrandbits(64)
        events = generate_drift_events(DriftConfig(scenario, generation_seed, observations, run_id))
        sample = prepare_windows(run_pipeline(events), observations // 2)
        if sample.excluded != (0, 0) or sample.effective != (observations // 2,) * 2:
            raise RuntimeError("synthetic run does not satisfy the fixed complete-window protocol")
        result = audit_windows(sample, calibration="descriptive" if scenario == "dependent_stationary" else "iid",
                               seed=permutation_seed if scenario != "dependent_stationary" else None,
                               permutations=permutations)
        metrics.append(_metrics(result))
        for window in (0, 1):
            for category, count in enumerate(result.table[window]):
                aggregate[window][category] += count
    inferential = scenario != "dependent_stationary"
    rejections = sum(item.p_value <= ALPHA for item in metrics) if inferential else None
    effects = [item.cramers_v for item in metrics if item.cramers_v is not None]
    return ScenarioSummary(
        scenario, actual_seed, runs, observations, permutations if inferential else None,
        rejections, wilson_interval(rejections, runs) if inferential else None,
        sum(effects) / len(effects) if effects else None,
        sum(item.total_variation for item in metrics) / runs,
        sum(item.statistic for item in metrics) / runs,
        (tuple(aggregate[0]), tuple(aggregate[1])), (0, 0), tuple(metrics),
    )


def main() -> None:
    print("E05 | CAMBIO MARGINAL SINTÉTICO | sin datos del cliente")
    print(f"{RUNS} corridas × {OBSERVATIONS} eventos; corte original={OBSERVATIONS // 2}; "
          f"{PERMUTATIONS} permutaciones iid; α={ALPHA}")
    for scenario in SCENARIOS:
        summary = run_scenario(scenario)
        first = summary.run_metrics[0]
        print(f"{scenario}: seed={summary.seed}, rechazos={summary.rejections}/{summary.runs} "
              f"si aplica, tasa={summary.rejection_rate}, Wilson95={summary.wilson_95}, "
              f"V medio={summary.mean_cramers_v}, TV media={summary.mean_total_variation:.4f}, "
              f"Pearson medio={summary.mean_statistic:.3f}, exclusiones={summary.excluded}")
        print(f"  primera corrida: Pearson={first.statistic:.3f}, p={first.p_value}, "
              f"V={first.cramers_v}, TV={first.total_variation:.4f}, "
              f"denominadores={first.effective}")
        for window, counts in enumerate(summary.frequencies_by_window):
            print(f"  ventana {window}, n={sum(counts)}, frecuencias 1..36={list(counts)}")
    print("El control dependiente es solo descriptivo; E05 no prueba concept drift "
          "condicional ni comportamiento del cliente.")


if __name__ == "__main__":
    main()
