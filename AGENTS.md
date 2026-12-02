# Instrucciones para agentes de desarrollo

1. Identifica explícitamente la rama de trabajo. Lee `PROJECT_MEMORY.md` antes de iniciar cualquier tarea y verifica el estado de Git y los archivos relevantes.
2. Trabaja sobre una tarea delimitada; respeta el alcance autorizado. Por defecto, solo datos sintéticos y ejecución local. No conectes a sistemas reales, automatices interacciones con participantes ni recopiles datos reales sin aprobación explícita y alcance documentado.
3. No inventes datos, hallazgos, métricas, autorizaciones o resultados de pruebas. Distingue hipótesis, hechos reportados y evidencia comprobada.
4. Respeta la separación cronológica de entrenamiento, validación y prueba. No uses información posterior al evento ni optimices sobre la prueba final.
5. Prefiere implementaciones simples, reproducibles y verificables. No agregues dependencias, servicios, infraestructura ni modelos complejos sin justificar la necesidad.
6. Ejecuta pruebas relevantes y registra el resultado real. Si no puedes ejecutar una prueba, indícalo.
7. Actualiza `PROJECT_MEMORY.md` cuando haya cambios relevantes: estado, decisiones, evidencia, bloqueos, tareas y próximo paso. Si el trabajo solo es una propuesta, márcalo como tal. Mantén el historial y no inventes hashes de commits.
8. No guardes ni publiques credenciales, datos personales, datasets del cliente o información confidencial. No cambies visibilidad ni despliegues sin autorización explícita.
9. Para cada tarea de implementación, completa los requisitos, ejecuta las pruebas pertinentes, revisa el diff completo y los archivos nuevos, y actualiza `PROJECT_MEMORY.md`. Si las comprobaciones pasan y el contenido es publicable, agrega solo archivos de la tarea, verifica el diff staged, crea un commit descriptivo y haz push a la rama de revisión indicada. Informa el SHA y su enlace directo en GitHub, además del estado final de Git. Si falla una comprobación, no publiques cambios defectuosos.
10. Documentación en español; identificadores de código en inglés. Mantén las pruebas junto con cambios funcionales.
11. No hagas push directo a `main`, force-push ni merge automático. La integración en `main` requiere aprobación humana.
