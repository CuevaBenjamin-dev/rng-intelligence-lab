# Alcance propuesto de la auditoría — T004

**Estado:** borrador para revisión del responsable técnico y del cliente. No constituye autorización, contrato ni constatación de características del sistema. El repositorio es público: este documento contiene únicamente criterios genéricos. Ver [contrato preliminar](DATA_CONTRACT.md), [protocolo científico](SCIENTIFIC_PROTOCOL.md) y `PROJECT_MEMORY.md`.

## Propósito y límites

El objetivo final es evaluar con evidencia la distribución, independencia y posible predictibilidad de resultados declarados como enteros de 1 a 36, recomendar mitigaciones cuando proceda y revalidarlas. Los controles E00–E06 solo prueban el laboratorio con datos sintéticos; E00–E05 están integrados y E06 está en rama de revisión. No hay datos, acceso, autorización verificable ni hallazgos del cliente.

| Fase | Actividad propuesta | Estado |
|---|---|---|
| Preparación | Acordar preguntas, activos, fuentes, métricas, riesgos y responsables | Este borrador; T004 pendiente |
| Laboratorio | Controles sintéticos locales y pruebas reproducibles | E00–E05 integrados; E06 en revisión |
| Piloto de calidad | Recibir muestra mínima solo con permiso específico y controles de seguridad | Pendiente; no habilita análisis confirmatorio |
| Contrato validado | Revisar esquema, tiempos, procedencia y calidad con muestra piloto autorizada | Pendiente de piloto |
| Evaluación | Auditoría estadística y, solo si se justifica, comparación predictiva fuera de muestra | Bloqueada por T004, T005 y T007 |
| Mitigación | Informe privado, correcciones del responsable y revalidación autorizada | Condicional a hallazgos comprobados |

Quedan fuera de este alcance provisional las interacciones automatizadas con participantes, predicciones operativas para apuestas o decisiones contra personas, cambios en el sistema, pruebas de carga, captura de tráfico, acceso a producción, publicación de datos del cliente y afirmaciones de vulnerabilidad. Cualquier ampliación requiere un anexo de alcance firmado o aprobación equivalente verificable.

## Autorización requerida antes de datos reales

El titular o representante facultado debe documentar: identidad y contacto responsable; activos y entornos permitidos; propósito; fuente y mecanismo de entrega; campos permitidos y prohibidos; técnicas y volumen; ventana temporal; límites de uso, conservación y eliminación; responsables de incidentes; canal privado de resultados; condiciones de suspensión; y reglas de imparcialidad. La autorización debe distinguir exportación pasiva, pruebas en réplica y cualquier interacción activa. Ninguna de ellas se infiere de la existencia de una URL o de la posibilidad técnica de observar una interfaz.

## Información que falta confirmar con el cliente

1. Función del sistema, reglas de negocio, premios o dinero, y propiedad de aleatoriedad esperada; jurisdicción y obligaciones aplicables serán evaluadas por el responsable competente si corresponde.
2. Implementación y versiones del generador, lugar donde se produce el resultado, reglas adaptativas si existen y cambios históricos. Las referencias a espectadores o selecciones son hipótesis, no hechos verificados.
3. Entorno de pruebas o exportación disponible, titular de los datos, periodo, volumen, frecuencia, integridad y procedencia de los eventos.
4. Instante exacto en que se conocen `viewer_count`, `participant_count` y `selections_1_to_36`, cuándo se cierran selecciones y cuándo se revela el resultado; relojes, zonas horarias y latencia.
5. Semántica de cada conteo, faltantes, duplicados, cambios de versión y disponibilidad de variables desde el punto de vista externo frente al interno.
6. Riesgo de identificación, tratamiento permitido, retención, acceso, canal de reporte y criterio de suspensión.

## Privacidad, seguridad e imparcialidad

Usar solo los campos necesarios, preferir agregados y evitar identificadores personales, credenciales, cookies, tokens y datos brutos de participantes. Guardar cualquier exportación aprobada fuera de este repositorio público, con acceso restringido y plazo de retención acordado. No alterar probabilidades ni interferir en sorteos. Separar hechos reportados, hipótesis y evidencia; una asociación no demuestra causalidad ni intención. Los hallazgos específicos se comunicarán solo por el canal privado autorizado.

## Puertas separadas para datos reales

1. **Muestra piloto:** antes de recibirla, obtener permiso específico y verificable del titular para fuente, campos, volumen, periodo, finalidad de calidad, entorno aislado, responsables, retención, eliminación y canal de incidencias. Aprobar minimización y acceso. No autoriza inferencia confirmatoria.
2. **Validación del contrato:** solo con la muestra autorizada y fuera del repositorio público, comprobar esquema, sesiones, orden, relojes, procedencia, faltantes y disponibilidad efectiva. Revisar el contrato si fallan supuestos.
3. **Análisis confirmatorio:** después de validar el contrato, obtener aprobación explícita del alcance analítico y preregistrar hipótesis, métricas, cortes cronológicos, tamaño muestral y reporte. Reservar datos no usados en piloto ni exploración.

Estos borradores no satisfacen ninguna puerta. T004/T005 siguen pendientes y T007 real permanece bloqueada hasta el permiso de piloto y sus controles.
