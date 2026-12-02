"""Reporte descriptivo y serializable de calidad del lote sintético."""

from collections import Counter
from collections.abc import Mapping
from typing import Any

from src.data_contract import OPTIONAL_FIELDS
from src.data_pipeline import PipelineResult, PipelineRow
from src.statistical_audit import frequencies
from src.synthetic_events import GenerationConfig
from src.temporal_audit import adjacent_repeat_count


def _session(row: PipelineRow) -> str | None:
    if isinstance(row.original, Mapping):
        value = row.original.get("session_id")
        if type(value) is str and value.strip():
            return value
    return None


def quality_report(pipeline: PipelineResult, config: GenerationConfig | None = None) -> dict[str, Any]:
    """Resume incidencias, faltantes y estadísticas; sin valores p ni inferencia."""
    rows = pipeline.rows
    total = len(rows)
    valid = [row for row in rows if not row.quarantined]
    issue_codes = Counter(issue.code for issue in pipeline.validation.issues)
    issue_fields = Counter(issue.field for issue in pipeline.validation.issues)
    missing = {
        field: sum(not isinstance(row.original, Mapping) or row.original.get(field) is None for row in rows)
        for field in sorted(OPTIONAL_FIELDS)
    }
    valid_nonnull = {
        field: sum(row.normalized[field] is not None for row in valid)
        for field in sorted(OPTIONAL_FIELDS)
    }
    absolute = {number: 0 for number in range(1, 37)}
    if valid:
        absolute, _ = frequencies(row.label for row in valid)
    sessions: dict[str, dict[str, int]] = {}
    without_session = {"processed": 0, "valid": 0, "invalid": 0, "sequence_gaps": 0, "order_issues": 0}
    last_valid: dict[str, PipelineRow] = {}
    gaps: list[dict[str, Any]] = []
    for row in rows:
        session = _session(row)
        summary = (sessions.setdefault(session, {"processed": 0, "valid": 0, "invalid": 0,
                                                "sequence_gaps": 0, "order_issues": 0})
                   if session is not None else without_session)
        summary["processed"] += 1
        summary["invalid" if row.quarantined else "valid"] += 1
        summary["order_issues"] += sum(issue.code in ("SEQUENCE_ORDER", "TIME_ORDER", "DUPLICATE_POSITION")
                                       for issue in row.issues)
        if row.quarantined:
            continue
        if session is None:
            raise RuntimeError("structurally valid row has no session")
        prior = last_valid.get(session)
        if prior is not None:
            skipped = row.normalized["sequence_number"] - prior.normalized["sequence_number"] - 1
            if skipped > 0:
                summary["sequence_gaps"] += skipped
                gaps.append({"session_id": session, "after_index": prior.index, "before_index": row.index, "missing_positions": skipped})
        last_valid[session] = row

    pair_count = 0
    repeat_count = 0
    for left, right in zip(rows, rows[1:]):
        if (not left.quarantined and not right.quarantined
                and left.normalized["session_id"] == right.normalized["session_id"]
                and right.normalized["sequence_number"] == left.normalized["sequence_number"] + 1):
            pair_count += 1
            repeat_count += adjacent_repeat_count([left.label, right.label])
    eligibility = Counter(finding.code for finding in pipeline.validation.eligibility)
    excluded_previous = sum(
        row.normalized["previous_result"] is not None and row.candidate_before_result["previous_result"] is None
        for row in valid
    )
    previous_present_valid = valid_nonnull["previous_result"]
    return {
        "processed": total,
        "valid": len(valid),
        "invalid": total - len(valid),
        "validity_rate": len(valid) / total if total else None,
        "rate_denominator": total,
        "issue_count": len(pipeline.validation.issues),
        "issues_by_code": dict(sorted(issue_codes.items())),
        "issues_by_field": dict(sorted(issue_fields.items())),
        "duplicate_or_conflict_issues": {code: issue_codes[code] for code in ("DUPLICATE_ID", "DUPLICATE_POSITION", "LABEL_CONFLICT", "DUPLICATE_CONFLICT")},
        "original_missing_by_optional_field": missing,
        "original_presence_by_optional_field": {
            field: {"present": total - count, "denominator": total} for field, count in missing.items()
        },
        "valid_nonnull_by_optional_field": {
            field: {"present": count, "denominator": len(valid)} for field, count in valid_nonnull.items()
        },
        "previous_result_excluded_by_eligibility": excluded_previous,
        "previous_result_eligibility": {
            "eligible": previous_present_valid - excluded_previous,
            "denominator_valid_nonnull": previous_present_valid,
        },
        "historical_eligibility_by_code": dict(sorted(eligibility.items())),
        "result_frequencies": {str(number): absolute[number] for number in range(1, 37)},
        "result_frequency_denominator": len(valid),
        "sessions": dict(sorted(sessions.items())),
        "rows_without_valid_session": without_session,
        "sequence_gaps": gaps,
        "adjacent_valid_pair_count": pair_count,
        "adjacent_repeat_count": repeat_count,
        "adjacent_repeat_rate": repeat_count / pair_count if pair_count else None,
        "generation": None if config is None else {
            "seed": config.seed, "sessions": list(config.sessions),
            "events_per_session": config.events_per_session,
            "scenario": config.scenario, "missing_rate": config.missing_rate,
        },
        "limitations": [
            "Solo datos declarados sintéticos; su origen no se certifica.",
            "Los campos contextuales distintos de previous_result no se habilitan como candidatos.",
            "Las frecuencias y repeticiones son descriptivas; no se calculan valores p.",
            "Los pares requieren filas adyacentes válidas en el lote, misma sesión y secuencia contigua.",
            "Los parámetros de generación informados son metadatos declarados por quien llama al reporte.",
        ],
    }
