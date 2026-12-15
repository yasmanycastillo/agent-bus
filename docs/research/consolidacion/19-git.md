# 19 · Cómo conectar la revisión exclusiva con Git

**Propuesta para revisar.** ADR-004 permanece Proposed. Se ejercitaron el producto y Git en un repositorio temporal sin remotos. No se habilitó publicación, merge ni aceptación automática. [Evidencia de la ejecución](19-evidencia.json).

## Recorrido observado

Ejecutar `uv run pytest -qs tests/integration/test_e4.py -k git_boundary`. La prueba crea una rama destino local y un worktree de candidato. Una función sintética de Odoo devuelve el valor sin redondear y falla al contrastar 1,234 con 1,23. El hub recibe el SHA, el revisor exige cambios y la siguiente entrega corrige la función y pasa la prueba. Se aprueba el segundo SHA. Después se mueve la rama a una tercera versión y se contrasta el nuevo HEAD con el recibo original. Los identificadores cambian entre ejecuciones.

| Comprobación | Resultado |
|---|---|
| [BranchIntegrator._preflight y _snapshot](../../../src/agent_bus/worker/integrator.py) | Ambos checkouts limpios, repositorio común, rama candidata y objetivo identificados por SHA. El candidato aprobado aún no está en el destino. |
| [Workflow._independent_review_gap](../../../src/agent_bus/workflows/runner.py) | Devuelve `independent review is missing`. Busca en reviews con la dependencia code-review. El veredicto exclusivo está en exclusive_decisions. |
| [CodeReviewGatekeeper.evaluate](../../../src/agent_bus/worker/gatekeeper.py) y [BranchIntegrator._record_review](../../../src/agent_bus/worker/integrator.py) | El diff corregido obtiene approve técnico. POST /reviews sobre la implementación devuelve 409. La misma evaluación sobre la tarea de integración devuelve 200 y continúa faltando la aprobación independiente del flujo anterior. |
| Deriva de la rama | El snapshot posterior encuentra un HEAD distinto al aprobado. Git conserva el SHA inicial del destino. No se llamó a la preparación de merge ni a _publish. |

La ruta ordinaria del workflow ya entrega al integrador el identificador de la **tarea de integración**. El bloqueo de POST /reviews descrito en 15 corresponde a usar el identificador de implementación. Un 200 técnico no basta para autorizar publicación. La restricción SQL cubre el par inscrito. No impide que otro encargo con otro identificador intente aplicar el mismo código. La asociación explícita entre integración, par y ronda tiene que ser obligatoria antes de delegar publicación automática.

## Incremento mínimo propuesto

1. **Crear y desarrollar.** El coordinador crea la instrucción, implementación I, revisión R explícita y tarea de integración G, con una dependencia de R. El administrador activa el mandato antes de entregar. Vincular G a ese único par bajo autoridad del coordinador. Registrar repositorio y rama destino permitidos. Esta asociación es nueva.
2. **Entregar y revisar.** Mantener el handoff actual con SHA e intento. El revisor emite cambios o aprobación por E4. Mientras haya cambios se conserva la espera. Una nueva entrega invalida la autorización de la anterior, incluso con SHA idéntico.
3. **Preparar sin publicar.** Añadir al workflow una lectura de resolución vigente para el par inscrito. Exigir revisión cerrada, implementación en revisión, autor independiente, ronda y SHA exactos. Usar la ruta anterior sólo para pares ajenos a E4. Nunca copiar el recibo como otro dictamen. Comparar el snapshot Git con la entrega antes de ejecutar pruebas. Rechazar deriva y exigir nueva entrega. Demostrar este recorrido en modo de sólo verificación como primer entregable.
4. **Probar la combinación.** Reutilizar el worktree temporal, tests, comprobación de pruebas originales, gatekeeper, reservas y política de evidencia del integrador. Guardar el informe técnico sobre G, correlacionado con resolución, intento, SHA candidato, SHA destino esperado y SHA de integración probado. Invalidarlo al cambiar cualquiera de ellos. La existencia de evidencia anterior por task_id no prueba vigencia. Separar fallo de infraestructura de solicitud de cambios.
5. **Autorizar y publicar.** Antes de cualquier efecto, el hub debe reservar una aplicación única para esa tupla con una operación recuperable. Revalidar autoridad, vigencia, continuidad y reservas en la transición. Mientras esté en curso, impedir cambios incompatibles del par o suspender hasta conciliar. Restringir la ruta directa del integrador y la que detecta un candidato ya incorporado. Aprovechar las comprobaciones de rama y postcondiciones de _publish. Un control previo seguido de fast-forward no es una transacción entre Git y SQLite. Si se exige comparación atómica del SHA destino, validar un mecanismo de publicación que también mantenga coherencia de índice y worktree antes de habilitarlo.
6. **Verificar y aceptar.** Observar de nuevo referencia, HEAD, árbol y ascendencia. Persistir el SHA integrado y pruebas. Si el proceso cae después de publicar, recuperar por la operación y observar Git antes de repetir. Con destino adelantado, estado ambiguo o falta de evidencia, conservar el progreso y escalar. El coordinador acepta tras verificar esos hechos. El done administrativo actual o integrated sin referencia verificable no deben bastar en este modo.

## Criterio para la próxima prueba

Primero exigir que el recibo válido habilite únicamente la preparación de G y la evidencia técnica. Probar rechazo, entrega A → B → A, nueva entrega durante pruebas, cambio de política, tarea sin vínculo, destino adelantado, aceptación sin evidencia y reinicio después del efecto simulado. Una sola aplicación y una aceptación atribuible por tupla. Mantener la publicación deshabilitada hasta validar exclusión y conciliación en un repositorio aislado. Siguen pendientes la decisión sobre autoridad de aceptación del piloto y los apartados arquitectónicos 3 a 6.

## Verificación de la iteración

La suite final con ocho procesos registró 1.585 pruebas aprobadas, una omitida y 14 advertencias de deprecación. Las 21 pruebas separadas del evaluador histórico pasaron. Ruff y el control de mypy pasaron con 765 errores históricos todavía presentes y sin ampliar la línea de deuda. El análisis estricto de exclusive.py, continuity.py y e4_load.py con importaciones en modo silencioso no arrojó errores. Los informes y evidencias 12 a 15 permanecen intactos respecto a sus respectivos puntos de partida.
