"""Métricas probabilísticas estrictas para etiquetas sintéticas 1..36."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import inf, isfinite, log

TOLERANCE = 1e-10
BIN_EDGES = (0.0, 0.05, 0.10, 0.20, 1.0)


@dataclass(frozen=True)
class CalibrationBin:
    lower: float
    upper: float
    count: int
    mean_confidence: float | None
    accuracy: float | None


@dataclass(frozen=True)
class MetricSummary:
    count: int
    log_loss: float
    brier: float
    top1: float
    calibration: tuple[CalibrationBin, ...]


def validate_probabilities(probabilities: Sequence[float]) -> tuple[float, ...]:
    if (not isinstance(probabilities, (tuple, list)) or len(probabilities) != 36
            or any(type(value) not in (int, float) or value < 0 or value > 1
                   or not isfinite(value) for value in probabilities)):
        raise ValueError("exactly 36 finite probabilities in [0, 1] are required")
    if abs(sum(probabilities) - 1.0) > TOLERANCE:
        raise ValueError("probabilities must sum to one within 1e-10")
    return tuple(probabilities)


def score_predictions(labels: Sequence[int], predictions: Sequence[Sequence[float]]) -> MetricSummary:
    if (not isinstance(labels, (tuple, list)) or not isinstance(predictions, (tuple, list))
            or not labels or len(labels) != len(predictions)):
        raise ValueError("nonempty labels and predictions must have equal lengths")
    loss = brier = correct = 0.0
    bin_counts = [0] * 4
    confidence_sums = [0.0] * 4
    correct_sums = [0] * 4
    for label, vector in zip(labels, predictions):
        if type(label) is not int or not 1 <= label <= 36:
            raise ValueError("labels must be integers 1..36")
        values = validate_probabilities(vector)
        truth_probability = values[label - 1]
        loss += -log(truth_probability) if truth_probability else inf
        brier += sum((value - (1 if index == label - 1 else 0)) ** 2
                     for index, value in enumerate(values))
        confidence = max(values)
        top = values.index(confidence) + 1  # category-minimum deterministic tie
        hit = int(top == label)
        correct += hit
        bin_index = next(index for index in range(4)
                         if confidence < BIN_EDGES[index + 1] or index == 3)
        bin_counts[bin_index] += 1
        confidence_sums[bin_index] += confidence
        correct_sums[bin_index] += hit
    count = len(labels)
    bins = tuple(CalibrationBin(BIN_EDGES[i], BIN_EDGES[i + 1], bin_counts[i],
                                confidence_sums[i] / bin_counts[i] if bin_counts[i] else None,
                                correct_sums[i] / bin_counts[i] if bin_counts[i] else None)
                 for i in range(4))
    return MetricSummary(count, loss / count, brier / count, correct / count, bins)
