"""Eventos de laboratorio reproducibles; nunca representa una fuente real."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import isfinite
from random import Random
from typing import Any, Literal

from src.statistical_audit import generate_biased, generate_uniform
from src.temporal_audit import generate_sticky_uniform

Scenario = Literal["uniform", "biased", "dependent"]


@dataclass(frozen=True)
class GenerationConfig:
    seed: int
    sessions: tuple[str, ...]
    events_per_session: int
    scenario: Scenario = "uniform"
    missing_rate: float = 0.0


def _check_config(config: GenerationConfig) -> None:
    if type(config.seed) is not int or type(config.events_per_session) is not int or config.events_per_session < 0:
        raise ValueError("seed must be an integer and events_per_session nonnegative")
    if (type(config.sessions) is not tuple or any(type(item) is not str or not item.strip() for item in config.sessions)
            or len(set(config.sessions)) != len(config.sessions)):
        raise ValueError("sessions must contain distinct nonempty strings")
    if config.scenario not in ("uniform", "biased", "dependent"):
        raise ValueError("unknown scenario")
    if (type(config.missing_rate) not in (int, float) or not isfinite(config.missing_rate)
            or not 0 <= config.missing_rate <= 1):
        raise ValueError("missing_rate must be finite and between 0 and 1")


def _values(config: GenerationConfig, seed: int) -> list[int]:
    count = config.events_per_session
    if count == 0:
        return []
    if config.scenario == "biased":
        return generate_biased(count, seed)
    if config.scenario == "dependent" and count >= 2:
        return generate_sticky_uniform(count, seed)
    return generate_uniform(count, seed)


def generate_events(config: GenerationConfig) -> list[dict[str, Any]]:
    """Crea sesiones ordenadas y marcas coherentes a partir de una semilla maestra."""
    _check_config(config)
    master = Random(config.seed)
    events: list[dict[str, Any]] = []
    epoch = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for session_index, session in enumerate(config.sessions):
        values = _values(config, master.getrandbits(64))
        context_rng = Random(master.getrandbits(64))
        base = epoch + timedelta(hours=session_index)
        for index, value in enumerate(values):
            revealed = base + timedelta(seconds=(index + 1) * 10)
            has_context = context_rng.random() >= config.missing_rate
            event: dict[str, Any] = {
                "event_id": f"synthetic-{session_index}-{index + 1}",
                "session_id": session,
                "sequence_number": index + 1,
                "result_at_utc": revealed.isoformat().replace("+00:00", "Z"),
                "result": value,
                "source": "synthetic",
                "observed_at_utc": (revealed - timedelta(seconds=3)).isoformat().replace("+00:00", "Z") if has_context else None,
                "available_at_utc": (revealed - timedelta(seconds=2)).isoformat().replace("+00:00", "Z") if has_context else None,
                "previous_result": values[index - 1] if index > 0 and has_context else None,
                "viewer_count": context_rng.randrange(100) if has_context else None,
                "source_version": "synthetic-v1",
            }
            events.append(event)
    return events


def inject_defects(events: Sequence[Mapping[str, Any]], defects: Mapping[int, Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Inyecta cambios deliberados en copias; no corrige ni modifica el lote original."""
    if any(type(index) is not int or not 0 <= index < len(events) for index in defects):
        raise ValueError("defect indices must refer to existing events")
    copied = [deepcopy(dict(event)) for event in events]
    for index, changes in defects.items():
        copied[index].update(deepcopy(dict(changes)))
    return copied
