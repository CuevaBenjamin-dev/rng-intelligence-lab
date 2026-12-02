# RNG Intelligence Lab — Memoria persistente del proyecto

- Versión de memoria: 0.8.0 (S020–S021: integración del pipeline verificada y controles contextuales sintéticos)
- Fecha de inicialización: 2026-11-25 (Perú)
- Estado: E00–E02, Data Validation Engine y pipeline sintético integrados en main (`ddb1dd55`); controles E03/E04 en `review/contextual-audit`, sin integración; T004/T005 pendientes; T007 real bloqueada; sin datos reales
- Responsable de decisiones: responsable técnico del proyecto
- Repositorio confirmado por el usuario: `https://github.com/CuevaBenjamin-dev/rng-intelligence-lab` (rama `main`, commit inicial `a0b32a9`; visibilidad pública ratificada por el responsable en S003; E01 `1fb9477`; merge de PR #1 `982c07960fc983b499da99df58452a3c8b9d441b`; rama `review/data-validation`, commits revisados `f3c242dd537711a009bc32aa2c797c32b3faaf81`, `686c372ed8980f9466c5e2f42595e1f6d671b657` y `0c282e8718833828bcd7fa0858ffe1e248f207a4`; merge de PR #2 en main `204c8b470d3a51834d941cf3772a9eda7c5bf19a`). Los hashes e historial previos permanecen en S001–S015.
- Fuente de verdad: versión confirmada de este archivo en Git, junto con el código, pruebas y evidencias referenciadas.

## 1. Resumen para retomar el proyecto

Se investiga si un sistema de un cliente que genera enteros entre 1 y 36 puede presentar sesgos o dependencias observables que permitan anticipar sus resultados por encima de referencias estadísticas. El cliente desea evaluar la predictibilidad para reforzar el sistema. El trabajo se plantea como auditoría de seguridad e imparcialidad autorizada, no como herramienta de apuestas ni de intervención sobre usuarios reales.

El responsable técnico ha indicado que podría haber reglas adaptativas vinculadas a la cantidad de espectadores y a los números que los participantes indican antes del resultado. No se ha demostrado que estas variables influyan realmente ni que exista un mecanismo adaptativo. No se han proporcionado datos históricos, código, URL, acceso al sistema, especificación del RNG ni autorización escrita con alcance verificable. No hay resultados experimentales reales. E00–E02 controlan distribución y dependencia temporal sintéticas y están integrados. Se prepararon borradores de alcance, contrato y protocolo; el Data Validation Engine y el Synthetic Data Pipeline & Quality Engine también están integrados en main tras revisión humana. D014 rige publicación de cambios verificados a ramas de revisión sin merge automático. S020 comprobó el merge del pipeline y S021 documenta E03/E04: controles de asociación contextual exclusivamente sintéticos, sin evidencia del cliente. T004/T005 siguen pendientes de confirmación y aprobación; T007 real permanece bloqueada. Próximo desarrollo: E05 sintético; confirmar alcance, semántica, autorización y protocolo antes de datos reales. El objetivo final permanece: evaluar con evidencia si el sistema del cliente es predecible, determinar condiciones y límites, recomendar refuerzos y revalidar; no se presume vulnerabilidad.

## 2. Hechos, afirmaciones e incertidumbres

| ID | Tipo | Contenido | Estado |
|---|---|---|---|
| F01 | Información aportada | Rango declarado: enteros del 1 al 36. | Reportado; no verificado externamente |
| F02 | Información aportada | Hay personas que observan la interfaz y algunas indican qué número creen que saldrá. | Reportado |
| F03 | Información aportada | Se podrían observar resultados históricos en el momento; no hay dataset entregado. | Reportado; acceso pendiente |
| F04 | Objetivo aportado | Evaluar la predictibilidad y reforzar posteriormente el sistema. | Reportado |
| H01 | Hipótesis | Salidas uniformes e independientes de las observaciones previas. | Sin probar |
| H02 | Hipótesis | Sesgo marginal o dependencia temporal en el RNG. | Sin probar |
| H03 | Hipótesis | Dependencia respecto al número de espectadores. | Sin probar |
| H04 | Hipótesis | Dependencia respecto a las selecciones agregadas de participantes. | Sin probar |
| H05 | Hipótesis | Cambios de régimen, reglas o distribución con el tiempo. | Sin probar |
| H06 | Hipótesis | Los datos recientes podrían ser más informativos que los antiguos. | Sin probar |

No confundir una hipótesis con un hallazgo. Una asociación estadística no demuestra causalidad ni manipulación deliberada. Un algoritmo determinista puede seguir siendo impredecible desde su interfaz. No se conocen las reglas de negocio ni si hay premios, dinero o apuestas involucrados.

## 3. Objetivos y criterios de éxito

1. Establecer un protocolo reproducible, con alcance aprobado, para evaluar distribución, independencia y predictibilidad.
2. Medir si un predictor supera al azar uniforme (1/36 = 2.777... % para un único acierto exacto) y a una referencia de frecuencia histórica, fuera de muestra y sin información futura.
3. Evaluar si existe evidencia de cambios de comportamiento y dependencias contextuales cuando se disponga de datos apropiados.
4. Separar capacidad predictiva externa de hallazgos internos de diseño; reportar incertidumbre y limitaciones.
5. Recomendar mitigaciones y repetir las pruebas después de implementarlas, si se confirma una debilidad.

Un resultado negativo es válido. No se exige demostrar que el sistema sea vulnerable. No superar el azar tampoco prueba seguridad criptográfica. El éxito es una conclusión sustentada en evidencia, no un porcentaje predeterminado.

## 4. Límites de seguridad, privacidad e imparcialidad

- Antes de conectar o probar el sistema real: documentar autorización, titular, activos, entorno, técnicas permitidas, volumen, periodo, tratamiento de datos y contacto responsable.
- Trabajar inicialmente con datos sintéticos, después con exportaciones aprobadas y preferentemente en una réplica aislada. No automatizar interacciones reales ni emitir predicciones operativas para apuestas o decisiones contra participantes.
- No recopilar identificadores personales, credenciales, cookies o tokens. Priorizar conteos agregados y datos anonimizados. No publicar secretos ni datasets del cliente en GitHub, aunque sea privado.
- No alterar las probabilidades para perjudicar a los participantes. Si hay dinero o premios, confirmar obligaciones de imparcialidad y revisión normativa con el cliente.
- No usar información posterior al sorteo como entrada del modelo. Mantener separadas fuentes externas e internas.
- Reportar debilidades de forma privada al responsable autorizado, con evidencia, impacto, limitaciones y mitigación.

El repositorio es público por decisión del responsable (D006). Solo publicar código, datos sintéticos y documentación genérica no confidencial. Los datos reales, identificadores, detalles de acceso, evidencias y hallazgos específicos del cliente deben permanecer en almacenamiento separado y autorizado; en la memoria pública, conservar únicamente referencias no identificativas y estados que sea legítimo publicar.

## 5. Protocolo científico propuesto (por aprobar)

- Definir antes de cada experimento las hipótesis, métricas primarias, tamaño de muestra, periodo, criterios de inclusión y método de comparación. Estimar tamaño de muestra por potencia estadística; no asumir que una cantidad fija basta para todos los efectos.
- Capturar eventos en orden y con marca temporal UTC; conservar metadatos, procedencia y versión del sistema cuando esté disponible.
- Explorar calidad de datos, faltantes, duplicados y distribución. Probar uniformidad (chi-cuadrado con supuestos apropiados), independencia temporal y asociaciones contextuales. Considerar pruebas de permutación válidas para la estructura temporal.
- Comparar predictor uniforme, referencia de frecuencia histórica y, únicamente si los datos lo justifican, modelos estadísticos o ML. Separar cronológicamente entrenamiento, validación y prueba final. No ajustar hiperparámetros usando la prueba final.
- Medir exactitud top-1, log loss, calibración y métricas secundarias como top-k si se definen previamente. Reportar intervalos, tamaño del efecto, comparación contra referencias y ajuste por pruebas múltiples. Si hay dependencia temporal, emplear inferencia apropiada (por ejemplo, remuestreo por bloques cuando corresponda).
- Registrar predicciones y su hora antes del resultado durante evaluaciones prospectivas autorizadas y aisladas; no modificar el conjunto de prueba tras observar sus resultados.
- Investigar concept drift con ventanas de entrenamiento de tamaños comparados en validación; no eliminar datos antiguos sin justificación. Distinguir deriva de distribución de cambio en la relación entradas-resultado.
- Separar correlación y causalidad: probar condiciones controladas, aleatorizar el orden de condiciones cuando sea viable y repetir corridas independientes.

### Experimentos candidatos (no ejecutados sobre el cliente)

| ID | Pregunta | Condición |
|---|---|---|
| E00 | ¿El laboratorio funciona con una fuente uniforme? | Control sintético local |
| E01 | ¿Detecta desviaciones conocidas? | Control sintético con sesgo predefinido |
| E02 | ¿Detecta dependencia temporal? | Secuencia sintética dependiente |
| E03 | ¿Cambia la distribución según espectadores? | Control sintético contextual ahora en rama de revisión; réplica real requeriría autorización |
| E04 | ¿Cambia según selecciones agregadas? | Control sintético contextual ahora en rama de revisión; réplica real requeriría autorización |
| E05 | ¿Hay deriva o cambios de versión? | Corridas y ventanas comparables |
| E06 | ¿Se replica un hallazgo fuera de muestra? | Evaluación independiente |
| E07 | ¿La mitigación reduce el hallazgo? | Comparación antes/después autorizada |

La preparación de T004/T005 se desarrolla en `docs/AUDIT_SCOPE.md`, `docs/DATA_CONTRACT.md` y `docs/SCIENTIFIC_PROTOCOL.md`. Son borradores sin aprobación del cliente.

## 6. Contrato preliminar de datos (perfil sintético implementado; contrato real no aprobado)

| Campo | Tipo | Disponibilidad / observaciones |
|---|---|---|
| event_id | string | Identificador único por fuente y sesión, sin datos personales |
| session_id | string | Obligatorio en perfil sintético; no inferir continuidad entre sesiones |
| sequence_number | int no negativo | Obligatorio en perfil sintético; orden creciente por sesión |
| observed_at_utc | timestamp nullable | Momento de captura del contexto |
| available_at_utc | timestamp nullable | Disponibilidad efectiva; captura ≤ disponibilidad < revelación |
| result_at_utc | timestamp | Momento en que se revela el resultado |
| result | int 1..36 | Etiqueta; conocida después del evento |
| viewer_count | int nullable | Conteo previo al resultado, si autorizado |
| participant_count | int nullable | Conteo agregado previo |
| selections_1_to_36 | array[36] nullable | Conteos agregados previos, si permitidos |
| previous_result | int nullable | Solo último resultado ya revelado |
| elapsed_seconds | number nullable | Tiempo transcurrido medido antes de predecir |
| source_version | string nullable | Versión aprobada; campo de auditoría |
| source | enum | Perfil implementado: solo synthetic; otros valores candidatos no habilitados |
| experiment_id | string nullable | Referencia de corrida |

Los campos nulos son desconocidos, no cero. Determinar latencia, reloj, frecuencia de eventos, momento de cierre de selecciones, disponibilidad de variables y mecanismo de exportación antes de fijar el esquema definitivo. Una variable visible solo a un administrador no debe presentarse como accesible a un usuario externo.

`docs/DATA_CONTRACT.md` es la especificación detallada del perfil sintético; no reemplaza la validación con una fuente autorizada. La elegibilidad predictiva de un campo requiere evidencia temporal y de procedencia, no solo aprobación estructural. S013 precisó manejo de precisión, límites, orden ambiguo e historial previo.

## 7. Arquitectura y tecnologías

### MVP local

Python 3.11+ (propuesta compatible; no fijar una versión exacta hasta comprobar el entorno), biblioteca estándar, CSV o archivos locales cuando se necesiten, Git, VS Code. Primer control sin dependencias externas. Incorporar NumPy, pandas/Polars, SciPy y scikit-learn cuando los experimentos lo requieran. Pruebas automatizadas y reproducibilidad desde el inicio.

### Evolución candidata, no aprobada ni instalada

Captura autorizada -> validación -> almacenamiento -> análisis estadístico -> evaluación de modelos -> reporte de auditoría.

- Captura: exportación primero; API o WebSocket únicamente si se autoriza y es necesario.
- Almacenamiento: PostgreSQL cuando existan volúmenes y consultas que lo justifiquen.
- Modelos: frecuencia, regresión multinomial, Markov, árboles/XGBoost; River y detección de cambios si se confirma deriva. LSTM/GRU/Transformers solo si hay evidencia y datos suficientes.
- Operación: FastAPI, dashboard Angular/Next.js, Docker Compose, GitHub Actions, MLflow, Prometheus/Grafana según necesidad; Redis solo si se justifica.
- Infraestructura futura: VPS Hostinger KVM 4 para cargas CPU razonables. Capacidad, disponibilidad, aislamiento y costos deben verificarse antes del despliegue. No se necesita GPU para iniciar.

No adoptar todas las tecnologías a la vez. No desplegar, conectar al cliente ni entrenar modelos complejos antes de validar las fases previas.

## 8. Roadmap y backlog

| ID | Tarea | Estado | Criterio de aceptación |
|---|---|---|---|
| T001 | Inicializar memoria, instrucciones y README | Completada (commit inicial) | Revisión humana y commit inicial |
| T002 | Crear repositorio y entorno local | Completada según evidencia S002/S003 | Repo local y remoto sincronizados; visibilidad pública ratificada |
| T003 | Ejecutar control sintético E00 | Completada (reproducido en Windows) | Script reproducible y pruebas pasan en entorno local |
| T004 | Confirmar alcance y requisitos del cliente | Correcciones documentales S010 publicadas en rama de revisión; confirmación/autorización pendientes | Autorización, reglas, fuentes, entorno y disponibilidad documentados |
| T005 | Formalizar protocolo y tamaño muestral | Protocolo preliminar corregido y publicado en rama de revisión; aprobación y cálculo muestral pendientes | Métricas, hipótesis y partición definidos antes de probar |
| T006 | Implementar controles sintéticos E01/E02 | Completada en alcance sintético: E01/E02 publicados en main, revisión estática favorable y reproducción independiente coincidente; 21 pruebas locales reportadas | Señales conocidas detectadas y control uniforme interpretado correctamente |
| T007 | Diseñar captura y validar dataset aprobado | Perfil sintético integrado; bloqueado para datos reales por T004 y sujeto a T005 para análisis confirmatorio | Esquema, calidad, procedencia y tiempos comprobados |
| T008 | Ejecutar auditoría estadística | Bloqueado por T005/T007 | Informe reproducible con incertidumbre |
| T009 | Comparar modelos, si se justifica | Bloqueado por T008 | Evaluación fuera de muestra y comparación con referencias |
| T010 | Recomendar mitigaciones y revalidar | Pendiente | Informe privado y comparación antes/después si corresponde |
| T011 | API, dashboard y despliegue | Diferido | Solo si existe valor comprobado y aprobación |
| T012 | Pipeline y calidad de datos sintéticos | Integrado en main por PR #3, merge `ddb1dd55fc4f717effe54b50b9b13e98bb432fc4` | Trazabilidad, elegibilidad y reporte descriptivo reproducibles |
| T013 | Controles contextuales sintéticos E03/E04 | Implementación y evaluación en `review/contextual-audit`; integración pendiente | Hipótesis y simulaciones predefinidas, sin datos reales ni fuga temporal |
| T014 | E05: cambios de distribución y comportamiento sintéticos | Próximo desarrollo; no iniciado | Controles de deriva predefinidos y reproducibles |

## 9. Registro de decisiones (ADR resumido)

| ID / fecha | Decisión | Motivo | Estado |
|---|---|---|---|
| D001 / 2026-11-25 | Memoria Markdown versionada | Continuidad entre humanos, ChatGPT y agentes | Solicitado por el usuario |
| D002 / 2026-11-25 | Nombre RNG Intelligence Lab y propuesta de repo privado | Identificación y confidencialidad | Nombre confirmado; visibilidad reemplazada por D006 |
| D003 / 2026-11-25 | Python local y control sintético antes de ML | Reducir complejidad y establecer referencia | Implementado y reproducido (E00) |
| D004 / 2026-11-25 | Mantener alcance defensivo y no buscar confirmar una vulnerabilidad | Validez científica e imparcialidad | Propuesto como requisito de trabajo |
| D005 / 2026-11-25 | Separar PROJECT_MEMORY.md de AGENTS.md | Memoria de hechos frente a reglas de trabajo | Implementado en el commit inicial |
| D006 / 2026-11-25 | Mantener el repositorio público | Decisión explícita del responsable; publicar solo material genérico y sintético | Aprobado; reemplaza la visibilidad de D002 |
| D007 / 2026-11-25 | E01 con biblioteca estándar, P(1)=0.08, 100×3600 por escenario, Pearson a α=0.05 | Control sintético reproducible | Implementado y publicado; corresponde a D006 en la memoria remota anterior a la reconciliación |
| D008 / 2026-11-25 | Publicación de E01 sintético en main | Decisión de mantener el repositorio público; solo simulación | Publicado; corresponde a D007 en la memoria remota anterior a la reconciliación |
| D009 / 2026-11-26 | E02: contar repeticiones adyacentes y calibrar con 199 permutaciones condicionales por corrida; 100 corridas de 3600 por escenario, α=0.05, cadena con repetición adicional 0.02 | Aislar orden temporal de frecuencias marginales sin dependencias externas | Implementado y verificado localmente; validez condicionada a intercambiabilidad bajo H0 |
| D010 / 2026-12-02 | Separar alcance, contrato de eventos y protocolo científico en tres borradores enlazados | Hacer revisables autorización, disponibilidad temporal y decisiones metodológicas antes de datos reales | Propuesta documental; no autoriza acceso ni fija muestra |
| D011 / 2026-12-02 | Separar permiso de piloto, validación del contrato y aprobación/preregistro confirmatorios; no reutilizar piloto ni exploración en prueba final | Resolver la dependencia circular señalada en S010 y proteger la validez del análisis | Borradores corregidos localmente; ninguna puerta está aprobada |
| D012 / 2026-12-02 | Perfil de validación local solo para `source=synthetic`, tiempos contextuales compartidos, orden por sesión y cuarentena de todos los ID duplicados | Validar el contrato preliminar sin escoger etiquetas conflictivas ni asumir reglas de negocio | Implementado y probado localmente; no acredita procedencia ni habilita T007 real |
| D013 / 2026-12-02 | Rechazar precisión temporal superior a microsegundos y offsets inválidos; cuarentena simétrica de posiciones; informar elegibilidad histórica aparte de validez estructural | Evitar conversiones con pérdida y selección arbitraria de datos; prevenir uso de historia no verificada | Implementado y probado localmente; perfil sintético, sin aprobación del contrato real |
| D014 / 2026-12-02 | Cada prompt de implementación de Codex incluye validación, actualización de memoria, commit y push a la rama de revisión indicada, si las comprobaciones pasan | Decisión expresa del responsable para facilitar revisión remota y reducir pasos manuales; no sustituye la aprobación del merge | Incorporada en AGENTS.md y README; publicación de S015 en rama de revisión |
| D015 / 2026-12-02 | Pipeline sintético conserva índice original y separa etiqueta de candidatos; solo `previous_result` verificado se expone, sin habilitar otros contextos automáticamente | Prevenir fuga y asociaciones erróneas tras cuarentena | Implementado y probado localmente; no crea dataset de entrenamiento |
| D016 / 2026-12-02 | Calidad descriptiva usa pares adyacentes válidos y contiguos por sesión; CI mínima con acciones oficiales fijadas a SHA | Denominadores auditables y evidencia remota por commit | Implementado; ejecución remota inicial falló en instalación de Python, ver S018 |
| D017 / 2026-12-02 | Fijar CI a `ubuntu-24.04` con Python 3.14.2 y desactivar persistencia de credenciales de checkout | El manifiesto oficial ofrece esa combinación y el workflow solo lee el repositorio | Publicado; ejecución remota del commit funcional `442cd1d` aprobada |
| D018 / 2026-12-02 | Separar sesiones válidas de filas sin identificador válido y reportar presencia original, cobertura estructural y elegibilidad histórica con denominadores propios | Evitar colisión de nombres y confusión entre disponibilidad, validez y elegibilidad | Implementado y probado localmente; descripción de pares adyacentes conserva el orden original |
| D019 / 2026-12-02 | E03/E04 comparten Pearson condicional 2×36 con 199 permutaciones de grupos, márgenes fijos y Bonferroni α=0.025 por contraste | Calibrar asociación bajo intercambio válido y controlar la familia de dos pruebas primarias sin referencia asintótica frágil | Protocolo fijado antes de las corridas principales; solo simulación iid |
| D020 / 2026-12-02 | Contextos E03/E04 se generan antes de etiquetas; su inclusión se justifica por mecanismos sintéticos específicos y validación estructural | Evitar fuga y no generalizar elegibilidad predictiva de campos contextuales | Implementado en rama de revisión, sin cambios a elegibilidad histórica |

Para cambios importantes registrar contexto, alternativas, decisión, consecuencias, evidencia y estado (propuesta/aprobada/reemplazada).

## 10. Evidencia y resultados

No hay resultados del cliente. Las gráficas y porcentajes mostrados anteriormente en la conversación fueron ejemplos hipotéticos, no mediciones. La referencia teórica de 1/36 sí es una propiedad matemática bajo uniformidad.

### E00 — control local

Artefactos preparados: `src/baseline.py`, `tests/test_baseline.py`. Genera una secuencia uniforme sintética reproducible con un PRNG de simulación (no criptográfico), entrena una referencia de frecuencia en el segmento inicial y la compara con una selección uniforme independiente en el segmento final. No es una auditoría criptográfica. Ejecución verificada en el entorno de preparación (Python 3.13.5): `python -m src.baseline` produjo 8 000 eventos de entrenamiento y 2 000 de prueba; referencia uniforme teórica 2.78 %, selector uniforme independiente 2.75 %, referencia de frecuencia histórica 2.80 %. `python -m unittest discover -s tests -v`: 4 pruebas superadas. No se realizó inferencia estadística formal ni se probó el sistema del cliente.

**Reproducción local S002 (2026-11-25, según salida aportada por el responsable):** Python 3.14.2; Git 2.50.0.windows.1. `python -m src.baseline`: 8 000 eventos de entrenamiento, 2 000 de prueba, referencia teórica 2.78 %, selector uniforme 2.75 %, frecuencia histórica 2.80 %. `python -m unittest discover -s tests -v`: 4/4 pruebas aprobadas en 0.019 s (`test_accuracy`, `test_evaluation`, `test_invalid_count`, `test_range_and_reproducibility`). Commit inicial `a0b32a9`, mensaje `chore: initialize RNG Intelligence Lab`, seis archivos, push a `origin/main` exitoso. Las diferencias observadas no prueban predictibilidad ni seguridad. No se dispone de evidencia del cliente.

### E01 — control sintético de sesgo marginal

Código: `src/statistical_audit.py`, `src/experiment_e01.py`; pruebas: `tests/test_statistical_audit.py`. Escenarios uniforme y sesgado, P(1)=0.08, P(2..36)=0.92/35. 100 corridas por escenario, 3600 observaciones por corrida; frecuencia esperada 100 por categoría. Semillas maestras 20261125 y 20261126, subsemillas de 64 bits. Pearson con 35 grados de libertad, α=0.05, umbral 49.802 (NIST/SEMATECH: https://www.itl.nist.gov/div898/handbook/eda/section3/eda3674.htm). El código usa la biblioteca estándar.

| Escenario | Rechazos | Tasa | Conteo agregado categoría 1 |
|---|---:|---:|---:|
| Uniforme | 4/100 | 4 % | 9764/360000 (2.71 %) |
| Sesgado | 100/100 | 100 % | 29001/360000 (8.06 %) |

Codex reportó ejecución local en Python 3.14.2 de E00 y E01 y 13/13 pruebas aprobadas. La revisión posterior de ChatGPT leyó los nueve archivos del commit `ec0d381f98fe96348e10ec70404bcebf052d7391` mediante GitHub y reprodujo independientemente los conteos y tasas usando Python 3.13.5 y la misma lógica y semillas. Verificó el cuantil con SciPy (49.80184956820181). No se pudo clonar el repositorio en el entorno de ejecución por falta de resolución DNS; no se ejecutó allí la suite original de 13 pruebas. La reproducción independiente no equivale a ejecutar los archivos originales. No hay defecto bloqueante identificado en E01 mediante revisión estática; el 4 % es compatible con α=0.05 y el 100 % no garantiza sensibilidad ante sesgos menores. La prueba marginal no evalúa independencia temporal ni certifica seguridad criptográfica. Sin datos del cliente.

### E02 — control sintético de orden temporal

**Protocolo fijado en README antes de ejecutar el experimento:** H0 operativa: secuencia iid en el tiempo; el control negativo es uniforme. Condicionando en los conteos, H0 implica intercambiabilidad de todos los órdenes. H1 dirigida: exceso de repeticiones consecutivas. Estadístico `T=Σ 1[X_t=X_(t−1)]`. Cada corrida se compara con 199 permutaciones completas de sus propios valores; `p=(1+#{T_perm≥T_obs})/200`, con empates incluidos, y se rechaza si `p≤0.05`. La prueba condicional mantiene los conteos fijos. El control positivo inicia uniforme y en cada paso repite el valor anterior con probabilidad 0.02 o extrae uno uniforme nuevo; su marginal estacionaria es uniforme, mientras `P(X_t=X_(t−1))=0.02+0.98/36`, superior a `1/36`. La prueba de uniformidad marginal de E01 no sustituye este contraste de orden; su referencia chi-cuadrado tampoco debe aplicarse sin más a observaciones dependientes.

Parámetros: 100 corridas por escenario, 3600 observaciones y 199 permutaciones por corrida, α=0.05; semillas maestras 20261127 (independiente) y 20261128 (dependiente), con subsemillas de 64 bits separadas para datos y permutaciones. Implementación en `src/temporal_audit.py`, `src/experiment_e02.py` y `tests/test_temporal_audit.py`, solo biblioteca estándar.

Ejecución local en Python 3.14.2 el 2026-11-26: control independiente 3/100 rechazos, tasa 3 % e intervalo descriptivo de Wilson al 95 % de 1.0 %–8.5 %; control dependiente 100/100, tasa 100 % e intervalo 96.3 %–100 %. Media de repeticiones adyacentes: 99.8 y 167.1. La categoría 1 apareció 10006/360000 (2.78 %) y 9904/360000 (2.75 %) respectivamente. Las 20 pruebas unitarias pasaron en una ejecución preliminar; la validación final se registra en S005. La tasa 3 % no exige cero falsos positivos; el 100 % describe solo este mecanismo y parámetros. Las subsemillas del PRNG hacen el resultado reproducible, no prueban independencia matemática entre corridas. La prueba detecta el patrón dirigido, no toda dependencia; la intercambiabilidad puede fallar también por deriva de la marginal. La resolución mínima de `p` es 0.005. No hay datos del cliente ni inferencia sobre su sistema.

**Revisión metodológica preliminar S006 (2026-11-26):** se leyó la memoria local v0.5.0 y el informe de Codex. Se recalcularon las expectativas teóricas de repeticiones para 3599 pares adyacentes: 3599/36 = 99.972222 y 3599 × (0.02 + 0.98/36) = 169.952778; son coherentes con las medias reportadas de 99.8 y 167.1. Se recalcularon los IC Wilson del 95 % para 3/100 (1.02545 %–8.45194 %) y 100/100 (96.30065 %–100 %). El mínimo p es 1/200 = 0.005. Se verificó que la corrección de Monte Carlo y la alternativa unilateral descritas son coherentes con el diseño condicionado a los conteos bajo intercambiabilidad. Esta revisión no reproduce las corridas, no inspecciona los tres archivos de E02 ni ejecuta las 21 pruebas; los resultados de ejecución siguen siendo evidencia reportada por Codex. No hay evidencia del sistema real.

**Revisión de código y reproducción independiente S007 (2026-11-26):** se inspeccionaron los tres archivos Python nuevos y el README de review/e02. Se comprobó el generador estacionario, el estadístico de repeticiones, las permutaciones sobre copias, la conservación de conteos, los empates, la corrección Monte Carlo, la regla de rechazo y el cálculo de Wilson; no se identificaron defectos bloqueantes dentro del alcance sintético. Se reprodujo la lógica de E02 por separado en Python 3.13.5 con las semillas y parámetros publicados: independiente 3/100 rechazos, media 99.77, categoría 1: 10006; dependiente 100/100 rechazos, media 167.13, categoría 1: 9904. Coincide con las cifras redondeadas de Codex. No se ejecutó la suite original de 21 pruebas desde ChatGPT: la conexión GitHub permitió leer los archivos, pero el entorno local no pudo resolver github.com. La ejecución independiente no sustituye la ejecución de la suite original. Mejoras no bloqueantes: prueba explícita de no mutación de entrada, prueba de borde p=0.05 y, cuando se justifique, centralización de validadores. No hay datos ni evidencia del cliente.

### Validación sintética del contrato preliminar — S011

En Python 3.14.2, `python -m src.experiment_data_validation` procesó cinco eventos inventados: dos válidos y tres inválidos. Las incidencias fueron resultado booleano fuera de tipo/rango, identificador duplicado y etiqueta conflictiva en dos filas, y disponibilidad posterior a revelación en otra. El motor valida únicamente el perfil `synthetic`; normaliza marcas con zona a copias UTC, exige tiempos compartidos para contexto no nulo y pone en cuarentena todos los ID duplicados dentro de la sesión. No certifica procedencia, semántica de conteos ni completitud de historial; no analiza datos reales. La suite completa pasó 26/26 pruebas en 0.104 s en la ejecución final, incluidas cinco pruebas nuevas del motor. E00, E01 y E02 conservaron sus salidas reproducibles descritas anteriormente.

## 11. Flujo de trabajo y actualización de la memoria

1. Antes de trabajar: leer `PROJECT_MEMORY.md`, `AGENTS.md`, código y pruebas relevantes; verificar rama y estado del repositorio.
2. Seleccionar una tarea pequeña del backlog y definir aceptación. No asumir decisiones que no han sido aprobadas.
3. Implementar, ejecutar pruebas, revisar diff y registrar comandos, resultados reales y limitaciones.
4. Actualizar el resumen, backlog, decisiones, evidencias y siguiente paso en esta memoria. No borrar decisiones históricas; marcar reemplazos. No copiar conversaciones completas ni secretos.
5. Según D014, cada tarea de Codex debe identificar la rama de revisión, ejecutar pruebas, revisar el diff y los archivos nuevos, actualizar memoria, confirmar solo los cambios pertinentes y publicarlos en la rama indicada si las comprobaciones pasan y no hay material confidencial. Reportar SHA y enlace, rama local/remota y estado final; no hacer push directo a main, force-push ni merge sin aprobación humana. Si falla una comprobación o existe incertidumbre de publicación, detenerse y reportarla. La revisión remota precede a la integración. La historia Git conserva versiones previas; las conversaciones no son la única fuente de continuidad.
6. En una conversación nueva, aportar este archivo o solicitar su lectura desde un repositorio accesible. ChatGPT no sincroniza automáticamente el archivo local; Codex debe abrir el repo correcto. No afirmar que el archivo se actualizó sin una escritura verificada.

Formato mínimo por sesión: fecha, tarea, cambios, pruebas ejecutadas y resultado, decisiones nuevas, pendientes, próximo paso y referencia al commit si existe (no inventar hashes).

Cuando la memoria crezca, trasladar detalles extensos a archivos `docs/experiments/`, `docs/adr/` o reportes y enlazarlos aquí, conservando el resumen operativo y la trazabilidad. El usuario pidió guardar todo lo relevante, no duplicar datos brutos o contenido sensible.

## 12. Historial de sesiones

### 2026-11-25 — S001: diseño e inicialización

- Definidos el problema, hipótesis, límites de alcance, referencia teórica, roadmap y arquitectura candidata.
- Preparados memoria, instrucciones para agentes, README, exclusiones de Git y control sintético local.
- Control sintético E00 ejecutado en el entorno de preparación: cuatro pruebas superadas; resultados en sección 10.
- Sin conexión al cliente; no se afirma acceso ni predictibilidad. Sin repositorio remoto confirmado.
- Próximo paso: descargar, revisar, ejecutar control y pruebas en Windows/VS Code; crear repo privado y confirmar alcance del cliente.

### 2026-11-25 — S002: reproducción local y publicación inicial

- El responsable compartió salida de PowerShell y captura de GitHub; se confirma la inicialización, reproducción de E00 y sincronización inicial según esa evidencia.
- Entorno local: Windows / PowerShell, Python 3.14.2, Git 2.50.0.windows.1. No se instalaron dependencias adicionales para E00. Los avisos LF/CRLF no bloquearon el commit.
- Rama `main` enlazada a `origin/main`; commit inicial `a0b32a9`.
- Incidencia I001: el repositorio figura como **Public** en la captura. Cambiar a **Private** y comprobar el historial de exposición; si hubiera información confidencial o secretos, evaluar exposición y rotar credenciales. No añadir datos del cliente al repositorio.
- Se mantiene la separación entre hechos, hipótesis y evidencia. No se ha conectado al sistema del cliente ni se ha confirmado el alcance de autorización.
- Próximo paso: confirmar privacidad, sincronizar esta memoria, luego diseñar e implementar T006/E01 (control sintético con sesgo conocido), seguido de E02 (dependencia temporal sintética). En paralelo, preparar T004/T005 antes de usar datos reales.
- Criterio propuesto para E01: predefinir un generador uniforme de control, otro con distribución sintética sesgada, tamaño de muestra, prueba de uniformidad, nivel de significación y semillas; medir falsos positivos y detección en múltiples corridas. No afirmar hallazgos del cliente.
- Esta actualización de memoria se entregó como archivo local descargable; todavía no se ha confirmado su commit ni cambio de visibilidad en GitHub.

### 2026-11-25 — S003: decisión de publicación e inicio de Sprint 01

- El responsable ratificó que el repositorio permanecerá público. D006 sustituye la propuesta anterior de visibilidad privada; I001 queda cerrada como decisión de visibilidad, no como evaluación de exposición.
- Salida aportada: `git status` indica rama `main` sincronizada con `origin/main` y árbol limpio; `git diff -- PROJECT_MEMORY.md` no muestra cambios; el intento de commit no creó un commit y `git push` indica `Everything up-to-date`. No se conoce la versión efectiva de la memoria en el repositorio. El archivo adjunto a S003 sí es v0.2.0. Verificar el archivo versionado con `git show HEAD:PROJECT_MEMORY.md` y sustituir el archivo de la raíz por v0.3.0 antes de confirmar sincronización.
- E01: plan propuesto, no ejecutado. Implementar un control uniforme y otro sintético sesgado, conteos de las 36 categorías, estadístico chi-cuadrado de Pearson y decisión con alfa 0.05 y 35 grados de libertad; 3 600 observaciones por corrida, 100 corridas independientes por escenario, semillas reproducibles y probabilidad 0.08 para una categoría sintética con las 35 restantes equiprobables. Parámetros ilustrativos de validación del laboratorio, no tamaño muestral definitivo para el cliente. Reportar tasas observadas de rechazo y sus denominadores, sin exigir falsos positivos nulos ni prometer detección perfecta. Verificar que las frecuencias esperadas sean suficientes y que el umbral provenga de la distribución chi-cuadrado.
- Propuesta de implementación: `src/statistical_audit.py`, `src/experiment_e01.py`, `tests/test_statistical_audit.py` y documentación de ejecución; conservar E00 y sus pruebas. Puede usarse la biblioteca estándar con umbral fijo documentado para esta prueba; no incorporar dependencias si no hacen falta. Codex es opcional y debe leer esta memoria y AGENTS.md antes de trabajar.
- Próximo paso: sincronizar la memoria, implementar y ejecutar E01 y sus pruebas en local, registrar resultados reales y limitaciones; después E02. T004/T005 siguen pendientes y el uso de datos reales está bloqueado. No se ha modificado directamente el repositorio ni se ha ejecutado E01.

### 2026-11-25 — S004: implementación y publicación de E01

- Codex implementó los tres archivos de E01 y actualizó README y memoria; reportó 13 pruebas aprobadas y `git diff --check` sin errores. Se conservó E00. La memoria remota reporta otra ejecución de 13 pruebas y `git diff --cached --check` sin errores antes de publicar.
- Commit funcional [`1fb94778c988053a600538065cc6611f1ddb9106`](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/commit/1fb94778c988053a600538065cc6611f1ddb9106), `feat: add synthetic E01 bias detection`; commit documental [`ec0d381f98fe96348e10ec70404bcebf052d7391`](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/commit/ec0d381f98fe96348e10ec70404bcebf052d7391), `docs: record E01 GitHub publication`. Ambos fueron comprobados por el conector GitHub. No se cambió visibilidad ni se conectó al cliente.
- Incidencia I002: la memoria de GitHub en `ec0d381` indica versión 0.1.0 y renumera S002/S003 y D006/D007 respecto de la versión 0.3.0 adjunta, perdiendo parte de la continuidad. Esta propuesta conserva la historia anterior y añade los hechos posteriores, con correspondencia explícita de ADR. I001 se mantiene cerrada por decisión de visibilidad pública. I002 se cerrará tras revisar, guardar y confirmar esta versión en Git.
- Revisión independiente: resultados de E01 reproducidos en Python 3.13.5 y cuantil verificado; suite original no ejecutada por ChatGPT (ver sección 10). No se hizo commit ni push desde ChatGPT.
- Próximo paso propuesto: E02, control sintético de independencia temporal, manteniendo E00/E01. Definir antes de implementar una hipótesis nula de independencia y una alternativa sintética con marginal uniforme; calibrar el método mediante permutación y corridas reproducibles, distinguir dependencia de sesgo marginal y reportar incertidumbre. No aplicar a sistemas reales hasta aprobar T004/T005 y T007. No se ha implementado E02.

### 2026-11-26 — S005: E02 sintético y memoria reconciliada

- Se leyó íntegramente la reconciliación 0.4.0 recibida como `PROJECT_MEMORY (6).md` y se trasladó al nombre canónico `PROJECT_MEMORY.md`; la versión local pasa a 0.5.0 sin eliminar S001–S004 ni reutilizar D001–D008. I002 queda resuelta en el árbol local, pendiente de revisión y commit; no se afirma sincronización con GitHub.
- Antes de ejecutar E02 se fijaron en README H0, H1 dirigida, estadístico, permutaciones, regla de rechazo, semillas, tamaño y limitaciones. Se implementaron `src/temporal_audit.py`, `src/experiment_e02.py` y `tests/test_temporal_audit.py`; se actualizó README y esta memoria. D009 registra la decisión metodológica. E00 y E01 no se modificaron.
- Validación final en Python 3.14.2: `python -m src.baseline` terminó correctamente (2.75 % selector uniforme; 2.80 % frecuencia histórica); `python -m src.experiment_e01` reprodujo 4/100 y 100/100 rechazos; `python -m src.experiment_e02` obtuvo 3/100 y 100/100 rechazos, con intervalos y frecuencias detallados en sección 10; `python -m unittest discover -s tests -v` aprobó 21/21 pruebas; `git diff --check` salió con código 0 y solo advirtió la futura conversión LF/CRLF de dos documentos.
- Limitaciones: el control positivo representa un solo tipo de dependencia con marginal uniforme; el contraste es unilateral de repeticiones y depende de intercambiabilidad bajo H0. Los intervalos de Wilson describen incertidumbre de la tasa sobre 100 corridas seudoaleatorias. No se usaron datos del cliente ni se extrajeron conclusiones sobre él.
- Pendiente: revisión humana de E02 y de la memoria 0.5.0; después, formalizar T005 y el alcance T004 antes de cualquier dato real. No se ejecutó commit ni push en esta sesión.

### 2026-11-26 — S006: revisión metodológica preliminar de E02

- El responsable compartió la respuesta de Codex y la memoria local 0.5.0. Se comprobó que conserva S001–S005, D001–D009, las hipótesis y el objetivo final. No se renumeraron sesiones ni decisiones.
- Se verificó matemáticamente la coherencia de las expectativas, los intervalos de Wilson y la resolución mínima del valor p; detalles en sección 10. No se reprodujeron las simulaciones ni se ejecutaron los archivos originales de E02 desde ChatGPT. Las 21 pruebas aprobadas y las tasas de rechazo corresponden a la ejecución local reportada.
- Revisión de código pendiente: comprobar generación y validación de entradas, estadístico de repeticiones (incluidos casos límite), permutaciones que preserven conteos sin modificar la entrada, empates y corrección Monte Carlo, separación de subsemillas, intervalos y reproducibilidad; confirmar ausencia de regresiones con la suite. La revisión de la implementación debe distinguirse de la revisión metodológica.
- Propuesta de flujo: publicar los cambios sintéticos en una rama de revisión `review/e02` o aportar los archivos/diff para inspección, revisar y luego integrar en `main` por decisión del responsable. No se ha creado ninguna rama ni se ha hecho commit o push desde ChatGPT. I002 queda pendiente de verificar en GitHub. El repositorio sigue público por decisión D006; no publicar material confidencial.
- Próximo hito: tras la revisión de E02, formalizar T004 (alcance y autorización) y T005 (protocolo científico y tamaño muestral); mantener E03/E04 sobre el cliente bloqueados hasta contar con autorización y datos adecuados. No se ha comenzado la fase de datos reales ni se ha demostrado predictibilidad del sistema.
- Esta revisión se entrega como propuesta de memoria v0.5.1 para integrar localmente sin sobrescribir cambios posteriores.

### 2026-11-26 — S007: publicación en rama y revisión de E02

- Según la terminal aportada, se creó `review/e02`, se agregaron únicamente los cinco archivos previstos, `git diff --cached --check` no mostró errores, se creó el commit `ffca9dd` y se publicó la rama. Los avisos LF/CRLF no bloquearon el flujo.
- GitHub confirmó el [commit `ffca9ddb7e7d2a44d0781994f1f73a9c94237751`](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/commit/ffca9ddb7e7d2a44d0781994f1f73a9c94237751). La comparación con `main` (`ec0d381`) indica un commit por delante, ninguno por detrás, cinco archivos afectados, 420 inserciones y 29 eliminaciones; no se modificaron los archivos de E00/E01.
- Se completó la revisión estática de E02 y la reproducción independiente de sus dos escenarios; resultados y límites en sección 10. Las 21 pruebas originales siguen siendo evidencia de la ejecución local de Codex, no de una ejecución de ChatGPT. Se recomienda integrar tras sincronizar la memoria y revisar los cambios.
- Continuidad: el archivo remoto en `review/e02` es v0.5.0, con S001–S005 y D001–D009; su blob Git `618da8672d1271ca1551328b8e0c063278acd6b8` coincide con la memoria v0.5.0 aportada previamente. El adjunto actual v0.5.1 tiene blob normalizado `049be49600323584c30a1647ecbf965de3c7671e`, conserva S006 y no coincide con el remoto. I002: historial S001–S005 recuperado en rama de revisión, pero falta confirmar S006/S007 y la integración en main. No se presume la causa de la discrepancia.
- Se prepara esta memoria v0.5.2 partiendo del adjunto v0.5.1, conservando S001–S006 y D001–D009. Próximo paso: reemplazar el archivo canónico local, verificar versión, revisar diff, commit documental y push a review/e02; comprobar el contenido remoto y abrir/integrar pull request a main tras aprobación humana. No se hizo commit, push ni merge desde ChatGPT.
- Tras integración, priorizar T004/T005: definir alcance autorizado, requisitos de imparcialidad, disponibilidad de datos y protocolo científico. E03/E04 sobre datos del cliente siguen bloqueados; se pueden diseñar controles genéricos sintéticos si se justifica. El objetivo final sigue siendo evaluar predictibilidad con evidencia y recomendar mitigaciones/revalidación, no afirmar una vulnerabilidad.

### 2026-11-26 — S008: integración de E02 y cierre de continuidad documental

- El responsable aportó la terminal de Git: verificó v0.5.2 en la raíz y en HEAD, creó `2d37e23` (`docs: record independent E02 validation`), publicó la rama, cambió a `main` y ejecutó `git pull --ff-only origin main`. La salida muestra fast-forward de `ec0d381` a `982c079` y árbol de trabajo limpio. El aviso LF/CRLF no bloqueó el flujo; `git diff --cached --check` no mostró errores.
- GitHub confirmó el [merge del PR #1 en `982c07960fc983b499da99df58452a3c8b9d441b`](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/commit/982c07960fc983b499da99df58452a3c8b9d441b). La comparación `review/e02...main` indica un commit por delante, ninguno por detrás, ancestro común `2d37e23b103223c74e6ade104c6a4fe1d7f71ea2` y cero archivos diferentes. El repositorio sigue público y su rama por defecto es `main`.
- El blob de la memoria v0.5.2 publicada en `main` es `bcc7e02456bc040b75f4f3f20fc6025e8ea01661`. La huella Git calculada sobre el adjunto del responsable coincide exactamente. Se verificaron S001–S007 y D001–D009 y se conservan las hipótesis y el objetivo. I002 queda cerrada; los estados antiguos de las sesiones se conservan como historia, no como pendientes vigentes.
- T006 queda completada en el alcance de los controles sintéticos. E00, E01 y E02 están en `main`; las 21 pruebas aprobadas corresponden a la ejecución local anterior reportada por Codex. No se ejecutó una nueva suite tras el merge en esta sesión; la verificación de Git no sustituye las pruebas de ejecución.
- Próximo paso propuesto: T004/T005, preparar borradores de alcance autorizado, requisitos de imparcialidad, protocolo científico y contrato preliminar de datos; identificar información faltante y criterios para habilitar T007. No dar por aprobada la autorización ni fijar el tamaño muestral del cliente sin información suficiente. Los controles contextuales pueden diseñarse exclusivamente en simulación genérica, sin datos ni interacción real. No hay evidencia de predictibilidad del cliente ni autorización documentada en esta memoria.
- Se prepara v0.5.3 como actualización documental incremental. No se han realizado commits, pushes ni modificaciones del repositorio desde ChatGPT en esta sesión. La publicación de esta versión debe verificarse después de su integración local.

### 2026-12-02 — S009: borradores de alcance, contrato y protocolo

- Se leyó la memoria local 0.5.3 y se comprobó `main` en `982c079`; se conservó la modificación local previa de la memoria. Se revisaron README, AGENTS.md, código y pruebas de E00–E02. No se cambiaron los experimentos ni sus pruebas.
- Se prepararon `docs/AUDIT_SCOPE.md`, `docs/DATA_CONTRACT.md` y `docs/SCIENTIFIC_PROTOCOL.md`, y se enlazaron desde README y esta memoria. D010 registra la separación documental. Son propuestas genéricas sin características verificadas del cliente, autorización ni tamaño muestral fijado.
- Coherencia revisada: los tres documentos mantienen T004/T005 pendientes, T007 bloqueada, datos reales fuera del repositorio, campos contextuales condicionados a disponibilidad previa y separación cronológica de entrenamiento, validación y prueba. El ejemplo con `elapsed_seconds` permanece nulo hasta confirmar su semántica.
- Validación local: `python -m unittest discover -s tests -v` aprobó 21/21 pruebas; `git diff --check` terminó con código 0 y un aviso LF/CRLF de `PROJECT_MEMORY.md`. Son comprobaciones del código existente y del diff seguido por Git; no validan un contrato contra datos reales.
- Pendientes: revisión humana de los borradores, confirmación del alcance y permiso por el cliente (T004), semántica y disponibilidad de campos, preregistro y cálculo de tamaño muestral (T005), y luego validación de una exportación autorizada fuera del repositorio para T007. No se realizó commit ni push; la versión 0.6.0 permanece local.

### 2026-12-02 — S010: revisión documental T004/T005

- Se inspeccionaron los seis adjuntos del responsable: AUDIT_SCOPE.md, DATA_CONTRACT.md, SCIENTIFIC_PROTOCOL.md, AGENTS.md, README.md y PROJECT_MEMORY.md v0.6.0. Comparación con la memoria v0.5.3 previamente entregada: las sesiones S001–S008 y filas ADR D001–D009 son idénticas; se conservan S009, D010, H01–H06 y el objetivo final. Se analizaron ambos ejemplos JSON del contrato y se verificó que son sintácticamente válidos. README enumera las rutas de los documentos, pero no las convierte en enlaces Markdown navegables. Los 21 tests aprobados y el resultado de git diff --check corresponden al informe local de Codex; ChatGPT no ejecutó esos tests ni verificó el diff de trabajo en esta sesión. No se consultó el estado remoto ni se realizaron cambios en Git.
- Revisión favorable como borradores genéricos, condicionada a correcciones: (1) AUDIT_SCOPE exige validar el contrato con muestras autorizadas antes de importar cualquier evento real, lo que crea una dependencia circular; separar permiso específico y controles de seguridad para una muestra piloto de calidad, validación del contrato y autorización/preregistro para el análisis confirmatorio. No confundir piloto con permiso ya concedido. (2) DATA_CONTRACT debe distinguir instante de observación, disponibilidad efectiva para el observador autorizado y momento de revelación; una única marca temporal compartida solo sirve si todos los campos comparten una captura verificable, de otro modo documentar tiempos por campo o excluir los ambiguos. Exigir orden inequívoco dentro de la fuente/corrida; definir alcance de unicidad y tratamiento de empates, duplicados y discontinuidades; no inferir continuidad entre sesiones. (3) SCIENTIFIC_PROTOCOL debe distinguir datos piloto/exploratorios de la prueba confirmatoria, precisar la métrica primaria antes de la evaluación y mantener sin fijar tamaño, potencia y cortes reales hasta que se acuerden los insumos. (4) Convertir las referencias de README a documentos locales en enlaces relativos navegables. Son propuestas de mejora, no cambios ya implementados.
- Próximo paso propuesto: Prompt 004 para corregir los tres documentos y añadir un validador genérico de eventos sintéticos local, sin conectores ni importación real. Validar tipos estrictos, faltantes, rango, tiempos UTC, orden, unicidad y conflictos según el contrato revisado; probar ejemplos válidos e inválidos, no imponer reglas de negocio desconocidas. Mantener E00–E02, ejecutar pruebas y registrar evidencias. La futura implementación sintética no desbloquea T007 real ni sustituye la aprobación del cliente. Preparar rama de revisión y publicación solo tras revisar el diff y autorización del responsable.
- T004/T005 permanecen pendientes de aprobación, tamaño muestral y semántica; T007 real sigue bloqueada. No hay evidencia de predictibilidad del cliente. El repositorio continúa sujeto a D006 (público; sin datos ni hallazgos confidenciales). Esta actualización v0.6.1 conserva la memoria original y registra únicamente la revisión, no afirma que las correcciones se hayan aplicado ni que exista autorización. No se realizó commit ni push.

### 2026-12-02 — S011: corrección T004/T005 y motor de validación sintético

- Se partió de la memoria local v0.6.1 con S001–S010 y D001–D010; se conservaron sus modificaciones sin restaurar documentos. Rama `review/data-validation`, HEAD local `d7df2f0`; no se consultó ni cambió el remoto. Se leyeron memoria, instrucciones, README, tres documentos, código y pruebas.
- Se corrigieron `docs/AUDIT_SCOPE.md`, `docs/DATA_CONTRACT.md` y `docs/SCIENTIFIC_PROTOCOL.md`: tres puertas distintas para piloto, contrato y confirmación; captura, disponibilidad y revelación separadas; unicidad por fuente/sesión, orden inequívoco con simultáneos y sin continuidad presumida; datos piloto/exploratorios separados de prueba confirmatoria. README enlaza los documentos con rutas relativas y explica el motor. D011 registra estas decisiones como borrador.
- Se añadieron `src/data_contract.py`, `src/data_validation.py`, `src/experiment_data_validation.py` y `tests/test_data_validation.py`. El perfil sintético exige `event_id`, `session_id`, `sequence_number`, `result_at_utc`, `result` y `source=synthetic`; verifica tipos estrictos, nulos, rango, arreglo de 36, números finitos, fechas ISO con zona, orden y conflictos. Devuelve `ValidationReport` con copias normalizadas e incidencias; no modifica entradas. D012 registra la cuarentena de todas las filas con ID duplicado. No se impuso igualdad entre selecciones y participantes.
- Comandos ejecutados y resultados: `python --version` → 3.14.2; `python -m src.experiment_data_validation` → 5 procesados, 2 válidos, 3 inválidos; `python -m unittest discover -s tests -v` → 26 pruebas OK en 0.104 s en la ejecución final; `python -m src.baseline` → 8000/2000 y 2.78 %, 2.75 %, 2.80 %; `python -m src.experiment_e01` → 4/100 y 100/100 rechazos; `python -m src.experiment_e02` → 3/100 y 100/100 rechazos. Los dos ejemplos JSON del contrato pasaron el validador (2/2). `git diff --check` terminó con código 0; Git avisó solo de conversión futura LF/CRLF en archivos seguidos. Se revisaron los cuatro archivos nuevos no seguidos por Git y no tienen espacios al final de línea.
- Límites: los documentos siguen siendo propuestas; una cadena `source=synthetic` es una declaración, no una certificación de origen. Los tiempos contextuales compartidos no sirven para disponibilidad heterogénea; `previous_result` no puede comprobarse completamente con un lote parcial; no se conocen reglas del cliente. T004/T005 siguen pendientes de aprobación y semántica; T007 real permanece bloqueada. Próximo paso: revisión humana del diff y confirmación documentada de las puertas de autorización, semántica temporal y protocolo antes de cualquier piloto real. No se hizo commit, push ni merge.

### 2026-12-02 — S012: revisión remota del motor de validación sintético

- El responsable comunicó el push a `review/data-validation`. GitHub confirmó el [commit `f3c242dd537711a009bc32aa2c797c32b3faaf81`](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/commit/f3c242dd537711a009bc32aa2c797c32b3faaf81), mensaje `feat: add synthetic data validation engine`. Comparación con `main` (`d7df2f078f1422c12fd8149d53860af95de12e37`): un commit por delante, ninguno por detrás, nueve archivos afectados, 404 inserciones y 21 eliminaciones. Se leyeron los cuatro Python nuevos, los tres documentos, README y memoria; los archivos E00–E02 no figuran modificados. No se hizo merge ni escritura remota.
- Continuidad: el blob Git de la memoria remota v0.6.2 es `705202f716ff5224ad9da898ef9b4f5a1d830fc1`, idéntico a la huella Git del adjunto recibido. Conserva S001–S011, D001–D012, H01–H06 y el objetivo final. Se actualizan el estado vigente y el resumen del contrato (session_id, sequence_number, available_at_utc) sin alterar las sesiones históricas ni dar por aprobado el contrato real.
- Revisión favorable de arquitectura, validación de tipos y rangos, cuarentena de ID duplicados, copias normalizadas, separación de puertas de piloto/contrato/confirmación, separación exploratoria/confirmatoria y enlaces relativos. Las 26 pruebas, los cinco eventos de demostración (2 válidos/3 inválidos) y las salidas E00–E02 corresponden a Codex, no a una nueva ejecución de ChatGPT. El intento de descargar el archivo Python original por raw.githubusercontent.com falló por DNS. Se realizó revisión estática de los archivos remotos y se ejecutaron pruebas aisladas de las funciones datetime de Python 3.13.5, no la suite original.
- Hallazgos a corregir antes del merge: (1) `_utc` captura solo ValueError; conversiones a UTC fuera del rango representable (por ejemplo `0001-01-01T00:00:00+01:00`) producen OverflowError en Python 3.13.5 y pueden abortar el lote. (2) La expresión regular admite offsets con minutos fuera de 00–59; `datetime.fromisoformat` en Python 3.13.5 acepta `+00:60` y `+01:99` normalizándolos. También admite fracciones superiores a seis cifras truncándolas; definir un subconjunto explícito de precisión soportada y rechazar entradas no representables sin pérdida (o documentar una estrategia exacta). Verificar estos casos en Python 3.14.2 con pruebas de regresión. (3) `validate_events` compara orden solo contra la última fila aceptada; con igual sequence_number y distintos event_id conserva la primera y rechaza la segunda, pese a la ambigüedad. Proponer cuarentena simétrica de posiciones duplicadas por fuente/sesión; documentar tratamiento de retrocesos, filas descartadas y discontinuidades, sin reordenar ni elegir etiquetas arbitrariamente. (4) `previous_result` solo se comprueba en tipo/rango y tiempos compartidos; no se contrasta con historial. Antes de admitirlo como predictor, separar validez estructural de elegibilidad, excluir o marcar como no verificado cuando no hay evidencia suficiente y detectar contradicciones demostrables dentro de la sesión, sin inferir continuidad entre huecos o sesiones. No certificar que el historial sea completo.
- Próximo paso propuesto: Prompt 005, endurecimiento acotado en la misma rama, documentar política temporal, de secuencia y de elegibilidad, añadir regresiones para bordes de fecha, offsets, precisión, secuencias duplicadas y contexto previo no verificable; comprobar que un registro inválido no aborta el lote. Ejecutar demostración, E00–E02 y suite completa, revisar diff, actualizar memoria incrementalmente a v0.6.4 y añadir S013 y decisiones si corresponden. Publicar tras revisar localmente, luego revisar nuevo commit antes de PR a main. No se ha aplicado ninguna corrección de código en S012. Tras integración, priorizar un flujo sintético de análisis de calidad y evaluación estadística contextual genérica, y confirmar T004/T005 en paralelo; no usar datos reales ni ofrecer predicciones operativas. T007 real sigue bloqueada; no hay evidencia sobre predictibilidad del cliente.

### 2026-12-02 — S013: endurecimiento del validador sintético

- Se leyó la memoria local v0.6.3 no confirmada en Git y se conservó S012 y su diff previo; se revisaron AGENTS, README, los tres documentos, código, pruebas, rama `review/data-validation` y HEAD `f3c242d`. No se restauró ni sobrescribió la memoria anterior.
- Hallazgo temporal S012: `_utc` podía abortar el lote por `OverflowError`, aceptar offsets de minutos inválidos y truncar fracciones superiores a seis cifras. Corrección: capturar `OverflowError` y restringir ISO 8601 a segundos obligatorios, 1–6 cifras fraccionarias opcionales y offset `Z` o `±HH:MM` con horas 00–23/minutos 00–59. La regresión en Python 3.14.2 rechaza `0001-01-01T00:00:00+01:00`, `+00:60`, `+01:99` y siete cifras, y procesa después un evento válido sin mutar entradas.
- Hallazgo de secuencia S012: se retenía la primera fila con posición duplicada. Corrección: cuarentena de **todas** las filas con igual (`source`, `session_id`, `sequence_number`), aun con ID distintos; retrocesos se invalidan sin reordenar. Las filas descartadas no avanzan la referencia; huecos se permiten estructuralmente, pero impiden verificar historia inmediata. La prueba comprueba ambas filas ambiguas y aislamiento entre sesiones.
- Hallazgo histórico S012: `previous_result` solo recibía validación de tipo/rango. Corrección: `ValidationReport.eligibility` separa aptitud del campo de la validez estructural. Verifica predecesor válido contiguo en el mismo lote/sesión, etiqueta coincidente y revelación estrictamente anterior a captura; informa contradicción, falta de disponibilidad o evidencia insuficiente. Un campo no elegible se excluye de cualquier evaluación predictiva futura, aunque la fila siga estructuralmente válida. No se certifica completitud de un lote parcial.
- Cobertura: `tests/test_data_validation.py` añade tres pruebas de regresión que fallaban con el comportamiento de S012; la suite pasó 29/29 en 0.097 s. `python -m src.experiment_data_validation`: 5 procesados, 2 válidos, 3 inválidos, con incidencias de etiqueta, ID, posición y tiempo. `python --version`: 3.14.2. `python -m src.baseline`: 8000/2000, 2.78 %, 2.75 %, 2.80 %. `python -m src.experiment_e01`: rechazos 4/100 y 100/100. `python -m src.experiment_e02`: 3/100 y 100/100. `git diff --check`: código 0, solo avisos LF/CRLF. Se actualizaron `src/data_validation.py`, `tests/test_data_validation.py`, `docs/DATA_CONTRACT.md`, `README.md` y esta memoria; no se añadieron archivos.
- D013 resume la política metodológica. Límites: `source=synthetic` sigue siendo una declaración; disponibilidad heterogénea por campo y semántica real siguen sin confirmar; la elegibilidad se basa solo en evidencia del lote. T004/T005 pendientes y T007 real bloqueada. Próximo paso: revisión humana del diff local, luego decidir publicación e integración; obtener autorizaciones y contrato real antes de datos reales. No se hizo commit, push ni merge ni se declara aprobado el merge a main.

### 2026-12-02 — S014: revisión remota del endurecimiento y política de publicación

- El responsable reportó publicación de las correcciones S013. GitHub confirmó el [commit `686c372ed8980f9466c5e2f42595e1f6d671b657`](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/commit/686c372ed8980f9466c5e2f42595e1f6d671b657), `fix: harden synthetic data validation`. Comparación `main...review/data-validation`: base `d7df2f078f1422c12fd8149d53860af95de12e37`, dos commits por delante, ninguno por detrás, nueve archivos afectados, 527 inserciones y 27 eliminaciones. El último commit modifica memoria, README, contrato, validador y pruebas. E00–E02 no figuran modificados. No se hizo merge.
- Continuidad: memoria v0.6.4 adjunta, normalizada LF, blob Git `33871882cb82c6161b68cacf311a811e389efada`, coincide con la versión remota. La comparación de la memoria remota v0.6.2 con v0.6.4 confirma conservación íntegra de S001–S011 y D001–D012, además de H01–H06. La versión actual incluye S012/S013 y D013, sin renumeración. Se conserva el objetivo final.
- Revisión estática favorable de `src/data_validation.py`, `tests/test_data_validation.py`, `docs/DATA_CONTRACT.md`, README y AGENTS. Se comprobó que `_utc` limita fracciones a 1–6 cifras, exige offsets válidos y gestiona ValueError/OverflowError; la cuarentena de posiciones es simétrica y previa a la selección de filas; `EligibilityFinding` verifica `previous_result` solo contra un predecesor válido contiguo, con etiqueta coincidente y revelación estrictamente anterior a captura. Las tres regresiones cubren los hallazgos S012. Se ejecutaron 11 comprobaciones aisladas de una copia de `_utc` en Python 3.13.5 (8 entradas inválidas rechazadas y 3 válidas aceptadas, incluidos ambos extremos de desbordamiento y offset de 24 horas). No se ejecutó la suite original de 29 pruebas desde ChatGPT: el intento de obtener el código por raw.githubusercontent.com falló por DNS; no hay ejecuciones de GitHub Actions de tipo push asociadas al commit según la consulta. Las 29 pruebas, los 2/3 eventos válidos/inválidos y E00–E02 son evidencia local reportada por Codex.
- Revisión favorable para integrar el alcance sintético tras cierre documental y comprobaciones finales; no es certificación de origen, calidad real o aptitud predictiva general. Requisito del siguiente pipeline: `valid_events` conserva campos históricos no elegibles; los hallazgos usan índice original, no índice del subconjunto válido. Asociar correctamente cada hallazgo con la fila y excluir o enmascarar los `previous_result` no verificados; nunca inferir continuidad sobre huecos, sesiones o filas descartadas. Probar esa asociación y conservar trazabilidad. La elegibilidad histórica del lote no acredita otras variables ni completitud.
- D014, solicitada expresamente por el responsable: cada prompt de implementación debe incluir pruebas, revisión del diff, actualización de memoria, commit y push a la rama explícita de revisión si se satisfacen criterios y la publicación es segura. No implica merge automático ni publicar material confidencial; la integración en main queda bajo decisión humana. Actualizar AGENTS.md y README para mantener esta regla. No se ha escrito al remoto desde ChatGPT.
- Próximo paso: cierre documental en review/data-validation, con la memoria 0.6.5 y D014; comprobar suite y diff, publicar y verificar SHA; abrir PR e integrar tras aprobación. Después, diseñar en una nueva rama un pipeline local de eventos sintéticos, validación, reporte de calidad y conexión descriptiva con E00–E02, respetando sesiones, faltantes e incidencias. Considerar CI mínima para evidencias verificables de pruebas. T004/T005 continúan pendientes; T007 real bloqueada; no hay datos ni resultados del cliente ni predicciones operativas.

### 2026-12-02 — S015: cierre documental del motor sintético

- Se confirmó `review/data-validation`, HEAD funcional `686c372` y memoria local v0.6.5 con S001–S014, D001–D014 y H01–H06. La memoria v0.6.5 ya tenía cambios locales; se conservaron íntegros. Se leyeron AGENTS.md, README.md y los tres documentos de `docs/`. No se modificó el motor, las pruebas ni E00–E02.
- Se incorporó D014 en `AGENTS.md` y `README.md`: cada implementación identifica rama, lee memoria, ejecuta pruebas, revisa diff y archivos nuevos, actualiza memoria, confirma y publica solo archivos pertinentes en la rama de revisión si pasan las comprobaciones, e informa SHA y enlace. Prohibidos push directo a main, force-push y merge automático; la integración requiere aprobación humana.
- Verificación local en Python 3.14.2: `python -m src.experiment_data_validation` procesó 5 eventos sintéticos (2 válidos, 3 inválidos); `python -m unittest discover -s tests -v` aprobó 29/29 en 0.154 s; `python -m src.baseline` informó 8000/2000 y 2.78 %, 2.75 %, 2.80 %; `python -m src.experiment_e01` informó rechazos 4/100 y 100/100; `python -m src.experiment_e02`, 3/100 y 100/100. `git diff --check` pasó con código 0 y solo avisos LF/CRLF. No se observaron regresiones en estas ejecuciones.
- Próximo desarrollo tras revisión e integración humana: pipeline **exclusivamente sintético** de validación, reporte de calidad e integración descriptiva con E00–E02. Debe asociar `EligibilityFinding.index` al índice original del lote, enmascarar o excluir todo `previous_result` no elegible y conservar trazabilidad de filas descartadas, huecos y sesiones; probar esa asociación antes de cualquier análisis. No implementado en S015. T004/T005 siguen pendientes de aprobación y T007 bloqueada para datos reales. No hay datos ni resultados del cliente.

### 2026-12-02 — S016: integración comprobada del validador sintético

- Antes de modificar archivos se confirmó árbol limpio en `main`, `git fetch origin`, y `main == origin/main == 204c8b470d3a51834d941cf3772a9eda7c5bf19a`. `git merge-base --is-ancestor 0c282e8718833828bcd7fa0858ffe1e248f207a4 origin/main` terminó con código 0. El historial remoto muestra `204c8b4 Merge pull request #2 from CuevaBenjamin-dev/review/data-validation`; por tanto PR #2 está integrado en main. No se realizó merge local ni automático.
- La memoria de partida fue v0.6.6 con S001–S015, D001–D014 y H01–H06. Se creó `review/synthetic-pipeline` desde el SHA de main indicado; no existía trabajo local previo en esa rama. Se preservó todo el historial. T004/T005 pendientes y T007 bloqueada para datos reales.

### 2026-12-02 — S017: Synthetic Data Pipeline & Quality Engine

- Se añadieron `src/synthetic_events.py`, `src/data_pipeline.py`, `src/data_quality.py`, `src/experiment_pipeline.py`, `tests/test_synthetic_events.py`, `tests/test_data_pipeline.py`, `tests/test_data_quality.py` y `.github/workflows/ci.yml`; se actualizaron `README.md` y esta memoria. E00–E02 y el validador no se modificaron. D015 y D016 documentan trazabilidad, enmascaramiento histórico, denominadores descriptivos y CI mínima.
- El generador usa semillas maestras explícitas, subsemillas separadas, múltiples sesiones y tiempos inventados; reutiliza E01 uniforme/sesgado y E02 dependiente. `inject_defects` trabaja en copias. El pipeline asocia `EligibilityFinding.index` con el índice original, conserva originales, copias normalizadas, incidencias y cuarentena; separa `result` y solo expone `previous_result` cuando la elegibilidad es positiva. Los demás contextos no se habilitan automáticamente como candidatos.
- El reporte JSON informa filas e incidencias por separado, faltantes originales, cobertura, exclusión por elegibilidad, 36 frecuencias, sesiones, huecos, pares efectivos y repeticiones solo en filas adyacentes válidas de la misma sesión. En lote vacío usa denominadores cero y tasas `null`. No calcula valores p ni hace inferencia. Demostración real: uniforme válido, 12 procesados/12 válidos, 10 pares, 0 repeticiones; uniforme con defectos, 12 procesados/8 válidos/4 inválidos, 4 incidencias, 4 pares, 0 repeticiones y 4 `previous_result` excluidos; sesgado válido, 8/8, 7 pares y 2 repeticiones; dependiente válido, 8/8, 7 pares y 0 repeticiones. Estos tamaños pequeños ilustran el flujo, no estiman potencia ni prueban propiedades del cliente.
- Validación local: Python 3.14.2; `python -m src.experiment_pipeline` y `python -m src.experiment_data_validation` terminaron con código 0 (este último: 5 procesados, 2 válidos, 3 inválidos); `python -m unittest discover -s tests -v`: 38/38 OK en 0.159 s; `python -m src.baseline`: 2.78 %, 2.75 %, 2.80 % (8000/2000); `python -m src.experiment_e01`: 4/100 y 100/100 rechazos; `python -m src.experiment_e02`: 3/100 y 100/100. `git diff --check`: código 0; se revisó el contenido de los ocho archivos nuevos antes de publicar.
- CI mínima para push a `review/**` y PR hacia main, `contents: read`, Python 3.14.2, suite y demostración. SHAs de acciones oficiales comprobados contra tags Git `actions/checkout v4.2.2` y `actions/setup-python v6.0.0`. Resultado remoto de CI pendiente de verificar tras push; no se afirma aprobado.
- Límites: solo datos declarados sintéticos, PRNG de simulación y contextos inventados; las filas válidas no implican elegibilidad general. No se conectó al cliente ni se crearon modelos, API o almacenamiento. Próximo desarrollo: controles contextuales **sintéticos** E03/E04 con hipótesis y diseños predefinidos; revisión humana de esta rama antes de integrar. T004/T005 pendientes y T007 real bloqueada.

### 2026-12-02 — S018: revisión remota y diagnóstico de CI

- ChatGPT reportó revisión estática favorable del commit `46a648ee5645cade827a5a9f466594786ad1ac25`, PR #2 integrado en main mediante `204c8b470d3a51834d941cf3772a9eda7c5bf19a`, conservación de memoria S001–S017, D001–D016 y H01–H06, y rama `review/synthetic-pipeline` un commit por delante de main. Las 38 pruebas anteriores son evidencia local de Codex; ChatGPT no las volvió a ejecutar. Se verificó localmente árbol inicialmente limpio y HEAD `46a648e` antes de esta corrección.
- Según la revisión remota aportada por ChatGPT, la ejecución [46975299636](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/actions/runs/46975299636) falló en `actions/setup-python`: Python 3.14.2 x64 no estaba disponible para Ubuntu 26.04; la suite no se ejecutó. La consulta de trabajos mediante el conector de GitHub devolvió HTTP 500, por lo que el log exacto no se verificó de nuevo en esta sesión. El manifiesto oficial `actions/python-versions/versions-manifest.json` sí enumeró `python-3.14.2-linux-24.04-x64.tar.gz`; se comprobaron los SHA de los tags oficiales `actions/checkout` v4.2.2 y `actions/setup-python` v6.0.0. D017 registra la corrección elegida.

### 2026-12-02 — S019: cierre técnico local del reporte y workflow

- Archivos modificados: `.github/workflows/ci.yml`, `src/data_quality.py`, `tests/test_data_quality.py`, `README.md` y `PROJECT_MEMORY.md`. CI usa Ubuntu 24.04, Python 3.14.2, acciones oficiales fijadas a SHA, `persist-credentials: false` y `contents: read`; ejecuta versión, suite y demostración. No se añadieron dependencias ni servicios.
- El reporte separa `sessions` para identificadores válidos de `rows_without_valid_session` para ausentes, vacíos o espacios; el nombre literal `<sin sesión válida>` conserva su identidad. Informa presencia original, valores no nulos entre filas estructuralmente válidas y elegibilidad verificable de `previous_result`, con denominadores propios. Los faltantes originales siguen separados de exclusiones por elegibilidad. Los pares descriptivos siguen exigiendo adyacencia en el orden de entrada, misma sesión, validez y secuencia contigua: las sesiones intercaladas rompen el segmento y no se reordenan. D018 documenta estas decisiones.
- Validación local real: `python --version` informó 3.14.2; `python -m src.experiment_pipeline` y `python -m src.experiment_data_validation` terminaron con código 0 (este último procesó 5 eventos: 2 válidos, 3 inválidos); `python -m unittest discover -s tests -v` aprobó 41/41 pruebas en 0.134 s; `python -m src.baseline` reprodujo 8000/2000 y 2.78 %, 2.75 %, 2.80 %; `python -m src.experiment_e01` reprodujo rechazos 4/100 y 100/100; `python -m src.experiment_e02` reprodujo 3/100 y 100/100. `git diff --check` terminó con código 0 y avisos de conversión LF/CRLF. Se revisó el diff de los archivos funcionales y documentales; no hubo archivos nuevos. Ninguna ejecución local prueba que la CI remota haya pasado.
- Publicación y CI: commit funcional `442cd1d55244fee09bc51875a4e8e6d258cf20a8` publicado en `origin/review/synthetic-pipeline`; SHA local y remoto coincidieron y el árbol quedó limpio. La ejecución remota [46977859150](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/actions/runs/46977859150) terminó `completed/success`; el conector de GitHub confirmó éxito en checkout, setup-python, versión, suite y demostración. Esta anotación documental posterior genera una ejecución nueva cuyo estado debe verificarse por separado.
- Límites: cobertura estructural no acredita elegibilidad predictiva de los demás campos. Se usan exclusivamente datos sintéticos. T004/T005 siguen pendientes y T007 bloqueada para datos reales; E03/E04 contextuales sintéticos son el siguiente desarrollo, aún no iniciado. La integración del pipeline en main requiere revisión humana.

### 2026-12-02 — S020: cierre remoto e integración verificada del pipeline

- ChatGPT reportó revisión estática favorable de `442cd1d55244fee09bc51875a4e8e6d258cf20a8` y `9058d04aab2f5b805d9497b8b1bc62d552fe6349`, memoria v0.7.1 (S001–S019, D001–D018, H01–H06) coincidente con el blob remoto `32a4b71a725647b8f208e6c8e5d4a1722f8f95fa`, README coincidente con `7acba626e21dc29ea9bb0c5597b59518ce80db74`, y CI [46977859150](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/actions/runs/46977859150) y [46978088813](https://github.com/CuevaBenjamin-dev/rng-intelligence-lab/actions/runs/46978088813) exitosas. El log remoto último informó Python 3.14.2 y 41 pruebas OK en 0.060 s; ChatGPT revisó esa evidencia, sin nueva ejecución local propia.
- En esta sesión se confirmó árbol limpio, `git fetch origin`; `git merge --ff-only origin/main` informó que `main` ya estaba sincronizada con `origin/main == ddb1dd55fc4f717effe54b50b9b13e98bb432fc4`. `9058d04` resultó ancestro de `origin/main` con código 0. El historial identifica `ddb1dd5 Merge pull request #3 from CuevaBenjamin-dev/review/synthetic-pipeline`. No se hizo merge automático. Se creó `review/contextual-audit` desde ese main; no existía la rama ni trabajo previo en ella.

### 2026-12-02 — S021: controles contextuales sintéticos E03/E04

- Antes de las corridas principales se fijaron [E03](docs/experiments/E03.md) y [E04](docs/experiments/E04.md): H0 de igualdad de distribuciones entre dos grupos equilibrados, H1 de asociación; 100 corridas por escenario, 3600 observaciones/corrida, 199 permutaciones, α familiar 0.05 y Bonferroni 0.025 por experimento. E03 usa `viewer_count` inventado 12/120, controles uniforme, asociación artificial con V poblacional 0.15 y sesgo marginal sin asociación. E04 usa dos arreglos inventados de 36 conteos, concentración predefinida, control uniforme y asociación artificial con V poblacional `0.35/sqrt(5)`. La marginal de ambos controles positivos es uniforme en teoría. Semillas maestras y subsemillas están en los protocolos; un piloto técnico separado usó semilla 12345 y no alteró los parámetros.
- Se crearon `src/contextual_audit.py`, `src/contextual_simulation.py`, `src/contextual_experiment.py`, `src/experiment_e03.py`, `src/experiment_e04.py`, `tests/test_contextual_audit.py`, `tests/test_contextual_simulation.py` y los dos protocolos; se actualizaron README, memoria y protocolo científico general. Reutiliza validador y pipeline, conserva índices originales y separa contexto de etiqueta. Solo admite contexto conocido por simulación y tiempos previos; no cambia la política de `previous_result` ni habilita estos campos como predictores generales. El contraste omite categorías globalmente vacías, rechaza grupos vacíos y calcula Pearson y V; las permutaciones preservan márgenes, cuentan empates y usan corrección +1. D019–D020 documentan el diseño.
- Resultados principales reales de E03 (`python -m src.experiment_e03`, 100×3600, 199 permutaciones): control negativo 2/100 rechazos, tasa 2 %, Wilson 95 % [0.55 %, 7.00 %], V medio 0.0980; positivo 100/100, 100 %, [96.30 %, 100 %], V medio 0.1779; sesgo marginal sin asociación 1/100, 1 %, [0.18 %, 5.45 %], V medio 0.0974. E04 (`python -m src.experiment_e04`, mismos tamaños): negativo 0/100, 0 %, [0 %, 3.70 %], V medio 0.0973; positivo 100/100, 100 %, [96.30 %, 100 %], V medio 0.1851. Cada escenario agregó 180000 resultados por grupo y excluyó cero filas. Los programas imprimen las 36 frecuencias por grupo. El V muestral medio supera el V poblacional del mecanismo positivo debido también a variación muestral; no es una nueva calibración de los efectos.
- Validación local: `python --version` 3.14.2; `python -m src.experiment_e03`, `python -m src.experiment_e04`, `python -m src.experiment_pipeline`, `python -m src.experiment_data_validation`, `python -m src.baseline`, `python -m src.experiment_e01` y `python -m src.experiment_e02` terminaron con código 0; el validador procesó 5 eventos (2 válidos, 3 inválidos); E00 reprodujo 2.78 %, 2.75 % y 2.80 %; E01 reprodujo 4/100 y 100/100 rechazos; E02 reprodujo 3/100 y 100/100. Tras el ajuste final de tipo de `viewer_count`, `python -m unittest discover -s tests -v` aprobó 52/52 en 0.173 s. `git diff --check` pasó con código 0, incluidos archivos nuevos marcados con `git add -N`, con avisos LF/CRLF. Se revisó el diff completo antes de publicar. CI de esta rama pendiente de verificar tras push. No extrapolar los controles a H03/H04 del cliente. T004/T005 siguen pendientes y T007 bloqueada para datos reales. El siguiente desarrollo previsto es E05 sintético; no iniciado.

## 13. Preguntas pendientes al cliente

- ¿Qué función cumple el sistema? ¿Hay premios, dinero o apuestas? ¿Qué propiedad de aleatoriedad exige el producto?
- ¿El cliente autoriza explícitamente esta auditoría y qué activos, condiciones y técnicas permite?
- ¿Existe ambiente de pruebas o exportación de eventos? ¿Cuántos eventos se generan y con qué frecuencia?
- ¿Qué variables se conocen antes del resultado? ¿Los conteos son fiables y se puede obtener su marca temporal?
- ¿Hay versiones, reglas documentadas o código que se pueda revisar? ¿Se generan resultados en servidor o cliente?
- ¿Qué periodo, métricas, nivel de confianza y criterio de remediación se acordarán?

## 14. Referencias técnicas iniciales

- NIST SP 800-22 Rev. 1a: https://csrc.nist.gov/pubs/sp/800/22/r1/upd1/final (pruebas sobre secuencias binarias; no aplicar directamente a 1..36 sin un mapeo y justificación apropiados; no certifica seguridad).
- NIST SP 800-90A Rev. 1: https://csrc.nist.gov/pubs/sp/800/90/a/r1/final (DRBG; referencia de diseño para revisar cuando proceda).
- scikit-learn TimeSeriesSplit: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html (validación temporal).
- GitHub: https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository
- OpenAI Codex: https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex (instrucciones persistentes AGENTS.md).

Estas referencias son puntos de partida; verificar versiones aplicables y adecuación metodológica antes de adoptar estándares o pruebas específicas.
