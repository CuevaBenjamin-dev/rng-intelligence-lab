"""Validador local de eventos sintéticos; no habilita datos reales."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
import re
from typing import Any

from src.data_contract import ALL_FIELDS, CONTEXT_FIELDS, OPTIONAL_FIELDS, REQUIRED_FIELDS, SOURCE

_ISO_DATE_TIME = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])$"
)


@dataclass(frozen=True)
class ValidationIssue:
    index: int
    field: str
    code: str
    message: str


@dataclass(frozen=True)
class EligibilityFinding:
    index: int
    field: str
    eligible: bool
    code: str
    message: str


@dataclass(frozen=True)
class ValidationReport:
    processed: int
    valid_events: tuple[dict[str, Any], ...]
    invalid_indices: tuple[int, ...]
    issues: tuple[ValidationIssue, ...]
    eligibility: tuple[EligibilityFinding, ...]

    @property
    def valid_count(self) -> int:
        return len(self.valid_events)

    @property
    def invalid_count(self) -> int:
        return len(self.invalid_indices)


def _integer(value: Any, minimum: int, maximum: int | None = None) -> bool:
    return (type(value) is int and value >= minimum
            and (maximum is None or value <= maximum))


def _utc(value: Any) -> datetime | None:
    if type(value) is not str or not _ISO_DATE_TIME.fullmatch(value):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.utcoffset() is None:
            return None
        return parsed.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return None


def _utc_text(value: datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")


def _validate_one(event: Any, index: int) -> tuple[dict[str, Any] | None, list[ValidationIssue]]:
    issues: list[ValidationIssue] = []

    def add(field: str, code: str, message: str) -> None:
        issues.append(ValidationIssue(index, field, code, message))

    if not isinstance(event, Mapping):
        add("$", "INVALID_EVENT", "Se esperaba un objeto de evento")
        return None, issues
    for field in sorted(REQUIRED_FIELDS - event.keys()):
        add(field, "MISSING_FIELD", "Campo obligatorio ausente")
    for field in event:
        if type(field) is not str:
            add(repr(field), "INVALID_FIELD_NAME", "El nombre del campo debe ser una cadena")
        elif field not in ALL_FIELDS:
            add(field, "UNKNOWN_FIELD", "Campo no definido en el perfil sintético")
    for field in ("event_id", "session_id"):
        if field in event and (type(event[field]) is not str or not event[field].strip()):
            add(field, "INVALID_TYPE", "Se esperaba una cadena no vacía")
    if "source" in event and (type(event["source"]) is not str or event["source"] != SOURCE):
        add("source", "UNSUPPORTED_SOURCE", "Solo se aceptan eventos synthetic")
    if "sequence_number" in event and not _integer(event["sequence_number"], 0):
        add("sequence_number", "INVALID_INTEGER", "Se esperaba entero no negativo")
    if "result" in event and not _integer(event["result"], 1, 36):
        add("result", "INVALID_RESULT", "Se esperaba entero de 1 a 36")
    for field in ("viewer_count", "participant_count"):
        if event.get(field) is not None and not _integer(event[field], 0):
            add(field, "INVALID_INTEGER", "Se esperaba entero no negativo o null")
    if event.get("previous_result") is not None and not _integer(event["previous_result"], 1, 36):
        add("previous_result", "INVALID_RESULT", "Se esperaba entero de 1 a 36 o null")
    elapsed = event.get("elapsed_seconds")
    if elapsed is not None and (type(elapsed) not in (int, float)
                                or elapsed < 0 or (type(elapsed) is float and not isfinite(elapsed))):
        add("elapsed_seconds", "INVALID_NUMBER", "Se esperaba número finito no negativo o null")
    selections = event.get("selections_1_to_36")
    if selections is not None and (type(selections) is not list or len(selections) != 36
                                   or any(not _integer(value, 0) for value in selections)):
        add("selections_1_to_36", "INVALID_ARRAY", "Se esperaban 36 enteros no negativos o null")
    for field in ("source_version", "experiment_id"):
        value = event.get(field)
        if value is not None and (type(value) is not str or not value.strip()):
            add(field, "INVALID_TYPE", "Se esperaba cadena no vacía o null")

    times: dict[str, datetime] = {}
    for field in ("observed_at_utc", "available_at_utc", "result_at_utc"):
        value = event.get(field)
        if field == "result_at_utc" and value is None:
            add(field, "INVALID_TIMESTAMP", "La revelación requiere una fecha con zona")
            continue
        if value is not None:
            parsed = _utc(value)
            if parsed is None:
                add(field, "INVALID_TIMESTAMP", "Se esperaba ISO 8601 con zona horaria")
            else:
                times[field] = parsed
    if any(event.get(field) is not None for field in CONTEXT_FIELDS):
        for field in ("observed_at_utc", "available_at_utc"):
            if event.get(field) is None:
                add(field, "MISSING_CONTEXT_TIME", "El contexto requiere captura y disponibilidad")
    if (event.get("observed_at_utc") is None) != (event.get("available_at_utc") is None):
        add("available_at_utc", "INCOMPLETE_TIMES", "Las dos marcas previas deben coexistir")
    if "observed_at_utc" in times and "available_at_utc" in times:
        if times["observed_at_utc"] > times["available_at_utc"]:
            add("available_at_utc", "TEMPORAL_ORDER", "Disponibilidad anterior a captura")
    if "available_at_utc" in times and "result_at_utc" in times:
        if times["available_at_utc"] >= times["result_at_utc"]:
            add("result_at_utc", "TEMPORAL_ORDER", "Revelación no posterior a disponibilidad")
    if issues:
        return None, issues
    normalized = deepcopy(dict(event))
    for field, value in times.items():
        normalized[field] = _utc_text(value)
    for field in OPTIONAL_FIELDS:
        normalized.setdefault(field, None)
    return normalized, issues


def validate_events(events: Sequence[Any]) -> ValidationReport:
    """Valida un lote en orden; devuelve copias normalizadas y todas las incidencias."""
    if isinstance(events, (str, bytes)) or not isinstance(events, Sequence):
        raise ValueError("events must be a sequence")
    normalized_events: list[dict[str, Any] | None] = []
    event_issues: list[list[ValidationIssue]] = []
    groups: dict[tuple[str, str, str], list[int]] = {}
    positions: dict[tuple[str, str, int], list[int]] = {}
    last: dict[tuple[str, str], tuple[int, datetime, int]] = {}
    for index, event in enumerate(events):
        normalized, current = _validate_one(event, index)
        normalized_events.append(normalized)
        event_issues.append(current)
        if isinstance(event, Mapping) and type(event.get("source")) is str and event.get("source") == SOURCE:
            source, session, event_id = (event.get(key) for key in ("source", "session_id", "event_id"))
            if (type(session) is str and session.strip()
                    and type(event_id) is str and event_id.strip()):
                groups.setdefault((source, session, event_id), []).append(index)
            sequence = event.get("sequence_number")
            if type(session) is str and session.strip() and _integer(sequence, 0):
                positions.setdefault((source, session, sequence), []).append(index)

    for indices in groups.values():
        if len(indices) == 1:
            continue
        first = dict(events[indices[0]])
        first_result = first.get("result")
        label_conflict = any(
            type(events[index].get("result")) is not type(first_result)
            or events[index].get("result") != first_result
            for index in indices[1:]
        )
        content_conflict = any(dict(events[index]) != first for index in indices[1:])
        for index in indices:
            current = event_issues[index]
            current.append(ValidationIssue(index, "event_id", "DUPLICATE_ID", "Identificador repetido en la sesión"))
            if label_conflict:
                current.append(ValidationIssue(index, "result", "LABEL_CONFLICT", "Etiquetas incompatibles para el identificador"))
            elif content_conflict:
                current.append(ValidationIssue(index, "$", "DUPLICATE_CONFLICT", "Contenido divergente para el identificador"))

    for indices in positions.values():
        if len(indices) > 1:
            for index in indices:
                event_issues[index].append(ValidationIssue(
                    index, "sequence_number", "DUPLICATE_POSITION",
                    "Posición ambigua en la sesión"
                ))

    valid: list[dict[str, Any]] = []
    invalid: list[int] = []
    issues: list[ValidationIssue] = []
    eligibility: list[EligibilityFinding] = []
    for index, normalized in enumerate(normalized_events):
        current = event_issues[index]
        if normalized is not None:
            group = (normalized["source"], normalized["session_id"])
            sequence = normalized["sequence_number"]
            revealed = _utc(normalized["result_at_utc"])
            if not current and group in last:
                prior_sequence, prior_time, _ = last[group]
                if sequence <= prior_sequence:
                    current.append(ValidationIssue(index, "sequence_number", "SEQUENCE_ORDER", "Orden no creciente en la sesión"))
                if revealed < prior_time:
                    current.append(ValidationIssue(index, "result_at_utc", "TIME_ORDER", "Revelación retrocede en la sesión"))
            if not current:
                previous_result = normalized["previous_result"]
                if previous_result is not None:
                    prior = last.get(group)
                    if prior is None or prior[0] != sequence - 1:
                        code, message = "PREVIOUS_RESULT_UNVERIFIED", "No hay predecesor contiguo válido en el lote"
                    elif previous_result != prior[2]:
                        code, message = "PREVIOUS_RESULT_CONFLICT", "Contradice la etiqueta del predecesor"
                    elif normalized["observed_at_utc"] is None or prior[1] >= _utc(normalized["observed_at_utc"]):
                        code, message = "PREVIOUS_RESULT_NOT_AVAILABLE", "El predecesor no estaba revelado al capturar el contexto"
                    else:
                        code, message = "PREVIOUS_RESULT_VERIFIED", "Predecesor contiguo revelado antes de la captura"
                    eligibility.append(EligibilityFinding(index, "previous_result", code == "PREVIOUS_RESULT_VERIFIED", code, message))
                last[group] = (sequence, revealed, normalized["result"])
        if current:
            invalid.append(index)
            issues.extend(current)
        elif normalized is not None:
            valid.append(normalized)
    return ValidationReport(len(events), tuple(valid), tuple(invalid), tuple(issues), tuple(eligibility))
