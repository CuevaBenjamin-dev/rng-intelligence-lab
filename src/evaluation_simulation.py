"""Cuatro mecanismos inventados E06, con grupo abstracto previo a la etiqueta."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from random import Random
from typing import Any

from src.statistical_audit import biased_probabilities
from src.synthetic_events import GenerationConfig, generate_events

SCENARIOS = ("uniform", "stationary_bias", "context_signal", "distribution_shift")
MASTER_SEEDS = dict(zip(SCENARIOS, (2026120601, 2026120602, 2026120603, 2026120604)))
UNIFORM = (1 / 36,) * 36
BIAS_ONE = biased_probabilities()
BIAS_TWO = (BIAS_ONE[1], BIAS_ONE[0]) + BIAS_ONE[2:]
CONTEXT_A = tuple((1.25 if index < 18 else 0.75) / 36 for index in range(36))
CONTEXT_B = tuple((0.75 if index < 18 else 1.25) / 36 for index in range(36))


@dataclass(frozen=True)
class SimulationConfig:
    scenario: str
    seed: int
    count: int = 6_000
    train_end: int = 3_600
    validation_end: int = 4_800
    run_id: int = 0


@dataclass(frozen=True)
class SimulationBatch:
    events: tuple[dict[str, Any], ...]
    groups: tuple[str, ...]
    config: SimulationConfig


def mechanism_probabilities(scenario: str, group: str, position: int,
                            validation_end: int) -> tuple[float, ...]:
    if scenario not in SCENARIOS or group not in ("A", "B"):
        raise ValueError("unknown synthetic scenario or group")
    if type(position) is not int or type(validation_end) is not int or position < 0 or validation_end < 1:
        raise ValueError("invalid position or validation boundary")
    if scenario == "uniform":
        return UNIFORM
    if scenario == "stationary_bias":
        return BIAS_ONE
    if scenario == "context_signal":
        return CONTEXT_A if group == "A" else CONTEXT_B
    return BIAS_ONE if position < validation_end else BIAS_TWO


def generate_batch(config: SimulationConfig) -> SimulationBatch:
    if config.scenario not in SCENARIOS:
        raise ValueError("unknown scenario")
    if type(config.seed) is not int or type(config.run_id) is not int or config.run_id < 0:
        raise ValueError("seed and run_id must be valid integers")
    if (any(type(value) is not int for value in (config.count, config.train_end, config.validation_end))
            or not 0 < config.train_end < config.validation_end < config.count
            or any(size % 2 for size in (config.train_end, config.validation_end - config.train_end,
                                          config.count - config.validation_end))):
        raise ValueError("three positive even segments are required for A/B balance")
    master = Random(config.seed)
    scaffold_seed, group_seed, outcome_seed = (master.getrandbits(64) for _ in range(3))
    session = f"synthetic-E06-{config.scenario}-{config.run_id}"
    events = generate_events(GenerationConfig(scaffold_seed, (session,), config.count,
                                              missing_rate=1.0))
    group_rng = Random(group_seed)
    groups: list[str] = []
    boundaries = (0, config.train_end, config.validation_end, config.count)
    for start, end in zip(boundaries, boundaries[1:]):
        segment = ["A"] * ((end - start) // 2) + ["B"] * ((end - start) // 2)
        group_rng.shuffle(segment)
        groups.extend(segment)
    outcome_rng = Random(outcome_seed)
    for index, (event, group) in enumerate(zip(events, groups)):
        revealed = datetime.fromisoformat(event["result_at_utc"].replace("Z", "+00:00"))
        event["observed_at_utc"] = (revealed - timedelta(seconds=3)).isoformat().replace("+00:00", "Z")
        event["available_at_utc"] = (revealed - timedelta(seconds=2)).isoformat().replace("+00:00", "Z")
        event["result"] = outcome_rng.choices(
            range(1, 37), weights=mechanism_probabilities(config.scenario, group, index,
                                                           config.validation_end))[0]
        event["viewer_count"] = None
        event["event_id"] = f"{session}-{index + 1}"
        event["source_version"] = "synthetic-e06-v1"
        event["experiment_id"] = "E06"
    return SimulationBatch(tuple(events), tuple(groups), config)
