"""Contraste condicional de asociación para controles contextuales sintéticos."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import sqrt
from random import Random

from src.data_pipeline import PipelineResult

CATEGORIES = 36


@dataclass(frozen=True)
class AuditSample:
    indices: tuple[int, ...]
    groups: tuple[int, ...]
    results: tuple[int, ...]
    excluded: int


@dataclass(frozen=True)
class AssociationResult:
    table: tuple[tuple[int, ...], tuple[int, ...]]
    statistic: float
    cramers_v: float
    extreme_permutations: int
    permutations: int
    p_value: float


def _check_integer(value: int, name: str, minimum: int = 0) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


def context_group(event: dict, experiment: str) -> int | None:
    """Clasifica solo los dos contextos fijados en E03/E04, nunca la etiqueta."""
    if experiment == "E03":
        value = event.get("viewer_count")
        if type(value) is not int:
            return None
        return 0 if value == 12 else 1 if value == 120 else None
    if experiment == "E04":
        values = event.get("selections_1_to_36")
        if (type(values) is not list or len(values) != CATEGORIES
                or any(type(value) is not int or value < 0 for value in values)):
            return None
        total = sum(values)
        if total == 0:
            return None
        concentration = max(values) / total
        return 0 if concentration < 1 / 12 else 1
    raise ValueError("experiment must be E03 or E04")


def prepare_sample(pipeline: PipelineResult, experiment: str) -> AuditSample:
    """Usa índices originales; el contexto se admite solo por protocolo sintético."""
    if experiment not in ("E03", "E04"):
        raise ValueError("experiment must be E03 or E04")
    indices: list[int] = []
    groups: list[int] = []
    results: list[int] = []
    for row in pipeline.rows:
        if row.quarantined:
            continue
        event = row.normalized
        if (event["source"] != "synthetic" or event["observed_at_utc"] is None
                or event["available_at_utc"] is None):
            continue
        group = context_group(event, experiment)
        if group is None:
            continue
        indices.append(row.index)
        groups.append(group)
        results.append(row.label)
    return AuditSample(tuple(indices), tuple(groups), tuple(results),
                       len(pipeline.rows) - len(indices))


def contingency(groups: Sequence[int], results: Sequence[int]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    if len(groups) != len(results) or not groups:
        raise ValueError("groups and results must have equal nonzero length")
    counts = [[0] * CATEGORIES for _ in range(2)]
    for group, result in zip(groups, results):
        if type(group) is not int or group not in (0, 1):
            raise ValueError("groups must be 0 or 1")
        if type(result) is not int or not 1 <= result <= CATEGORIES:
            raise ValueError("results must be integers from 1 to 36")
        counts[group][result - 1] += 1
    if not all(sum(row) for row in counts):
        raise ValueError("both groups must be nonempty")
    return tuple(counts[0]), tuple(counts[1])


def pearson_statistic(table: Sequence[Sequence[int]]) -> float:
    if (len(table) != 2 or any(len(row) != CATEGORIES for row in table)
            or any(type(value) is not int or value < 0 for row in table for value in row)):
        raise ValueError("table must contain two rows of 36 nonnegative integer counts")
    row_totals = [sum(row) for row in table]
    if not all(row_totals):
        raise ValueError("both groups must be nonempty")
    total = sum(row_totals)
    statistic = 0.0
    for category in range(CATEGORIES):
        column = table[0][category] + table[1][category]
        if column == 0:
            continue
        for group in (0, 1):
            expected = row_totals[group] * column / total
            statistic += (table[group][category] - expected) ** 2 / expected
    return statistic


def cramers_v(table: Sequence[Sequence[int]]) -> float:
    total = sum(sum(row) for row in table)
    return sqrt(pearson_statistic(table) / total)


def permuted_table(groups: Sequence[int], results: Sequence[int], rng: Random) -> tuple[tuple[int, ...], tuple[int, ...]]:
    shuffled = list(groups)
    rng.shuffle(shuffled)
    return contingency(shuffled, results)


def permutation_test(groups: Sequence[int], results: Sequence[int], seed: int,
                     permutations: int = 199) -> AssociationResult:
    _check_integer(seed, "seed")
    _check_integer(permutations, "permutations", 1)
    table = contingency(groups, results)
    observed = pearson_statistic(table)
    rng = Random(seed)
    extreme = 0
    for _ in range(permutations):
        shuffled = permuted_table(groups, results, rng)
        extreme += pearson_statistic(shuffled) >= observed - 1e-12
    return AssociationResult(table, observed, sqrt(observed / len(groups)),
                             extreme, permutations, (extreme + 1) / (permutations + 1))
