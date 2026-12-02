"""Generación predefinida de contextos y etiquetas exclusivamente sintéticos."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from random import Random
from typing import Any

from src.statistical_audit import generate_biased, generate_uniform

LOW_SELECTIONS = [1] * 36
HIGH_SELECTIONS = [6] * 6 + [0] * 30


@dataclass(frozen=True)
class ContextConfig:
    experiment: str
    scenario: str
    seed: int
    count: int = 3_600
    run_id: int = 0


def _probabilities(experiment: str, group: int) -> tuple[float, ...]:
    if experiment == "E03":
        shift = 0.15 if group == 1 else -0.15
        return tuple((1 + shift if category < 18 else 1 - shift) / 36
                     for category in range(36))
    shift = 0.35 if group == 1 else -0.35
    return tuple((1 + shift if category < 6 else 1 - shift / 5) / 36
                 for category in range(36))


def generate_contextual_events(config: ContextConfig) -> list[dict[str, Any]]:
    """Fija grupos y contextos antes de sortear cualquier resultado."""
    if config.experiment not in ("E03", "E04"):
        raise ValueError("experiment must be E03 or E04")
    allowed = ("negative", "positive", "marginal_bias") if config.experiment == "E03" else ("negative", "positive")
    if config.scenario not in allowed:
        raise ValueError("unknown scenario")
    if type(config.seed) is not int or type(config.run_id) is not int or config.run_id < 0:
        raise ValueError("seed must be integer and run_id nonnegative integer")
    if type(config.count) is not int or config.count < 2 or config.count % 2:
        raise ValueError("count must be an even integer >= 2")
    master = Random(config.seed)
    order_seed, outcome_seed = master.getrandbits(64), master.getrandbits(64)
    groups = [0] * (config.count // 2) + [1] * (config.count // 2)
    Random(order_seed).shuffle(groups)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    session = f"synthetic-{config.experiment}-{config.scenario}-{config.run_id}"
    events: list[dict[str, Any]] = []
    for index, group in enumerate(groups):
        revealed = start + timedelta(seconds=(index + 1) * 10)
        event: dict[str, Any] = {
            "event_id": f"{session}-{index + 1}",
            "session_id": session,
            "sequence_number": index + 1,
            "observed_at_utc": (revealed - timedelta(seconds=3)).isoformat().replace("+00:00", "Z"),
            "available_at_utc": (revealed - timedelta(seconds=2)).isoformat().replace("+00:00", "Z"),
            "result_at_utc": revealed.isoformat().replace("+00:00", "Z"),
            "result": None,
            "source": "synthetic",
            "previous_result": None,
            "viewer_count": (12 if group == 0 else 120) if config.experiment == "E03" else None,
            "selections_1_to_36": (LOW_SELECTIONS if group == 0 else HIGH_SELECTIONS).copy()
            if config.experiment == "E04" else None,
            "source_version": "synthetic-context-v1",
            "experiment_id": config.experiment,
        }
        events.append(event)
    if config.scenario == "negative":
        results = generate_uniform(config.count, outcome_seed)
    elif config.scenario == "marginal_bias":
        results = generate_biased(config.count, outcome_seed)
    else:
        rng = Random(outcome_seed)
        results = [rng.choices(range(1, 37), weights=_probabilities(config.experiment, group))[0]
                   for group in groups]
    for event, result in zip(events, results):
        event["result"] = result
    return events
