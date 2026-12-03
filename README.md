# RNG Intelligence Lab

Laboratorio de auditoría estadística y evaluación de predictibilidad de generadores de enteros del 1 al 36. Investigación defensiva; no hay datos del cliente en este repositorio.

## Inicio local (Windows / PowerShell)

Entorno verificado: Python 3.14.2. Los controles E00, E01 y E02 y el motor de validación sintético usan únicamente la biblioteca estándar.

```powershell
python --version
python -m src.baseline
python -m src.experiment_e01
python -m src.experiment_e02
python -m src.experiment_pipeline
python -m src.experiment_data_validation
python -m src.experiment_e06
python -m unittest discover -s tests -v
```

Si `python` no se reconoce y tienes el lanzador de Windows, usa `py -3` en su lugar. Ejecuta desde la raíz del proyecto.

Los scripts muestran controles **sintéticos** con semillas fijas. Usan un PRNG de simulación y no certifican seguridad criptográfica ni describen el sistema del cliente.

## E01 — detección de sesgo marginal

`src.statistical_audit` genera enteros del 1 al 36 en dos escenarios: uniforme, con probabilidad `1/36` por categoría, y sesgado, con `P(1)=0.08` y `P(2)=...=P(36)=0.92/35`. Calcula frecuencias absolutas y relativas para las 36 categorías, incluidas las no observadas. Rechaza conteos inválidos y muestras con frecuencia esperada menor que 5 por categoría.

Para cada escenario, `src.experiment_e01` ejecuta 100 corridas de 3600 observaciones. Usa una semilla maestra fija (`20261125` para uniforme y `20261126` para sesgado) y deriva una subsemilla distinta por corrida. La prueba de bondad de ajuste de Pearson compara los conteos de cada corrida con `E=3600/36=100` bajo la hipótesis nula de uniformidad: `χ² = Σ(O−E)²/E`. Son 35 grados de libertad, α = 0.05 y se rechaza cuando `χ² ≥ 49.802`. El [NIST/SEMATECH e-Handbook](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3674.htm) publica `49.802` en la tabla de valores críticos de cola superior para 35 grados de libertad y 0.05, redondeado a tres decimales.

Resultado reproducido en Python 3.14.2 el 2026-11-25 (100 corridas × 3600 observaciones por escenario):

| Escenario | Rechazos | Tasa observada | Frecuencia agregada de 1 |
|---|---:|---:|---:|
| Uniforme | 4/100 | 4 % | 9764/360000 = 2.71 % |
| Sesgado | 100/100 | 100 % | 29001/360000 = 8.06 % |

El comando imprime además las frecuencias absolutas y relativas agregadas de las 36 categorías. El 4 % del control uniforme es compatible con falsos positivos muestrales; no se exige cero. El 100 % de detección se refiere solo al sesgo sintético fijado aquí, con este tamaño muestral y estas semillas; no garantiza detectar sesgos más pequeños. El test examina la distribución marginal, no la independencia temporal, la predictibilidad ni la seguridad criptográfica. Las subsemillas producen corridas seudoaleatorias reproducibles. No se usaron datos reales.

## E02 — independencia temporal sintética

**Protocolo fijado antes de ejecutar E02.** Hipótesis nula operativa H0: los valores son independientes e idénticamente distribuidos en el tiempo; el control negativo usa la distribución uniforme. Esta hipótesis implica que, condicionando en los conteos de las 36 categorías, cualquier orden de la secuencia es igualmente probable. Alternativa dirigida H1: hay exceso de repeticiones consecutivas. El estadístico predefinido es `T = Σ 1[x_t = x_(t−1)]`, para `t=2..n`; valores mayores apoyan H1.

El control positivo comienza con un valor uniforme y, para cada paso, repite el anterior con probabilidad `q=0.02`; en otro caso extrae un valor uniforme nuevo. La distribución marginal permanece uniforme: si el valor anterior es uniforme, `P(X_t=j)=q/36+(1−q)/36=1/36`. Sin embargo, `P(X_t=X_(t−1))=q+(1−q)/36`, mayor que `1/36`. Así, una marginal uniforme no implica independencia. No se interpreta el chi-cuadrado de E01 sobre esta secuencia dependiente, porque su referencia supone observaciones independientes.

En cada corrida se barajan los `n` valores observados `B=199` veces, conservando exactamente sus frecuencias y destruyendo el orden. El valor `p=(1+# {T_permutado ≥ T_observado})/(B+1)` incluye empates y nunca es cero; se rechaza si `p≤0.05`. Es una prueba condicional de exceso de repeticiones válida bajo intercambiabilidad. El procedimiento usa permutaciones aleatorias independientes con reposición, no enumera todos los órdenes. La corrección de Monte Carlo sigue a [Phipson y Smyth](https://gksmyth.github.io/pubs/PermPValuesPreprint.pdf). La intercambiabilidad es el supuesto clave; variaciones temporales de la marginal también pueden romperlo.

Parámetros fijados: `100` corridas por escenario, `n=3600`, `B=199`, `α=0.05`, semillas maestras `20261127` (negativo) y `20261128` (positivo); cada corrida usa subsemillas separadas para generación y permutación. Se reportan rechazos, tasas e intervalos descriptivos de Wilson al 95 % para las tasas sobre las 100 corridas, más frecuencias marginales descriptivas. La resolución mínima del valor `p` es `1/200=0.005`. La prueba solo tiene potencia frente al patrón de repeticiones elegido; un no rechazo no demuestra independencia general ni seguridad criptográfica. Todos los datos son sintéticos.

Resultado observado en Python 3.14.2 el 2026-11-26:

| Escenario | Rechazos | Tasa (IC Wilson 95 %) | Repeticiones consecutivas medias | Frecuencia agregada de 1 |
|---|---:|---:|---:|---:|
| Independiente | 3/100 | 3 % (1.0 %–8.5 %) | 99.8 | 10006/360000 (2.78 %) |
| Dependiente, `q=0.02` | 100/100 | 100 % (96.3 %–100 %) | 167.1 | 9904/360000 (2.75 %) |

Los intervalos cuantifican la incertidumbre de las tasas de rechazo para estas corridas seudoaleatorias. El 3 % del control es una tasa observada, no una calibración exacta del nivel nominal. La frecuencia agregada de la categoría 1 es descriptiva; la uniformidad marginal del control positivo se deduce de su mecanismo estacionario, no de una prueba sobre esos conteos. Estos resultados no se extrapolan al cliente.

## Motor de validación de eventos sintéticos

Ejecuta `python -m src.experiment_data_validation` desde la raíz para validar un lote inventado conforme al [contrato preliminar](docs/DATA_CONTRACT.md). La demostración procesa cinco filas: dos válidas y tres inválidas; reporta incidencias por índice, campo y código. `src.data_validation.validate_events` acepta solo eventos con `source="synthetic"`, comprueba campos, tipos, rango 1..36, fechas ISO 8601 con zona, disponibilidad previa a revelación, orden por sesión y duplicados. Admite segundos obligatorios y 1–6 cifras fraccionarias opcionales, con `Z` u offset `±HH:MM` válido; rechaza conversiones UTC fuera de rango. Devuelve copias con fechas UTC y campos opcionales faltantes como `None`; no altera las entradas. Si un identificador o una posición de secuencia se repite en una sesión, todas sus filas se rechazan.

La validez de `valid_events` es estructural. `report.eligibility` informa por separado si cada `previous_result` no nulo concuerda con un predecesor válido, contiguo y revelado antes de la captura. Un conflicto o historial insuficiente deja ese campo fuera de una futura evaluación predictiva; los huecos y filas descartadas no se completan por inferencia.

El perfil usa un par de tiempos compartidos para los campos contextuales no nulos. No acredita la procedencia declarada, ni la semántica de conteos o la completitud de eventos previos. El contrato real sigue pendiente de aprobación; este motor no habilita datos del cliente ni el análisis confirmatorio.

## Pipeline sintético y calidad

Ejecuta `python -m src.experiment_pipeline`. El generador usa semillas explícitas y reutiliza E01 para escenarios uniformes o sesgados (`P(1)=0.08`) y E02 para una cadena uniforme con repetición adicional `q=0.02`. `GenerationConfig` fija semilla maestra, sesiones, eventos por sesión, escenario y tasa de contexto faltante. Deriva subsemillas para resultados y contexto; produce identificadores, secuencias y tiempos sintéticos. `inject_defects` introduce errores en **copias** separadas. La demostración incluye dos sesiones uniformes, un lote con defectos, uno sesgado y otro dependiente; imprime reportes JSON descriptivos.

`run_pipeline` conserva por índice original el evento, la copia normalizada, incidencias, cuarentena y etiqueta. Solo expone `previous_result` como candidato previo cuando `EligibilityFinding` es positivo; los demás contextos quedan como evidencia sin elegibilidad automática. `quality_report` distingue filas inválidas de incidencias, faltantes originales, presencia en el lote original, cobertura no nula entre filas estructuralmente válidas y elegibilidad comprobada de `previous_result`, cada una con su denominador. Agrupa identificadores legítimos en `sessions` y filas con identificador ausente, vacío o de solo espacios en `rows_without_valid_session`, sin colisión con nombres reales. Cuenta las 36 categorías. Las repeticiones usan únicamente pares adyacentes **en el orden entregado**, válidos, de la misma sesión y con secuencia contigua; una fila intercalada de otra sesión rompe el segmento descriptivo. No reordena, no emite valores p ni construye datos de entrenamiento.

La CI mínima en `.github/workflows/ci.yml` ejecuta versión de Python, pruebas y demostración en push a `review/**` y Pull Requests hacia `main`. Usa `ubuntu-24.04` y Python `3.14.2`: el [manifiesto oficial de versiones](https://github.com/actions/python-versions/blob/main/versions-manifest.json) incluye `python-3.14.2-linux-24.04-x64.tar.gz`. Las acciones oficiales están fijadas a SHA, checkout no persiste credenciales y el token solo tiene `contents: read`. La ejecución anterior en `ubuntu-latest` falló en `setup-python` porque esa versión no estaba disponible para Ubuntu 26.04; no llegó a ejecutar pruebas. Comprobar el estado de cada ejecución nueva en GitHub. Todo el pipeline es de laboratorio y no habilita datos reales; T004/T005 siguen pendientes y T007 continúa bloqueada para datos reales.

## Controles contextuales sintéticos E03/E04

Lee primero los protocolos fijados de [E03](docs/experiments/E03.md) y [E04](docs/experiments/E04.md). Ejecuta `python -m src.experiment_e03` y `python -m src.experiment_e04` desde la raíz. Cada escenario usa 100 corridas de 3600 eventos, dos grupos equilibrados, 199 permutaciones y semillas maestras predefinidas. El estadístico primario es Pearson en una tabla 2×36; el valor p por permutación conserva márgenes, incluye empates y nunca es cero. La familia E03/E04 usa α=0.05 con Bonferroni (0.025 por contraste). Se informan tasas de rechazo, intervalos Wilson, V de Cramér medio y frecuencias por grupo. Las corridas extensas se ejecutan manualmente; la CI conserva la suite y la demostración breve del pipeline.

E03 compara niveles inventados de `viewer_count`: control independiente, asociación artificial de marginal teórica uniforme y sesgo marginal sin asociación. E04 usa arreglos inventados `selections_1_to_36` con concentración baja o alta y controles independiente y asociado. El contexto y su disponibilidad se fijan antes de sortear `result`. `run_pipeline` conserva trazabilidad y excluye filas inválidas; el uso analítico de estos campos se justifica solo por los mecanismos sintéticos y los protocolos, sin habilitarlos como predictores generales. Estas pruebas evalúan métodos, no al cliente; no justifican inferencia causal ni predicción operativa.

## Cambio marginal sintético E05

El [protocolo E05](docs/experiments/E05.md) se publicó en un commit separado antes de las corridas principales. Ejecuta `python -m src.experiment_e05` desde la raíz. Compara dos ventanas cronológicas fijas de 1800 posiciones originales en 100 corridas por escenario: uniforme estacionario, sesgado estacionario, cambio abrupto, cambio gradual y dependencia estacionaria. Los cuatro escenarios iid usan Pearson 2×36 con 199 permutaciones de etiquetas de ventana, α=0.05 y un valor p Monte Carlo que incluye empates. El dependiente se informa solo descriptivamente: las permutaciones libres no respetarían su orden temporal.

`prepare_windows` conserva índices y sesiones; excluye filas inválidas sin desplazar el corte. Una corrida principal con exclusiones se declara no conforme. El reporte incluye conteos de las 36 categorías por ventana, denominadores, Pearson, valor p cuando procede, V de Cramér, distancia de variación total, tasas de rechazo e intervalos Wilson. Con una sola categoría observada, V se informa como `null`. E05 examina cambio **marginal**; un sesgo estacionario, dependencia temporal y un cambio en relaciones condicionales son preguntas distintas. Las corridas extensas no forman parte de CI ni aportan evidencia del cliente.

## Evaluación probabilística sintética E06

Lee el [protocolo E06](docs/experiments/E06.md), publicado por separado antes de las corridas principales. Ejecuta `python -m src.experiment_e06` desde la raíz; las cuatro condiciones de laboratorio realizan 100 corridas de 6000 eventos, con entrenamiento 3600, validación 1200 y prueba 1200. El comando es extenso y no forma parte de la CI por push. Los controles son uniforme estacionario, sesgo estacionario conocido, señal de un grupo abstracto A/B y cambio de categoría favorecida justo antes de prueba.

`evaluation_split` fija cortes sobre índices originales y rechaza sesiones mezcladas o corridas incompletas. El grupo A/B es metadato inventado de la simulación, generado antes del resultado y asociado por índice; no es una columna habilitada del contrato real. `synthetic_references` ajusta solo con entrenamiento una frecuencia global y otra por grupo, ambas con pseudoconteo 1, además de la referencia uniforme fija. Validación selecciona por menor log loss, con desempate uniforme→global→condicional. La selección y los parámetros quedan congelados antes de prueba; no se reajustan con ella.

La métrica primaria es log loss natural. Se reportan también Brier multicategoría como suma sobre las 36 clases, exactitud top-1 con desempate por menor categoría, calibración descriptiva top-1 por intervalos predefinidos de probabilidad pronosticada, y diferencias pareadas de log loss frente a uniforme y frecuencia global. Los intervalos descriptivos del 95 % usan la corrida como unidad. Una probabilidad verdadera cero produce pérdida infinita, sin recorte silencioso; las referencias de E06 mantienen probabilidades positivas. La validez estructural no convierte otras variables en candidatas predictivas generales. Los resultados solo evalúan el procedimiento sintético y no desbloquean análisis del cliente.

El endurecimiento E06 exige lotes íntegros para `evaluate_batch`, `fit_and_select` y `evaluate_frozen`. `split_pipeline(..., require_complete=False)` sigue disponible **solo para diagnosticar** cuarentenas y cortes; una muestra parcial no produce métricas probabilísticas. La validación global y la cuarentena simétrica pueden hacer que un defecto futuro descarte una fila anterior: el rechazo retrospectivo de toda la corrida no equivale a preparación causal prospectiva. El ajuste y la selección consultan únicamente grupos y etiquetas de entrenamiento/validación. La referencia congelada registra sesión, límites, identificadores y una huella SHA-256 determinista de esos datos; no incorpora etiquetas de prueba. Cada probabilidad debe estar en `[0,1]`, además de cumplir la tolerancia de suma `1e-10`; el suavizado rechaza totales no finitos y probabilidades anuladas por subdesbordamiento. El reporte imprime medias y desviaciones estándar entre corridas para las tres métricas, además de calibración de uniforme, global, condicional y seleccionado, con conteos y `null` en intervalos vacíos. Estos controles son retrospectivos y exclusivamente sintéticos, sin aptitud operativa en tiempo real.

## Archivos centrales

- `PROJECT_MEMORY.md`: memoria técnica, hipótesis, alcance, decisiones, evidencias y roadmap.
- `AGENTS.md`: instrucciones para agentes de desarrollo como Codex.
- [Alcance de auditoría](docs/AUDIT_SCOPE.md): puertas de autorización propuestas (T004).
- [Contrato de datos](docs/DATA_CONTRACT.md): esquema y reglas preliminares, solo ejemplos sintéticos.
- [Protocolo científico](docs/SCIENTIFIC_PROTOCOL.md): hipótesis y evaluación cronológica propuestas (T005).
- [Protocolos E03 y E04](docs/experiments/E03.md) y [E04](docs/experiments/E04.md): diseños contextuales sintéticos fijados antes de la evaluación.
- [Protocolo E05](docs/experiments/E05.md): ventanas y mecanismos de cambio marginal sintéticos fijados antes de las corridas.
- [Protocolo E06](docs/experiments/E06.md): particiones, referencias, métricas y mecanismos de evaluación sintética fijados antes de las corridas.
- `src/baseline.py`: primer control sintético E00.
- `src/statistical_audit.py`: generadores, frecuencias y prueba chi-cuadrado E01.
- `src/experiment_e01.py`: corridas y reporte sintético E01.
- `src/temporal_audit.py` y `src/experiment_e02.py`: prueba y calibración temporal E02.
- `src/data_contract.py`, `src/data_validation.py` y `src/experiment_data_validation.py`: perfil, validador y demostración sintética.
- `src/synthetic_events.py`, `src/data_pipeline.py`, `src/data_quality.py` y `src/experiment_pipeline.py`: generación, trazabilidad, calidad y demostración integradas.
- `src/contextual_simulation.py`, `src/contextual_audit.py`, `src/contextual_experiment.py`, `src/experiment_e03.py` y `src/experiment_e04.py`: controles contextuales, contraste compartido y corridas extensas.
- `src/drift_simulation.py`, `src/drift_audit.py` y `src/experiment_e05.py`: controles cronológicos sintéticos y contraste de cambio marginal.
- `src/evaluation_simulation.py`, `src/evaluation_split.py`, `src/probability_metrics.py`, `src/synthetic_references.py`, `src/evaluation_engine.py` y `src/experiment_e06.py`: generación, partición, referencias y evaluación E06.
- `tests/`: pruebas automatizadas de E00, E01, E02, validación y pipeline sintético.

## Flujo de trabajo

Cada tarea de implementación debe identificar la rama de revisión, leer la memoria persistente, implementar el alcance, ejecutar pruebas, revisar el diff y los archivos nuevos, y actualizar `PROJECT_MEMORY.md`. Si las comprobaciones pasan, se agregan únicamente los archivos de la tarea, se verifica el diff staged, se hace commit descriptivo y push a la rama indicada. El informe final incluye SHA, enlace directo al commit y estado de Git. Si falla una comprobación, se informa el bloqueo sin publicar cambios defectuosos.

No se hace push directo a `main`, force-push ni merge automático. La integración mediante Pull Request queda sujeta a aprobación humana.

El repositorio actual en GitHub es público por decisión expresa del responsable técnico. Solo se publica el laboratorio sintético: no subir datos reales del cliente, secretos ni resultados sensibles sin autorización específica. Antes de trabajar sobre un sistema real, confirmar alcance y permiso escrito.

Los tres documentos de `docs/` son borradores para revisión. Su existencia no autoriza acceso al cliente ni fija el tamaño de muestra de una auditoría real.
