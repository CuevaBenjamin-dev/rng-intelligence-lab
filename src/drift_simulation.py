"""Escenarios cronológicos E05 exclusivamente sintéticos."""

from dataclasses import dataclass
from random import Random
from typing import Any

from src.statistical_audit import biased_probabilities, generate_biased, generate_uniform
from src.synthetic_events import GenerationConfig, generate_events
from src.temporal_audit import generate_sticky_uniform

SCENARIOS = ("uniform", "stationary_bias", "abrupt", "gradual", "dependent_stationary")
ABRUPT_SHIFT = 0.15
GRADUAL_AMPLITUDE = 0.25


@dataclass(frozen=True)
class DriftConfig:
    scenario: str
    seed: int
    count: int = 3_600
    run_id: int = 0


def probabilities(scenario: str, position: int, count: int) -> tuple[float, ...]:
    """Distribución conocida en una posición original, antes de obtener etiquetas."""
    if scenario not in SCENARIOS:
        raise ValueError("unknown scenario")
    if (type(position) is not int or type(count) is not int or count < 2
            or count % 2 or not 0 <= position < count):
        raise ValueError("position must be within an even count >= 2")
    if scenario == "stationary_bias":
        return biased_probabilities()
    if scenario in ("uniform", "dependent_stationary"):
        return (1 / 36,) * 36
    shift = ((-ABRUPT_SHIFT if position < count // 2 else ABRUPT_SHIFT)
             if scenario == "abrupt" else
             -GRADUAL_AMPLITUDE + 2 * GRADUAL_AMPLITUDE * position / (count - 1))
    return tuple((1 + shift if category < 18 else 1 - shift) / 36
                 for category in range(36))


def generate_drift_events(config: DriftConfig) -> list[dict[str, Any]]:
    """Reutiliza eventos válidos y reemplaza etiquetas con un mecanismo fijado."""
    if config.scenario not in SCENARIOS:
        raise ValueError("unknown scenario")
    if type(config.seed) is not int or type(config.run_id) is not int or config.run_id < 0:
        raise ValueError("seed must be integer and run_id nonnegative integer")
    if type(config.count) is not int or config.count < 2 or config.count % 2:
        raise ValueError("count must be an even integer >= 2")
    master = Random(config.seed)
    scaffold_seed, outcome_seed = master.getrandbits(64), master.getrandbits(64)
    session = f"synthetic-E05-{config.scenario}-{config.run_id}"
    events = generate_events(GenerationConfig(scaffold_seed, (session,), config.count,
                                              missing_rate=1.0))
    if config.scenario == "uniform":
        values = generate_uniform(config.count, outcome_seed)
    elif config.scenario == "stationary_bias":
        values = generate_biased(config.count, outcome_seed)
    elif config.scenario == "dependent_stationary":
        values = generate_sticky_uniform(config.count, outcome_seed)
    else:
        rng = Random(outcome_seed)
        categories = range(1, 37)
        values = [rng.choices(categories, weights=probabilities(config.scenario, index,
                                                                config.count))[0]
                  for index in range(config.count)]
    for index, (event, value) in enumerate(zip(events, values)):
        event["event_id"] = f"{session}-{index + 1}"
        event["result"] = value
        event["source_version"] = "synthetic-drift-v1"
        event["experiment_id"] = "E05"
    return events
