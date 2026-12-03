"""Corridas principales E06; solo controles de laboratorio inventados."""

from src.evaluation_engine import run_scenario
from src.evaluation_simulation import SCENARIOS


def main() -> None:
    print("E06 | EVALUACIÓN PROBABILÍSTICA SINTÉTICA | sin datos del cliente")
    print("100 corridas por escenario; 6000 eventos (3600/1200/1200); Laplace λ=1")
    for scenario in SCENARIOS:
        result = run_scenario(scenario)
        print(f"{scenario}: seed={result.seed}, corridas={result.runs}, prueba={result.effective_test}, "
              f"exclusiones={result.exclusions}, selecciones={result.selected_counts}")
        for kind, metrics in result.metric_summaries.items():
            print(f"  {kind}: log_loss={metrics['log_loss'].mean:.6f} "
                  f"(sd={metrics['log_loss'].sd:.6f}), Brier={metrics['brier'].mean:.6f} "
                  f"(sd={metrics['brier'].sd:.6f}), top1={metrics['top1'].mean:.6f} "
                  f"(sd={metrics['top1'].sd:.6f})")
        for reference, paired in result.paired_log_loss.items():
            print(f"  seleccionado - {reference}: Δlog_loss={paired.mean:.6f}, "
                  f"sd={paired.sd:.6f}, IC95 descriptivo={paired.interval_95}")
        for kind, bins in result.calibration.items():
            for item in bins:
                confidence = "null" if item.mean_confidence is None else f"{item.mean_confidence:.6f}"
                accuracy = "null" if item.accuracy is None else f"{item.accuracy:.6f}"
                print(f"  {kind} calibración top1 [{item.lower:.2f},{item.upper:.2f}"
                      f"{']' if item.upper == 1.0 else ')'}: n={item.count}, "
                      f"confianza={confidence}, acierto={accuracy}")
    print("Intervalos entre corridas; evaluación congelada. No hay evidencia del cliente.")


if __name__ == "__main__":
    main()
