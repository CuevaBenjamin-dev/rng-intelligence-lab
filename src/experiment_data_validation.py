"""Demostración local del contrato con eventos inventados."""

from src.data_validation import validate_events


def main() -> None:
    base = {
        "event_id": "synthetic-1", "session_id": "demo", "sequence_number": 1,
        "result_at_utc": "2026-01-01T00:00:10Z", "result": 17,
        "source": "synthetic",
    }
    second = {
        **base, "event_id": "synthetic-2", "sequence_number": 2,
        "observed_at_utc": "2026-01-01T00:00:20+00:00",
        "available_at_utc": "2026-01-01T00:00:21Z",
        "result_at_utc": "2026-01-01T00:00:30Z", "result": 4,
        "viewer_count": 12,
    }
    events = [base, second,
              {**second, "event_id": "synthetic-3", "sequence_number": 3, "result": True},
              {**second, "event_id": "synthetic-3", "sequence_number": 3, "result": 9},
              {**second, "event_id": "synthetic-4", "sequence_number": 4,
               "available_at_utc": "2026-01-01T00:00:31Z"}]
    report = validate_events(events)
    print("Validación sintética local | Sin datos del cliente")
    print(f"Procesados: {report.processed} | Válidos: {report.valid_count} | Inválidos: {report.invalid_count}")
    for issue in report.issues:
        print(f"Evento {issue.index}: {issue.code} ({issue.field}) — {issue.message}")


if __name__ == "__main__":
    main()
