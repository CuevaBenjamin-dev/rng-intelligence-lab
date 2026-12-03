"""Comparación descriptiva e inferencial de dos ventanas sintéticas fijas."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from src.contextual_audit import contingency, pearson_statistic, permutation_test
from src.data_pipeline import PipelineResult

Calibration = Literal["iid", "descriptive"]


@dataclass(frozen=True)
class WindowSample:
    cutoff: int
    original_total: int
    session_id: str
    indices: tuple[tuple[int, ...], tuple[int, ...]]
    values: tuple[tuple[int, ...], tuple[int, ...]]
    excluded: tuple[int, int]

    @property
    def effective(self) -> tuple[int, int]:
        return len(self.values[0]), len(self.values[1])


@dataclass(frozen=True)
class DriftResult:
    sample: WindowSample
    table: tuple[tuple[int, ...], tuple[int, ...]]
    statistic: float
    p_value: float | None
    cramers_v: float | None
    total_variation: float
    extreme_permutations: int | None
    permutations: int | None
    calibration: Calibration

    @property
    def rejects(self) -> bool | None:
        return None if self.p_value is None else self.p_value <= 0.05


def prepare_windows(pipeline: PipelineResult, cutoff: int) -> WindowSample:
    """Corta por índice original; nunca recompone ventanas tras cuarentena."""
    rows = pipeline.rows
    if type(cutoff) is not int or not 0 < cutoff < len(rows):
        raise ValueError("cutoff must split the original nonempty batch")
    sessions = set()
    for row in rows:
        event = row.original
        session = event.get("session_id") if isinstance(event, Mapping) else None
        if type(session) is not str or not session.strip():
            raise ValueError("all original rows need a valid session_id")
        sessions.add(session)
    if len(sessions) != 1:
        raise ValueError("E05 never combines sessions")
    indices: list[list[int]] = [[], []]
    values: list[list[int]] = [[], []]
    excluded = [0, 0]
    for row in rows:
        window = 0 if row.index < cutoff else 1
        if row.quarantined:
            excluded[window] += 1
        else:
            indices[window].append(row.index)
            values[window].append(row.label)
    return WindowSample(cutoff, len(rows), sessions.pop(),
                        (tuple(indices[0]), tuple(indices[1])),
                        (tuple(values[0]), tuple(values[1])),
                        (excluded[0], excluded[1]))


def total_variation(table: Sequence[Sequence[int]]) -> float:
    """Distancia entre distribuciones empíricas, definida con ambas filas no vacías."""
    pearson_statistic(table)  # reutiliza la validación de la tabla 2×36
    left, right = sum(table[0]), sum(table[1])
    return 0.5 * sum(abs(a / left - b / right) for a, b in zip(table[0], table[1]))


def audit_windows(sample: WindowSample, *, calibration: Calibration = "descriptive",
                  seed: int | None = None, permutations: int = 199) -> DriftResult:
    """Permuta solo cuando el diseño declara intercambio iid defendible."""
    if calibration not in ("iid", "descriptive"):
        raise ValueError("calibration must be iid or descriptive")
    groups = (0,) * len(sample.values[0]) + (1,) * len(sample.values[1])
    values = sample.values[0] + sample.values[1]
    table = contingency(groups, values)
    statistic = pearson_statistic(table)
    variation = total_variation(table)
    categories_observed = sum(table[0][i] + table[1][i] > 0 for i in range(36))
    effect = (statistic / len(values)) ** 0.5 if categories_observed >= 2 else None
    if calibration == "descriptive":
        return DriftResult(sample, table, statistic, None, effect, variation,
                           None, None, calibration)
    if sample.excluded != (0, 0):
        raise ValueError("iid calibration requires complete predefined windows")
    if type(seed) is not int:
        raise ValueError("iid calibration requires an integer seed")
    test = permutation_test(groups, values, seed, permutations)
    return DriftResult(sample, table, statistic, test.p_value, effect, variation,
                       test.extreme_permutations, permutations, calibration)
