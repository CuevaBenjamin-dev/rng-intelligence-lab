"""Perfil preliminar y estrictamente sintético del contrato de eventos."""

REQUIRED_FIELDS = frozenset({
    "event_id", "session_id", "sequence_number", "result_at_utc", "result", "source"
})
OPTIONAL_FIELDS = frozenset({
    "observed_at_utc", "available_at_utc", "viewer_count", "participant_count",
    "selections_1_to_36", "previous_result", "elapsed_seconds",
    "source_version", "experiment_id",
})
CONTEXT_FIELDS = frozenset({
    "viewer_count", "participant_count", "selections_1_to_36",
    "previous_result", "elapsed_seconds",
})
ALL_FIELDS = REQUIRED_FIELDS | OPTIONAL_FIELDS
SOURCE = "synthetic"
