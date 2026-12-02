"""Demostración descriptiva local con eventos inventados."""

import json

from src.data_pipeline import run_pipeline
from src.data_quality import quality_report
from src.synthetic_events import GenerationConfig, generate_events, inject_defects


def main() -> None:
    config = GenerationConfig(20261202, ("lab-a", "lab-b"), 6, "uniform")
    clean = generate_events(config)
    wrong_previous = clean[2]["result"] % 36 + 1
    defective = inject_defects(clean, {
        1: {"result": True},
        3: {"previous_result": wrong_previous},
        7: {"sequence_number": 1},
        9: {"viewer_count": True},
    })
    for name, events, settings in (
        ("uniforme válido", clean, config),
        ("uniforme con defectos", defective, config),
        ("sesgado válido", generate_events(GenerationConfig(20261203, ("bias",), 8, "biased")),
         GenerationConfig(20261203, ("bias",), 8, "biased")),
        ("dependiente válido", generate_events(GenerationConfig(20261204, ("sticky",), 8, "dependent")),
         GenerationConfig(20261204, ("sticky",), 8, "dependent")),
    ):
        result = quality_report(run_pipeline(events), settings)
        print(f"Escenario: {name}")
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
