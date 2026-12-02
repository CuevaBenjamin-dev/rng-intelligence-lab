# Contrato preliminar de eventos — T004/T005

**Estado:** propuesta, sin datos del cliente ni esquema aprobado. Los nombres son identificadores candidatos, no afirmaciones de que el sistema los exponga. Ver [alcance](AUDIT_SCOPE.md), [protocolo](SCIENTIFIC_PROTOCOL.md) y `PROJECT_MEMORY.md` §6.

## Grano y disponibilidad temporal

Una fila representa un evento de resultado. La etiqueta `result` se conoce **a partir de** `result_at_utc`. Los campos de contexto solo pueden utilizarse como predictores si su valor y su marca de captura estaban disponibles antes de la revelación, según la perspectiva definida en el alcance. La exportación debe preservar orden, zona UTC, procedencia y versión; el identificador no debe contener información personal.

| Campo | Tipo propuesto | Obligación | Disponibilidad y regla |
|---|---|---|---|
| `event_id` | cadena no vacía | Base obligatoria | Único dentro de la fuente; identificador opaco sin datos personales |
| `result_at_utc` | fecha y hora ISO 8601 UTC | Base obligatoria | Momento de revelación; precisión y reloj por confirmar |
| `result` | entero 1..36 | Base obligatoria para fila etiquetada | Solo posterior; nunca predictor del mismo evento |
| `source` | `synthetic`, `authorized_export` o `authorized_test` | Base obligatoria | Procedencia declarada y comprobable; este repositorio solo contiene `synthetic` |
| `observed_at_utc` | fecha y hora ISO 8601 UTC o `null` | Condicional | Obligatoria cuando se usan campos previos; debe preceder a `result_at_utc` |
| `viewer_count` | entero ≥0 o `null` | Opcional | Conteo previo solo si autorizado y con tiempo comprobado |
| `participant_count` | entero ≥0 o `null` | Opcional | Conteo agregado previo, semántica por confirmar |
| `selections_1_to_36` | arreglo de 36 enteros ≥0 o `null` | Opcional | Conteos agregados previos, orden índice 0→1, 35→36; cierre por confirmar |
| `previous_result` | entero 1..36 o `null` | Opcional o derivado | Solo resultado ya revelado antes de `observed_at_utc`; preferir derivarlo de eventos ordenados |
| `elapsed_seconds` | número finito ≥0 o `null` | Opcional | Medido antes del resultado; definición y origen por confirmar |
| `source_version` | cadena no vacía o `null` | Opcional | Versión documentada de la fuente; `null` es desconocida |
| `experiment_id` | cadena no vacía o `null` | Opcional | Vincula una corrida aprobada; no identifica personas |

**Base obligatoria** describe una fila final analizable, no un mandato de recolectarla. Un evento incompleto, si se autoriza conservarlo, requiere otro estado o tabla de ingesta fuera de este contrato; nunca se convierte silenciosamente en una etiqueta.

## Validación y faltantes

- Validar tipos estrictos: booleanos no son enteros; rechazar `NaN`, infinitos, negativos y valores fuera de 1..36. `selections_1_to_36` debe tener exactamente 36 posiciones cuando no sea `null`.
- Normalizar fechas a UTC conservando el valor original y metadatos de reloj en almacenamiento autorizado. Rechazar marcas sin zona y registrar precisión, desfase e incertidumbre temporal. Exigir `observed_at_utc < result_at_utc` para variables previas; si no puede probarse, excluir esos campos de predicción.
- Exigir unicidad de `event_id` en el ámbito definido; detectar eventos duplicados por contenido y conflictos de etiqueta. Poner en cuarentena discrepancias, sin elegir arbitrariamente una versión. Verificar orden y huecos esperables solo después de conocer la frecuencia del sistema.
- `null` significa desconocido o no disponible, nunca cero. Mantener indicadores de faltante y tasas por campo, periodo, fuente y versión. No imputar con información futura ni descartar filas según el resultado. Definir antes de analizar qué campos y filas se excluyen.
- No imponer `sum(selections_1_to_36) == participant_count` hasta confirmar si cada participante puede realizar exactamente una selección, varias o ninguna. Documentar y validar la relación que el cliente confirme.
- Un valor preevento solo entra en evaluación si la evidencia de captura demuestra que estaba disponible para la perspectiva elegida antes de `result_at_utc`; de otro modo queda como dato de auditoría posterior.

## Ejemplos exclusivamente sintéticos

```json
{
  "event_id": "synthetic-0001",
  "observed_at_utc": null,
  "result_at_utc": "2026-01-01T00:00:10Z",
  "result": 17,
  "source": "synthetic",
  "viewer_count": null,
  "participant_count": null,
  "selections_1_to_36": null,
  "previous_result": null,
  "elapsed_seconds": null,
  "source_version": "synthetic-example-v1",
  "experiment_id": "example-only"
}
```

```json
{
  "event_id": "synthetic-0002",
  "observed_at_utc": "2026-01-01T00:00:20Z",
  "result_at_utc": "2026-01-01T00:00:30Z",
  "result": 4,
  "source": "synthetic",
  "viewer_count": 12,
  "participant_count": 3,
  "selections_1_to_36": null,
  "previous_result": 17,
  "elapsed_seconds": null,
  "source_version": "synthetic-example-v1",
  "experiment_id": "example-only"
}
```

Los valores son inventados para ilustrar el formato, no observaciones. En el segundo ejemplo, `previous_result` solo sería elegible si el evento 0001 se reveló antes de las 00:00:20Z. La validez real de marcas y disponibilidad debe confirmarse con el cliente.
