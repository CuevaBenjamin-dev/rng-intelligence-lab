"""Corridas y presentación compartidas de E03/E04 sintéticos."""

from dataclasses import dataclass
from random import Random

from src.contextual_audit import permutation_test, prepare_sample
from src.contextual_simulation import ContextConfig, generate_contextual_events
from src.data_pipeline import run_pipeline
from src.experiment_e02 import wilson_interval

RUNS = 100
OBSERVATIONS = 3_600
PERMUTATIONS = 199
FAMILY_ALPHA = 0.05
TEST_ALPHA = FAMILY_ALPHA / 2
SEEDS = {
    ("E03", "negative"): 2026120301,
    ("E03", "positive"): 2026120302,
    ("E03", "marginal_bias"): 2026120303,
    ("E04", "negative"): 2026120401,
    ("E04", "positive"): 2026120402,
}


@dataclass(frozen=True)
class ScenarioSummary:
    experiment: str
    scenario: str
    seed: int
    runs: int
    observations_per_run: int
    permutations: int
    rejections: int
    wilson_95: tuple[float, float]
    mean_cramers_v: float
    excluded: int
    frequencies_by_group: tuple[tuple[int, ...], tuple[int, ...]]

    @property
    def rejection_rate(self) -> float:
        return self.rejections / self.runs


def run_scenario(experiment: str, scenario: str, *, runs: int = RUNS,
                 observations: int = OBSERVATIONS, permutations: int = PERMUTATIONS,
                 seed: int | None = None) -> ScenarioSummary:
    if (experiment, scenario) not in SEEDS:
        raise ValueError("unknown experiment/scenario")
    if type(runs) is not int or runs < 1 or type(permutations) is not int or permutations < 1:
        raise ValueError("runs and permutations must be positive integers")
    if type(observations) is not int or observations < 2 or observations % 2:
        raise ValueError("observations must be an even integer >= 2")
    actual_seed = SEEDS[(experiment, scenario)] if seed is None else seed
    if type(actual_seed) is not int:
        raise ValueError("seed must be an integer")
    master = Random(actual_seed)
    aggregate = [[0] * 36 for _ in range(2)]
    rejections = 0
    effect_sum = 0.0
    excluded = 0
    for run_id in range(runs):
        generation_seed, permutation_seed = master.getrandbits(64), master.getrandbits(64)
        events = generate_contextual_events(ContextConfig(experiment, scenario, generation_seed,
                                                          observations, run_id))
        sample = prepare_sample(run_pipeline(events), experiment)
        if len(sample.indices) != observations:
            raise RuntimeError("a predefined synthetic event was excluded")
        result = permutation_test(sample.groups, sample.results, permutation_seed, permutations)
        rejections += result.p_value <= TEST_ALPHA
        effect_sum += result.cramers_v
        excluded += sample.excluded
        for group in (0, 1):
            for category, count in enumerate(result.table[group]):
                aggregate[group][category] += count
    return ScenarioSummary(experiment, scenario, actual_seed, runs, observations, permutations,
                           rejections, wilson_interval(rejections, runs), effect_sum / runs,
                           excluded, (tuple(aggregate[0]), tuple(aggregate[1])))


def show_results(experiment: str) -> None:
    scenarios = ("negative", "positive", "marginal_bias") if experiment == "E03" else ("negative", "positive")
    print(f"{experiment} | CONTROL CONTEXTUAL SINTÉTICO | sin datos del cliente")
    print(f"{RUNS} corridas × {OBSERVATIONS} eventos por escenario; {PERMUTATIONS} permutaciones; "
          f"α familiar={FAMILY_ALPHA}, Bonferroni por contraste={TEST_ALPHA}")
    for scenario in scenarios:
        result = run_scenario(experiment, scenario)
        print(f"{scenario}: seed={result.seed}, rechazos={result.rejections}/{result.runs}, "
              f"tasa={result.rejection_rate:.3f}, Wilson95={result.wilson_95}, "
              f"V medio={result.mean_cramers_v:.4f}, excluidos={result.excluded}")
        for group, frequencies in enumerate(result.frequencies_by_group):
            print(f"  grupo {group}, n={sum(frequencies)}, frecuencias 1..36={list(frequencies)}")
    print("Asociación sintética no demuestra causalidad ni comportamiento del cliente; "
          "resolución Monte Carlo=0.005.")
