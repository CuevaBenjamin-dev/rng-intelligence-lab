# Protocolo científico preliminar — T005

**Estado:** borrador para preregistro y aprobación antes de datos reales. No fija tamaño muestral, potencia ni resultado esperado del cliente. Ver [alcance](AUDIT_SCOPE.md), [contrato](DATA_CONTRACT.md) y `PROJECT_MEMORY.md` §§2–5. E00–E06 son controles sintéticos, no evidencia del sistema del cliente.

## Preguntas e hipótesis existentes

Cada contraste requiere especificar antes de observar datos reales población, periodo, perspectiva de información, estimando, estadístico, dirección, nivel de error, exclusiones y decisión primaria. La tabla indica métodos **candidatos**, sujetos a calidad de datos y supuestos.

| ID | Hipótesis de la memoria | Método candidato y cautela |
|---|---|---|
| H01 | Salidas uniformes e independientes de observaciones previas | Separar prueba marginal (E01) de prueba temporal (E02); no inferir independencia de uniformidad |
| H02 | Sesgo marginal o dependencia temporal | Pearson si frecuencias esperadas y observaciones independientes son apropiadas; permutación de orden solo bajo intercambiabilidad válida; reportar efectos e intervalos |
| H03 | Dependencia respecto a espectadores | Comparar distribuciones condicionales o modelos simples con `viewer_count` medido antes; controlar tiempo, versión y exposición; asociación no demuestra causa |
| H04 | Dependencia respecto a selecciones agregadas | Comparar grupos o condiciones autorizadas con conteos previos y semántica confirmada; evitar identificadores y sesgo por selección |
| H05 | Cambios de régimen o versión | Series por tiempo y versión, ventanas predefinidas y pruebas de cambio apropiadas; controlar múltiples ventanas e intervalos dependientes |
| H06 | Datos recientes más informativos | Comparar ventanas históricas fijadas en validación cronológica; conservar prueba final intacta |

E03/E04 sobre el cliente permanecen bloqueados por T004/T005/T007. Los controles contextuales de laboratorio se describen por separado en [E03](experiments/E03.md) y [E04](experiments/E04.md); sus resultados exclusivamente sintéticos no prueban H03/H04 sobre el cliente.

El [protocolo sintético E05](experiments/E05.md) fija un corte cronológico y compara distribuciones **marginales** entre ventanas. Un sesgo marginal estacionario puede persistir sin cambio temporal; la dependencia temporal puede invalidar permutaciones libres; *concept drift* estricto exige estudiar una relación condicional. E05 no prueba H05/H06 sobre el cliente ni sustituye un diseño real aprobado.

El [protocolo sintético E06](experiments/E06.md) fija tres particiones cronológicas por índice original, tres referencias probabilísticas sencillas y selección exclusivamente por validación. La prueba final evalúa procedimientos congelados con log loss, Brier, exactitud top-1 y calibración descriptiva; la corrida independiente es la unidad de incertidumbre. Sus controles de laboratorio no desbloquean T008/T009 ni permiten trasladar sus efectos o tamaños muestrales al cliente.

## Piloto, exploración y confirmación

Una muestra piloto mínima exige permiso específico de calidad según [AUDIT_SCOPE.md](AUDIT_SCOPE.md). Sirve para comprobar contrato, relojes, disponibilidad y faltantes, no para reclamar evidencia confirmatoria. La exploración puede generar hipótesis en datos autorizados para ese fin, pero sus resultados se rotulan como exploratorios. Antes de evaluar una muestra confirmatoria independiente deben aprobarse alcance, hipótesis, métrica primaria, tamaño, cortes temporales, exclusiones y multiplicidad. No reutilizar en la prueba final eventos vistos en piloto o exploración.

## Referencias y métricas

- Referencia uniforme exacta para acierto top-1: `1/36` bajo uniformidad. Comparar también con un predictor de frecuencia histórica entrenado solo con eventos anteriores. Si hay restricciones del producto, definir otra referencia antes de la prueba.
- Para distribución: conteos, proporciones, diferencias respecto a referencia, estadístico, intervalo de incertidumbre y tamaño de efecto. Para orden temporal: estadísticos y esquema de permutación o remuestreo acordes con la dependencia; no aplicar sin comprobar supuestos.
- Para predicción probabilística futura, si se justifica: exactitud top-1 primaria o secundaria según acuerdo, log loss y calibración; definir manejo de probabilidades cero y clases ausentes usando solo entrenamiento. Top-k y Brier son candidatos secundarios, no métricas ya aprobadas.
- Reportar denominadores, intervalos de confianza, parámetros, versión de fuente y comparaciones frente a referencias. No presentar diferencias pequeñas como ventajas útiles sin tamaño de efecto e incertidumbre.

## Diseño temporal y prevención de fuga

Ordenar por sesión y `sequence_number`, comprobando los tiempos de revelación y empates; no inferir continuidad entre sesiones. Conservar evidencia de captura y disponibilidad efectiva para la perspectiva elegida. Fijar un corte cronológico de entrenamiento, otro posterior de validación y un periodo final de prueba, con límites, exclusiones y posibles ventanas de separación definidos antes de ver resultados. Ajustar transformaciones, imputación, selección de variables, ventanas e hiperparámetros **solo** en entrenamiento/validación. Congelar el procedimiento antes de la prueba final; evaluarla una vez para la pregunta primaria. Los controles E00–E02 no sustituyen este diseño sobre datos autorizados.

La fila de un evento no puede usar su propio `result`, métricas calculadas con eventos posteriores, conteos cerrados después del sorteo, marcas de versión conocidas únicamente después o etiquetas derivadas de toda la serie. `previous_result` exige evidencia de revelación previa y debe reconstruirse cronológicamente. Distinguir información externa visible de información interna administradora. Si hay latencia o relojes inciertos, excluir variables temporalmente ambiguas hasta resolverlo. Registrar auditoría de columnas y tiempos para cada ejecución.

## Tamaño muestral, error e incertidumbre

No trasladar las 3600 observaciones ni las 100 corridas de E01/E02 al cliente: fueron parámetros de laboratorio. Antes de fijar `n`, acordar efecto mínimo relevante, α, potencia objetivo, prevalencia por categoría o condición, frecuencia de eventos, horizonte, dependencia temporal, pérdidas por calidad y número de comparaciones. Estimar tamaño mediante cálculo analítico cuando los supuestos sean defendibles o simulación preregistrada con escenarios plausibles; documentar sensibilidad a esos supuestos. Si no alcanza la muestra, declarar limitación y evitar conclusiones de ausencia de efecto.

Definir una familia de hipótesis primarias y un presupuesto de error antes de analizar. Una comparación primaria puede usar α=0.05 si se aprueba; para varias, seleccionar un ajuste como Holm o una estrategia jerárquica preespecificada. Tratar barridos de categorías, variables, ventanas y subgrupos como comparaciones múltiples. Mantener análisis exploratorios rotulados y exigir réplica independiente antes de afirmar hallazgos. Usar intervalos y remuestreo que respeten la estructura temporal; las permutaciones completas de E02 solo son válidas bajo intercambiabilidad del orden bajo H0.

## Reproducibilidad y reporte

Versionar protocolo, código, configuración, semillas y criterios de exclusión; conservar procedencia y huellas de exportaciones aprobadas en almacenamiento autorizado, nunca datos reales ni secretos en este repositorio público. Registrar fecha, entorno, versión del sistema, conteos de calidad, comandos y resultados reales. Separar evidencia comprobada, información reportada e hipótesis. Reportar resultados negativos, desviaciones del protocolo, limitaciones y cambios de versión. La autorización documentada de [AUDIT_SCOPE.md](AUDIT_SCOPE.md) y la validación del [contrato](DATA_CONTRACT.md) son condiciones previas; este borrador no las concede.
