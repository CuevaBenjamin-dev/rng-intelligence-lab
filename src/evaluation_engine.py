"""Ajuste, selección y evaluación E06 con límites cronológicos inmutables."""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
from math import sqrt
from random import Random
from statistics import mean, stdev

from src.data_pipeline import run_pipeline
from src.evaluation_simulation import MASTER_SEEDS, SCENARIOS, SimulationBatch, SimulationConfig, generate_batch
from src.evaluation_split import EvaluationSplit, split_pipeline
from src.probability_metrics import CalibrationBin, MetricSummary, score_predictions
from src.synthetic_references import FrozenReference, Kind, fit_reference

KINDS: tuple[Kind, ...] = ("uniform", "global", "conditional")


@dataclass(frozen=True)
class FrozenEvaluation:
    references: tuple[FrozenReference, ...]
    selected: Kind
    validation_losses: tuple[float, ...]
    training_indices: tuple[int, ...]
    validation_indices: tuple[int, ...]
    session_id: str
    boundaries: tuple[int, int, int]
    training_event_ids: tuple[str, ...]
    validation_event_ids: tuple[str, ...]
    fit_fingerprint: str


@dataclass(frozen=True)
class RunResult:
    selected: Kind
    metrics: dict[str, MetricSummary]
    test_indices: tuple[int, ...]
    excluded: tuple[int, int, int]
    validation_losses: tuple[float, ...]


@dataclass(frozen=True)
class NumericSummary:
    mean: float
    sd: float


@dataclass(frozen=True)
class PairedSummary:
    mean: float
    sd: float
    interval_95: tuple[float, float]


@dataclass(frozen=True)
class ScenarioSummary:
    scenario: str
    seed: int
    runs: int
    observations_per_run: int
    effective_test: int
    exclusions: tuple[int, int, int]
    selected_counts: dict[str, int]
    metric_summaries: dict[str, dict[str, NumericSummary]]
    calibration: dict[str, tuple[CalibrationBin, ...]]
    paired_log_loss: dict[str, PairedSummary]
    run_results: tuple[RunResult, ...]


def _groups(rows: tuple, groups: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(groups[row.index] for row in rows)


def _labels(rows: tuple) -> tuple[int, ...]:
    return tuple(row.label for row in rows)


def _fit_identity(split: EvaluationSplit, groups: tuple[str, ...]) -> tuple[str, tuple[str, ...], tuple[str, ...], str]:
    """Fingerprint only train/validation inputs; never read test labels or groups."""
    if not split.train or not split.validation:
        raise ValueError("train and validation must be nonempty")
    fitted_rows = (*split.train, *split.validation)
    if len(groups) != split.boundaries[2] or any(
            type(groups[row.index]) is not str or groups[row.index] not in ("A", "B")
            for row in fitted_rows):
        raise ValueError("training/validation groups must align with original indices")
    sessions = {row.normalized["session_id"] for row in fitted_rows}
    if len(sessions) != 1:
        raise ValueError("one fitted session is required")
    session = sessions.pop()
    train_ids = tuple(row.normalized["event_id"] for row in split.train)
    validation_ids = tuple(row.normalized["event_id"] for row in split.validation)
    payload = {
        "session_id": session,
        "boundaries": split.boundaries,
        "train": [(row.index, row.normalized["event_id"], row.normalized["sequence_number"],
                   row.label, groups[row.index]) for row in split.train],
        "validation": [(row.index, row.normalized["event_id"], row.normalized["sequence_number"],
                        row.label, groups[row.index]) for row in split.validation],
    }
    fingerprint = sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
                                   ensure_ascii=True).encode("utf-8")).hexdigest()
    return session, train_ids, validation_ids, fingerprint


def fit_and_select(split: EvaluationSplit, groups: tuple[str, ...]) -> FrozenEvaluation:
    if any(split.excluded):
        raise ValueError("complete synthetic run required for probabilistic evaluation")
    session, train_ids, validation_ids, fingerprint = _fit_identity(split, groups)
    labels = _labels(split.train)
    train_groups = _groups(split.train, groups)
    references = tuple(fit_reference(kind, labels, train_groups) for kind in KINDS)
    validation_labels = _labels(split.validation)
    validation_groups = _groups(split.validation, groups)
    losses = tuple(score_predictions(validation_labels,
                                     tuple(ref.predict(group) for group in validation_groups)).log_loss
                   for ref in references)
    selected = KINDS[min(range(len(KINDS)), key=lambda index: (losses[index], index))]
    return FrozenEvaluation(references, selected, losses,
                            tuple(row.index for row in split.train),
                            tuple(row.index for row in split.validation), session,
                            split.boundaries, train_ids, validation_ids, fingerprint)


def evaluate_frozen(frozen: FrozenEvaluation, split: EvaluationSplit,
                    groups: tuple[str, ...]) -> RunResult:
    if any(split.excluded):
        raise ValueError("complete synthetic run required for probabilistic evaluation")
    session, train_ids, validation_ids, fingerprint = _fit_identity(split, groups)
    if (split.boundaries != frozen.boundaries or session != frozen.session_id
            or train_ids != frozen.training_event_ids
            or validation_ids != frozen.validation_event_ids
            or fingerprint != frozen.fit_fingerprint
            or tuple(row.index for row in split.train) != frozen.training_indices
            or tuple(row.index for row in split.validation) != frozen.validation_indices):
        raise ValueError("frozen procedure belongs to different fitting inputs")
    if not split.test:
        raise ValueError("test must be nonempty")
    labels, test_groups = _labels(split.test), _groups(split.test, groups)
    if any(type(group) is not str or group not in ("A", "B") for group in test_groups):
        raise ValueError("test groups must be A/B")
    metrics = {kind: score_predictions(labels, tuple(ref.predict(group) for group in test_groups))
               for kind, ref in zip(KINDS, frozen.references)}
    metrics["selected"] = metrics[frozen.selected]
    return RunResult(frozen.selected, metrics, tuple(row.index for row in split.test),
                     split.excluded, frozen.validation_losses)


def evaluate_batch(batch: SimulationBatch) -> RunResult:
    if (len(batch.groups) != len(batch.events)
            or any(type(group) is not str or group not in ("A", "B") for group in batch.groups)):
        raise ValueError("group metadata and event count disagree")
    # The abstract group is pre-event metadata, so its shared timestamps need evidence.
    for event in batch.events:
        if not isinstance(event, dict):
            raise ValueError("abstract pre-event group requires valid prior availability")
        try:
            observed, available, revealed = (
                datetime.fromisoformat(event[field].replace("Z", "+00:00"))
                for field in ("observed_at_utc", "available_at_utc", "result_at_utc"))
            if (any(moment.tzinfo is None for moment in (observed, available, revealed))
                    or not observed <= available < revealed):
                raise ValueError("invalid pre-event timing")
        except (KeyError, AttributeError, TypeError, ValueError) as exc:
            raise ValueError("abstract pre-event group requires valid prior availability") from exc
    split = split_pipeline(run_pipeline(batch.events), batch.config.train_end,
                           batch.config.validation_end, require_complete=True)
    return evaluate_frozen(fit_and_select(split, batch.groups), split, batch.groups)


def _numeric(values: list[float]) -> NumericSummary:
    return NumericSummary(mean(values), stdev(values) if len(values) > 1 else 0.0)


def _paired(values: list[float]) -> PairedSummary:
    summary = _numeric(values)
    half = 1.96 * summary.sd / sqrt(len(values))
    return PairedSummary(summary.mean, summary.sd, (summary.mean - half, summary.mean + half))


def _aggregate_calibration(metrics: list[MetricSummary]) -> tuple[CalibrationBin, ...]:
    bins: list[CalibrationBin] = []
    for index in range(4):
        selected = [item.calibration[index] for item in metrics]
        count = sum(item.count for item in selected)
        confidence = sum(item.count * item.mean_confidence for item in selected if item.count)
        correct = sum(item.count * item.accuracy for item in selected if item.count)
        bins.append(CalibrationBin(selected[0].lower, selected[0].upper, count,
                                   confidence / count if count else None,
                                   correct / count if count else None))
    return tuple(bins)


def run_scenario(scenario: str, *, runs: int = 100, observations: int = 6_000,
                 seed: int | None = None) -> ScenarioSummary:
    if scenario not in SCENARIOS or type(runs) is not int or runs < 1:
        raise ValueError("known scenario and positive run count required")
    if type(observations) is not int or observations < 10 or observations % 10:
        raise ValueError("observations must support 60/20/20 even segments")
    actual_seed = MASTER_SEEDS[scenario] if seed is None else seed
    if type(actual_seed) is not int:
        raise ValueError("seed must be integer")
    master = Random(actual_seed)
    results = tuple(evaluate_batch(generate_batch(SimulationConfig(
        scenario, master.getrandbits(64), observations, observations * 3 // 5,
        observations * 4 // 5, run_id))) for run_id in range(runs))
    summaries = {kind: {metric: _numeric([getattr(run.metrics[kind], metric) for run in results])
                        for metric in ("log_loss", "brier", "top1")}
                 for kind in (*KINDS, "selected")}
    calibration = {kind: _aggregate_calibration([run.metrics[kind] for run in results])
                   for kind in (*KINDS, "selected")}
    selected = dict(Counter(run.selected for run in results))
    paired = {reference: _paired([run.metrics["selected"].log_loss - run.metrics[reference].log_loss
                                  for run in results]) for reference in ("uniform", "global")}
    return ScenarioSummary(scenario, actual_seed, runs, observations,
                           sum(len(run.test_indices) for run in results),
                           tuple(sum(run.excluded[i] for run in results) for i in range(3)),
                           selected, summaries, calibration, paired, results)
