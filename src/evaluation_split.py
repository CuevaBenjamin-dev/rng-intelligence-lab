"""Particiones cronológicas por posición original, sin recomponer cuarentenas."""

from collections.abc import Mapping
from dataclasses import dataclass

from src.data_pipeline import PipelineResult, PipelineRow


@dataclass(frozen=True)
class EvaluationSplit:
    boundaries: tuple[int, int, int]
    train: tuple[PipelineRow, ...]
    validation: tuple[PipelineRow, ...]
    test: tuple[PipelineRow, ...]
    excluded: tuple[int, int, int]

    @property
    def effective(self) -> tuple[int, int, int]:
        return len(self.train), len(self.validation), len(self.test)


def split_pipeline(pipeline: PipelineResult, train_end: int, validation_end: int,
                   *, require_complete: bool = False) -> EvaluationSplit:
    """Fija límites sobre el lote original; exige una sola sesión conocida."""
    rows = pipeline.rows
    total = len(rows)
    if (type(train_end) is not int or type(validation_end) is not int
            or not 0 < train_end < validation_end < total):
        raise ValueError("split needs three nonempty original segments")
    if type(require_complete) is not bool:
        raise ValueError("require_complete must be boolean")
    sessions: set[str] = set()
    for row in rows:
        session = row.original.get("session_id") if isinstance(row.original, Mapping) else None
        if type(session) is not str or not session.strip():
            raise ValueError("one valid original session is required")
        sessions.add(session)
    if len(sessions) != 1:
        raise ValueError("one valid original session is required")
    parts: list[list[PipelineRow]] = [[], [], []]
    excluded = [0, 0, 0]
    for row in rows:
        part = 0 if row.index < train_end else 1 if row.index < validation_end else 2
        if row.quarantined:
            excluded[part] += 1
        else:
            parts[part].append(row)
    if require_complete and any(excluded):
        raise ValueError("complete synthetic run required; fixed cuts cannot move")
    return EvaluationSplit((train_end, validation_end, total),
                           tuple(parts[0]), tuple(parts[1]), tuple(parts[2]),
                           tuple(excluded))
