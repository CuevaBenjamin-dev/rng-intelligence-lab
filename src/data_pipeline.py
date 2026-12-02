"""Une validación sintética y preparación conservadora de información previa."""

from collections.abc import Sequence
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from src.data_validation import EligibilityFinding, ValidationIssue, ValidationReport, validate_events


@dataclass(frozen=True)
class PipelineRow:
    index: int
    original: Any
    normalized: dict[str, Any] | None
    issues: tuple[ValidationIssue, ...]
    eligibility: tuple[EligibilityFinding, ...]
    label: int | None
    candidate_before_result: dict[str, Any]

    @property
    def quarantined(self) -> bool:
        return self.normalized is None


@dataclass(frozen=True)
class PipelineResult:
    validation: ValidationReport
    rows: tuple[PipelineRow, ...]


def run_pipeline(events: Sequence[Any]) -> PipelineResult:
    """Conserva índices originales; no eleva contexto estructural a predictor automáticamente."""
    report = validate_events(events)
    invalid = set(report.invalid_indices)
    issues_by_index: dict[int, list[ValidationIssue]] = {}
    findings_by_index: dict[int, list[EligibilityFinding]] = {}
    for issue in report.issues:
        issues_by_index.setdefault(issue.index, []).append(issue)
    for finding in report.eligibility:
        findings_by_index.setdefault(finding.index, []).append(finding)
    valid_indices = [index for index in range(report.processed) if index not in invalid]
    if len(valid_indices) != len(report.valid_events):
        raise RuntimeError("validation report lost original index alignment")
    normalized_by_index = dict(zip(valid_indices, report.valid_events))
    rows: list[PipelineRow] = []
    for index, original in enumerate(events):
        normalized = normalized_by_index.get(index)
        findings = tuple(findings_by_index.get(index, ()))
        eligible_previous = any(f.field == "previous_result" and f.eligible for f in findings)
        rows.append(PipelineRow(
            index=index,
            original=deepcopy(original),
            normalized=deepcopy(normalized),
            issues=tuple(issues_by_index.get(index, ())),
            eligibility=findings,
            label=normalized["result"] if normalized is not None else None,
            candidate_before_result={
                "previous_result": normalized["previous_result"] if normalized is not None and eligible_previous else None,
            } if normalized is not None else {},
        ))
    return PipelineResult(report, tuple(rows))
