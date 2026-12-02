# Contrato preliminar de eventos — T004/T005

**Estado:** propuesta, sin datos del cliente ni esquema aprobado. Los nombres son identificadores candidatos, no afirmaciones de que el sistema los exponga. Ver [alcance](AUDIT_SCOPE.md), [protocolo](SCIENTIFIC_PROTOCOL.md) y `PROJECT_MEMORY.md` §6.

## Grano y disponibilidad temporal

Una fila representa un evento dentro de una sesión. `observed_at_utc` es la captura del contexto; `available_at_utc` es su disponibilidad efectiva para la perspectiva autorizada; `result_at_utc` es la revelación. La etiqueta `result` se conoce a partir de esta última. Una marca compartida solo sirve si todos los campos previos no nulos comparten captura y disponibilidad verificables; de otro modo se requieren tiempos por campo en una revisión del contrato o se excluyen los ambiguos. La exportación preserva orden, UTC, procedencia y versión.

| Campo | Tipo propuesto | Obligación | Disponibilidad y regla |
|---|---|---|---|
| `event_id` | cadena no vacía | Base obligatoria | Único por (`source`, `session_id`); opaco y sin datos personales |
| `session_id` | cadena no vacía | Base obligatoria en perfil sintético | Delimita una corrida; no inferir continuidad entre sesiones |
| `sequence_number` | entero ≥0 | Base obligatoria en perfil sintético | Orden inequívoco por sesión; no exigir ausencia de huecos |
| `result_at_utc` | fecha y hora ISO 8601 con zona | Base obligatoria | Momento de revelación; normalizar a UTC; precisión y reloj por confirmar |
| `result` | entero 1..36 | Base obligatoria para fila etiquetada | Solo posterior; nunca predictor del mismo evento |
| `source` | `synthetic`, `authorized_export` o `authorized_test` | Base obligatoria | Procedencia declarada y comprobable; este repositorio solo contiene `synthetic` |
| `observed_at_utc` | fecha y hora ISO 8601 UTC o `null` | Condicional | Obligatoria cuando se usan campos previos; debe preceder a `result_at_utc` |
| `available_at_utc` | fecha y hora ISO 8601 con zona o `null` | Condicional | Disponibilidad efectiva compartida; `observed_at_utc ≤ available_at_utc < result_at_utc` |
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
- Normalizar fechas a UTC en una salida explícita, sin mutar la entrada. Rechazar marcas sin zona; conservar precisión, desfase e incertidumbre cuando se conozcan. Para contexto no nulo exigir `observed_at_utc ≤ available_at_utc < result_at_utc`; la captura sola no prueba disponibilidad.
- Poner en cuarentena **todas** las filas con el mismo `event_id` dentro de (`source`, `session_id`), incluso si el contenido coincide. Registrar además conflicto de etiqueta si cambia `result` o divergencia de contenido. No escoger una versión silenciosamente.
- En cada sesión exigir `sequence_number` estrictamente creciente en el orden entregado y `result_at_utc` no decreciente. Admitir simultáneos con secuencias distintas; poner en cuarentena orden ambiguo. No inferir continuidad entre sesiones ni exigir secuencias sin huecos.
- `null` significa desconocido o no disponible, nunca cero. Mantener indicadores de faltante y tasas por campo, periodo, fuente y versión. No imputar con información futura ni descartar filas según el resultado. Definir antes de analizar qué campos y filas se excluyen.
- No imponer `sum(selections_1_to_36) == participant_count` hasta confirmar si cada participante puede realizar exactamente una selección, varias o ninguna. Documentar y validar la relación que el cliente confirme.
- Un valor preevento solo entra en evaluación si la evidencia demuestra disponibilidad efectiva antes de `result_at_utc` para la perspectiva elegida. Este perfil sintético admite un par compartido de marcas para todos los campos previos no nulos; tiempos heterogéneos requieren revisión explícita del esquema.

## Ejemplos exclusivamente sintéticos

```json
{
  "event_id": "synthetic-0001",
  "session_id": "synthetic-session-a",
  "sequence_number": 1,
  "observed_at_utc": null,
  "available_at_utc": null,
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
  "session_id": "synthetic-session-a",
  "sequence_number": 2,
  "observed_at_utc": "2026-01-01T00:00:20Z",
  "available_at_utc": "2026-01-01T00:00:21Z",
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

El validador local de `src.data_validation` implementa este **perfil sintético preliminar**. Verifica forma, tipos, marcas compartidas, duplicados y orden dentro de cada lote; devuelve copias normalizadas e incidencias por fila. No demuestra la procedencia declarada por `source`, no comprueba semántica de conteos ni puede acreditar que `previous_result` esté completo si faltan eventos anteriores. Esas verificaciones exigen alcance y fuentes aprobados.
