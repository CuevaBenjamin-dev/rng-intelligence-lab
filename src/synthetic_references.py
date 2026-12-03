"""Referencias probabilísticas congeladas; ajuste exclusivo con entrenamiento."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from typing import Literal

from src.probability_metrics import validate_probabilities

Kind = Literal["uniform", "global", "conditional"]
GROUPS = ("A", "B")


def _labels(labels: Sequence[int]) -> None:
    if not isinstance(labels, (list, tuple)) or any(type(x) is not int or not 1 <= x <= 36
                                                    for x in labels):
        raise ValueError("labels must be integers 1..36")


def _smoothing(value: float) -> float:
    if type(value) not in (int, float) or value <= 0:
        raise ValueError("smoothing must be finite and positive")
    try:
        converted = float(value)
    except OverflowError as exc:
        raise ValueError("smoothing must be finite and positive") from exc
    if not isfinite(converted):
        raise ValueError("smoothing must be finite and positive")
    return converted


def _frequency(labels: Sequence[int], smoothing: float) -> tuple[float, ...]:
    counts = [smoothing] * 36
    for label in labels:
        counts[label - 1] += 1
    total = sum(counts)
    if not isfinite(total):
        raise ValueError("smoothing and sample size must have finite total")
    probabilities = tuple(value / total for value in counts)
    if any(probability == 0 for probability in probabilities):
        raise ValueError("smoothing underflowed to zero probability")
    return validate_probabilities(probabilities)


@dataclass(frozen=True)
class FrozenReference:
    kind: Kind
    global_probabilities: tuple[float, ...]
    conditional_probabilities: tuple[tuple[float, ...], tuple[float, ...]] | None = None

    def predict(self, group: str) -> tuple[float, ...]:
        if group not in GROUPS or type(group) is not str:
            raise ValueError("group must be A or B")
        if self.kind == "conditional":
            if self.conditional_probabilities is None:
                raise RuntimeError("conditional reference has no fitted probabilities")
            return self.conditional_probabilities[GROUPS.index(group)]
        return self.global_probabilities


def fit_reference(kind: Kind, labels: Sequence[int], groups: Sequence[str],
                  smoothing: float = 1.0) -> FrozenReference:
    if kind not in ("uniform", "global", "conditional") or type(kind) is not str:
        raise ValueError("unknown reference")
    _labels(labels)
    smoothing = _smoothing(smoothing)
    if (not isinstance(groups, (list, tuple)) or len(groups) != len(labels)
            or any(type(group) is not str or group not in GROUPS for group in groups)):
        raise ValueError("groups must align with labels and be A/B")
    uniform = (1 / 36,) * 36
    if kind == "uniform":
        return FrozenReference(kind, uniform)
    if kind == "global":
        return FrozenReference(kind, _frequency(labels, smoothing))
    conditional = tuple(_frequency([label for label, item in zip(labels, groups)
                                    if item == group], smoothing) for group in GROUPS)
    return FrozenReference(kind, uniform, conditional)
