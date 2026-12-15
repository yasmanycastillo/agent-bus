# Garantías, autoridad y cierre del trabajo

**Borrador para revisión humana · Punto de control 3 · Sin decisiones adoptadas.** Base examinada en Agent Bus `12f3316d394232157569de862d05413b34393045`. Las referencias de código parten de [src/agent_bus](../../../src/agent_bus/) y las de pruebas de [tests](../../../tests/). Los números identifican líneas de esa revisión.

**Conclusión de la auditoría.** Hoy es posible marcar una tarea como terminada por distintos motivos. El dato `done` responde a una pregunta operativa. Para decidir si se puede aplicar el resultado hacen falta el objeto exacto, el alcance de la autorización y las comprobaciones exigidas para esa acción. La prueba más ilustrativa es [test_strict_policy_blocks_when_the_author_claims_completion](../../../tests/integration/test_evidence_policy.py#L26). Una tarea ya terminada, con un informe del autor y pruebas simuladas en verde, queda fuera de la fusión por falta de evidencia vinculada.

## Qué puede asegurar cada parte

| Responsable | Qué puede controlar | Qué depende de otra parte |
|---|---|---|
| Operador | Objetivo, restricciones, excepciones, destinos autorizados y revocación. | El cliente debe identificar a la persona y mostrarle el objeto sobre el que decide. Una sesión administrativa también puede pertenecer a un proceso, como el integrador en `workflows/runner.py:164-168`. |
| Hub del proyecto | Identidades, registros, reglas de transición y reservas dentro de su autoridad. | El operador del sistema protege la base, las credenciales, el reloj y las copias de respaldo. Las conclusiones de identidad suponen autenticación activa. El modo de desarrollo sin firma de `core/bus.py:1783-1789` cambia esa premisa. |
| Agente y cliente de ejecución | Proponen, implementan, informan y solicitan decisiones. El cliente puede restringir herramientas. | El proceso que ejecuta y la infraestructura deben limitar rutas, red, secretos, tiempo, gasto y procesos secundarios. Un archivo de instrucciones, un rol o un worktree por sí solos carecen de esa autoridad. |
| Verificador e integrador | Comprueban una versión, registran resultados y, según el flujo, condicionan la publicación. | El entorno debe ser confiable y la prueba pertinente. Git o el sistema de destino deben impedir escrituras no autorizadas por otros canales. |

**Propuesta para acciones con efecto externo.** Distinguir cinco hechos consultables por separado. El agente declara una entrega, un revisor emite un juicio, un verificador obtiene un resultado, una política determina si se cumplen los requisitos y una autoridad habilita aplicar esa versión al destino. El orden puede variar. Una delegación previa puede bastar para una acción de bajo riesgo. Toda excepción debería dejar responsable, motivo y alcance. No hace falta añadir cinco estados al ciclo de cada tarea.

## Cómo se llega hoy al cierre

La tabla diferencia el contrato de cada entrada de las comprobaciones adicionales de quien la invoca. Las mismas herramientas pueden usar rutas diferentes.

| Entrada o proceso | Efecto y comprobación observada | Evidencia y límite |
|---|---|---|
| `/tasks/{id}/review` | Pasa de `in_progress` a `in_review` y puede habilitar revisiones en espera. | `core/bus.py:1121-1131`, `core/tasks.py:601-618`. Aquí todavía no hay veredicto. |
| `complete_handoff` | El titular conserva la propiedad. En una transacción puede entregar en revisión, indicar bloqueo o cerrar, notificar y liberar reservas explícitas. Un bloqueo vigente impide entregar como terminado. | `core/coordination.py:49-70,229-297`. El SHA es opcional y la validación se declara en el mensaje. `/tasks/{id}/handoff` sí transfiere la titularidad de trabajo abierto, como muestra `core/bus.py:1630-1646`. |
| `/tasks/{id}/done` ordinario | El titular cierra desde `in_progress` o `in_review`, con evidencia opcional. Para el administrador se omite el filtro por titular y se acepta cualquier estado distinto de `done`. | `core/bus.py:1064-1093,1983-1996`, `core/tasks.py:435-474`. Es una transición de tarea, sin requisito universal de pruebas ni revisión. |
| `/done` por el coordinador que no es titular | Si falla la vía ordinaria, el coordinador de una implementación asignada puede cerrarla desde `in_review` con aprobación vigente del último candidato. Se conserva `approved_sha`. | `core/tasks.py:67-91,453-458`. El `merged_sha` declarado, si se aporta, se valida como texto hexadecimal. [El test de cierre](../../../tests/integration/test_confirmed_instruction.py#L395) distingue un SHA anterior de uno vigente. |
| Consola administrativa | `/room/api/tasks/{id}/status` con acción `done` usa el cierre administrativo y registra el actor después. `/room/api/approve` responde a un mensaje y confirma su recepción. | `core/bus.py:1395-1417,1577-1611`. Una respuesta humana queda relacionada con la solicitud. Esa operación por sí sola no comprueba ni publica un commit. |
| Revisión asignada | `/tasks/{id}/verdict` identifica implementación y candidato. La revisión asignada se cierra al aprobarse todas las implementaciones cubiertas. También se comprueba al iniciar la base. | `core/reviews.py:22-83`, `core/tasks.py:31-64`, `reputation/database.py:398-400`. El registro general `/reviews` autentica al autor y fecha la decisión por otra ruta, en `core/bus.py:1158-1200`. |
| Ejecución y flujo | El resultado de un intento nativo se registra por separado. El trabajador puede cerrar pasos ordinarios exitosos, enviar trabajo a revisión o registrar veredictos. El avance del flujo puede cerrar un paso de ejecución completado. | `core/bus.py:998-1028`, `worker/daemon.py:396-450`, `workflows/runner.py:69-95`. Completar un paso y aprobar la publicación son decisiones distintas. |
| Integración Git | En `feature-development` se busca revisión independiente del candidato, se ejecuta la suite y se exige evidencia antes de delegar la fusión. El integrador usado directamente evalúa su propio control del cambio, la política configurada y las pruebas. | `workflows/runner.py:98-228`, `worker/integrator.py:269-296,344-380,412-415,559-563,1131-1153`. El modo directo admite revisión consultiva. Una política ausente y una política ilegible tienen tratamientos distintos. |
| `/tasks/{id}/integrated` | En modo autenticado, un administrador o el coordinador de la implementación pueden registrar el cierre. `finish_integration` acepta cualquier estado previo y devuelve el registro si ya estaba terminado. | `core/bus.py:1095-1110`, `core/tasks.py:562-576`. El integrador lo usa después de publicar o reconciliar. **La ruta no verifica por sí misma la fusión, las pruebas ni la aprobación**. [El test de permisos](../../../tests/test_coordination_workflow.py#L360) admite el marcado sin ejecutar Git. |

La distinción importa al consultar la evidencia. En la misma ruta `/tasks/{id}/evidence`, [la escritura por POST](../../../src/agent_bus/core/bus.py#L905) alimenta `task_evidence`, mientras [la lectura por GET](../../../src/agent_bus/core/bus.py#L1112) devuelve el [historial de cierre](../../../src/agent_bus/core/tasks.py#L578) de `audit_log`. La [entrega](../../../src/agent_bus/core/coordination.py#L281) lleva su informe en el mensaje. La [comprobación estricta](../../../src/agent_bus/core/evidence.py#L72) consulta `task_evidence`, artefactos e intentos. Una consulta vacía del historial de cierre resulta insuficiente para concluir que no hay evidencia.

## Catorce invariantes candidatas

En cada ficha, **motivo** explica el daño que se quiere evitar, **alcance** delimita dónde aplica y **garantía** expresa lo que se propone exigir. **Control actual** identifica la evidencia existente. **Dependencia** y **riesgo** indican la frontera y cómo podría fallar. **Prueba** describe una comprobación de aceptación pendiente, aunque haya cobertura parcial en la suite.

### 1. Un agente no puede ampliar sus permisos

- **Motivo** — Evitar que una descripción de habilidad conceda privilegios. **Alcance** — Perfil, elección de ejecutor, sesión y acceso efectivo.
- **Garantía** — Solo una autoridad habilitada cambia permisos. Cada acción restringida debe respetar la autorización vigente.
- **Control actual** — En modo autenticado el perfil de agente conserva las capacidades ya aprobadas y la ruta de selección contrasta las declaradas y aprobadas. Otros atributos, incluido `can_edit`, sí se reciben del perfil. Véanse `core/bus.py:603-634`, `routing/router.py:57-73` e `integration/test_capability_route.py:60-81`.
- **Dependencia** — Cliente de ejecución y permisos del sistema. **Riesgo** — Interpretar la elegibilidad de enrutamiento como permiso efectivo de escritura.
- **Prueba** — Con una capacidad retirada, comparar reclamación, asignación y uso de herramientas. Una declaración posterior no debe restituir el acceso restringido.

### 2. Una aprobación identifica su objeto

- **Motivo** — Evitar que un visto bueno ambiguo autorice varias entregas. **Alcance** — Revisión, aprobación humana y aplicación.
- **Garantía** — Vincular decisión, autoridad y acción con proyecto, tarea y versión exacta del resultado. Si hay varios objetos, identificar cuáles cubre.
- **Control actual** — `ReviewLog.record_task_verdict` contrasta titular, independencia y candidato. Resuelve el último SHA si se omite y hay una sola implementación. `core/reviews.py:22-83` y `test_coordination_workflow.py:293-343`. La respuesta humana genérica se vincula al mensaje.
- **Dependencia** — El cliente debe mostrar y transmitir la versión examinada. **Riesgo** — Una nueva entrega entre lectura y veredicto puede cambiar el candidato implícito.
- **Prueba** — Examinar A, entregar B durante la revisión e intentar registrar la decisión sobre A. B debe seguir sin aprobación. Repetir con dos documentos identificados por huella.

### 3. Un cambio relevante invalida la decisión anterior

- **Motivo** — Evitar aplicar resultados que dejaron de satisfacer las condiciones revisadas. **Alcance** — Candidato, base destino, criterios y política.
- **Garantía** — Nuevo contenido obliga a revisar la nueva versión. Un cambio de base exige repetir las verificaciones afectadas. Una restricción posterior obliga a reevaluar la autorización antes del efecto.
- **Control actual** — `core/tasks.py:79-123` compara candidatos y reactiva revisiones. Al pedir cambios, el trabajo asignado vuelve a su titular en `in_progress` y el resto al grupo libre en `pending` (`core/bus.py:1926-1950`). La evidencia estricta contrasta destino y candidato en `core/evidence.py:72-107`. Pruebas en `integration/test_confirmed_instruction.py:240-317`, `test_coordination_workflow.py:293-343` y `unit/test_worker_integrator.py:458-509`.
- **Dependencia** — Versiones fiables del destino y de las reglas. **Riesgo** — Conservar el mismo SHA al modificar criterios o política puede dejar una aprobación insuficiente.
- **Prueba** — Variar por separado contenido, destino, criterios y restricciones. Exigir que el sistema explique qué decisión conserva, cuál invalida y qué debe repetirse.

### 4. Toda transición crítica tiene origen identificable

- **Motivo** — Reconstruir responsabilidades tras una incidencia. **Alcance** — Asignar, cerrar, revisar, revocar, reabrir y publicar.
- **Garantía** — Conservar actor o proceso, sesión o intento, objeto, transición, momento y causa. La escritura local crítica y su auditoría deben confirmarse juntas.
- **Control actual** — `TaskManager.transfer` escribe cambio y auditoría en una transacción. `integration/test_authorization.py:201-221,247-273` comprueba la atribución y muestra que el cierre ordinario sin evidencia no añade otra fila. La consola registra después del cambio. El veredicto asignado deja vacía la sesión del revisor en `core/reviews.py:76-80`.
- **Dependencia** — Integridad del almacenamiento y trazas del destino. **Riesgo** — Un fallo entre escrituras deja una transición sin atribución completa.
- **Prueba** — Interrumpir cada ruta de cierre en el límite de persistencia. Tras reiniciar, exigir estado previo intacto o estado nuevo acompañado de su registro y referencias externas.

### 5. Finalizar y verificar son hechos diferentes

- **Motivo** — Evitar publicar una declaración del autor como si fuera una validación independiente. **Alcance** — Todas las entradas de cierre de la tabla anterior.
- **Garantía** — Una tarea sencilla puede terminar con un informe. La acción protegida solo se habilita cuando sus requisitos están comprobados sobre el resultado pertinente.
- **Control actual** — `types.py:79-102` modela el estado operativo. La prueba `integration/test_task_evidence_lifecycle.py:51-104` conserva la declaración del titular. `integration/test_evidence_policy.py:54-92` verifica la exigencia adicional para integrar.
- **Dependencia** — Verificador y destino. **Riesgo** — Un consumidor que solo lee `done` confunde el cierre manual con una integración verificada.
- **Prueba** — Recorrer todas las vías de cierre sin informe verificable, con informe ajeno y con resultado válido. Solo el último caso puede habilitar una acción que exija ese informe.

### 6. El fallo conserva la evidencia disponible

- **Motivo** — Permitir diagnóstico y reanudación sin repetir efectos innecesarios. **Alcance** — Intentos fallidos, cancelados o de resultado incierto.
- **Garantía** — Retener por intento el resultado conocido, la causa, la evidencia permitida y cualquier pérdida o truncamiento explícito.
- **Control actual** — El flujo guarda un motivo con los últimos 1.000 caracteres al fallar la suite. El informe del paso se produce en el trayecto satisfactorio. El ejecutor externo guarda salida limitada y, en caso de error, una referencia con la longitud de la salida de error. `workflows/runner.py:132-156`, `runtimes/external.py:73-93` e `integration/test_workflow_advance.py:330-360`.
- **Dependencia** — Captura, depuración de datos sensibles y retención. **Riesgo** — El motivo actual de la tarea puede cambiar al reintentar y perderse información del primer fallo.
- **Prueba** — Provocar dos fallos distintos y luego un éxito. Tras reiniciar deben quedar separados los tres intentos, con causas y referencias legibles dentro de la retención autorizada.

### 7. La ausencia del agente conserva el trabajo

- **Motivo** — Sustituir al ejecutor sin su conversación privada. **Alcance** — Tarea, reservas, intentos, entregas y trabajo parcial.
- **Garantía** — Recuperar el último estado confirmado y distinguir lo pendiente de aquello cuyo efecto se desconoce antes de reasignar.
- **Control actual** — Al listar o reclamar, el hub considera antigüedad, presencia, reservas y último intento. La recuperación deja registro. `core/bus.py:1791-1803`, `core/tasks.py:510-547` y `unit/test_claim_expiry.py:35-78`.
- **Dependencia** — Copias de SQLite, archivos de artefactos y espacio de trabajo. **Riesgo** — Una edición local sin entrega o un proceso externo todavía activo pueden quedar fuera del estado recuperable.
- **Prueba** — Interrumpir antes y después de entregar. Iniciar otra identidad con acceso autorizado, sin historial privado. Debe identificar versión, siguiente paso y efectos inciertos, sin atribuirse las reservas anteriores.

### 8. Las dependencias obligatorias preceden a la ejecución

- **Motivo** — Evitar trabajos sobre bases incompletas. **Alcance** — Grafo de tareas, asignación directa, transferencia, revisión y desbloqueo.
- **Garantía** — Definir para cada dependencia si exige entrega, cierre o verificación. Comprobarla al habilitar la ejecución, cualquiera que sea la entrada.
- **Control actual** — `TaskManager.claim` comprueba dependencias terminadas dentro de la transacción. La revisión asignada admite `in_review` o `done`. Crear o transferir directamente a un titular establece `in_progress` mediante otra regla. Véanse `core/tasks.py:94-123,292-296,373-401,705-720` y `unit/test_tasks_dag.py:99-153`.
- **Dependencia** — El ejecutor debe respetar la autorización de inicio. **Riesgo** — Confundir titularidad con preparación. El cierre ordinario también recorre bloqueos ajenos a la tarea cerrada, mientras la entrega compacta filtra dependientes directos (`core/tasks.py:474-493`, `core/coordination.py:271-280`).
- **Prueba** — Repetir el mismo grafo por asignación, transferencia, reclamación y consola. Ninguna tarea con requisito pendiente debe ejecutarse. Mantener aparte un bloqueo manual y verificar que sobrevive al cierre no relacionado.

### 9. Las restricciones críticas se aplican fuera del modelo

- **Motivo** — Contener errores aunque el agente omita instrucciones. **Alcance** — Escritura, publicación, herramientas, interrupción y consumo.
- **Garantía** — Cada restricción crítica necesita un mecanismo que pueda impedir el efecto. Si el mecanismo no está disponible, suspender la acción protegida.
- **Control actual** — El hub arbitra reservas y el integrador consulta conflictos sobre archivos del destino antes de probar. El trabajador puede seguir ante ciertos errores de consulta del intento. `core/locks.py:73-115`, `worker/integrator.py:279-285,1102-1129`, `worker/daemon.py:452-476` y `test_integrator_leases.py:56-92`.
- **Dependencia** — Permisos del sistema, aislamiento de procesos y controles de gasto del ejecutor. **Riesgo** — La reserva es cooperativa, el consumo registrado en `core/usage.py:25-54` es informativo y la pausa de nuevas asignaciones no demuestra que se interrumpió un proceso activo.
- **Prueba** — En un entorno desechable, comprobar que al faltar la autorización, agotarse un límite exigible o perderse el control de una ejecución no se inicia otro efecto protegido. Medir por separado el tiempo para detener el proceso.

### 10. Una lección propuesta aún requiere aprobación

- **Motivo** — Evitar convertir una observación local en una regla general. **Alcance** — Contexto, decisiones y procedimientos reutilizables.
- **Garantía** — Registrar procedencia y evidencia de la propuesta. Solo una versión aprobada y vigente por quien mantiene el conocimiento puede orientar trabajos posteriores como norma.
- **Control actual** — El registro de decisiones conserva autor e impide repetir identificadores. La actualización del contexto del proyecto es administrativa. Estos mecanismos no acreditan un proceso de promoción de lecciones. `core/decisions.py:14-47`, `core/bus.py:248-259,1681-1719` e `integration/test_authorization.py:390-409`.
- **Dependencia** — Repositorio de conocimiento, responsable editorial y control de versiones. **Riesgo** — Recuperar una propuesta rechazada, obsoleta o de otro ámbito como instrucción vigente.
- **Prueba** — Proponer, rechazar, aprobar una revisión y retirarla. Verificar en cada transición qué versión puede usar un segundo proyecto y qué historial queda para revertirla.

### 11. Los reintentos deduplican o reconcilian

- **Motivo** — Una respuesta perdida deja incierto si la acción se aplicó. **Alcance** — Mensajes, reservas, entregas, ejecución y publicación.
- **Garantía** — La misma operación lógica conserva su resultado o se contrasta con el destino antes de repetirla. Un intento nuevo debe distinguirse del reenvío anterior.
- **Control actual** — `Coordination.operation` vincula sesión, operación, clave y huella. Revalida las reservas al repetir. El runtime nativo reconoce intentos inciertos y el integrador detecta candidatos ya fusionados. `core/coordination.py:161-200`, `runtimes/native.py:26-42,95-131`, `worker/integrator.py:275-277,1052-1072`, `test_coordination_workflow.py:99-165` y `unit/test_native_runtime.py:9-33`.
- **Fallo reproducido** — Tras una devolución a la cola libre, [el avance con comando externo](01-estado.md#reproducción-del-primer-caso--15-de-diciembre-de-2026) volvió a cerrar la tarea con el intento previo. Verificar por separado el ejecutor nativo y la devolución a un titular fijo. La retransmisión debe recuperar el mismo intento y una corrección autorizada debe producir otro.
- **Dependencia** — Identificador durable y consulta del sistema externo. **Riesgo** — La clave de sesión pierde alcance al rotar la credencial. Una escritura en Git y su registro en SQLite pueden concluir en momentos distintos.
- **Prueba** — Simular una respuesta perdida después de publicar, renovar la sesión y reanudar. Debe identificarse la publicación previa o detenerse para conciliación, sin producir una segunda publicación. Véase `unit/test_worker_integrator.py:658-753`.

### 12. Delegar conserva los límites de autoridad

- **Motivo** — Evitar confundir el encargo con permiso para cualquier acción que facilite cumplirlo. **Alcance** — Operador, coordinador, destinatario, sustituto e integrador.
- **Garantía** — Cada delegado recibe como máximo lo autorizado por el encargo, sus propios permisos y la política vigente. Una ampliación exige una decisión atribuible.
- **Control actual** — `confirmed` proviene del solicitante. El hub comprueba coordinador o administrador, participantes y conflictos al asignar. Esta ruta difiere de la selección por capacidades. `core/bus.py:828-861,1938-1943`, `core/instructions.py:74-89,165-226` y `test_coordination_workflow.py:345-375`.
- **Dependencia** — Identidad del operador, permisos del destino y delegación verificable. **Riesgo** — Tomar una confirmación declarada o una identidad administrativa de servicio por consentimiento humano para publicar.
- **Prueba** — Delegar solo lectura, transferir y cambiar de ejecutor. Las acciones de escritura y publicación deben seguir restringidas hasta que una autorización válida mencione el objeto y el destino.

### 13. Toda referencia de artefacto puede comprobarse

- **Motivo** — Poder reproducir qué se evaluó. **Alcance** — Informes, documentos, parches y otros resultados referenciados.
- **Garantía** — Resolver el contenido autorizado por proyecto, verificar huella y relación con tarea, productor e intento, y distinguir referencia perdida de verificación satisfactoria.
- **Control actual** — `ArtifactStore` guarda SHA-256 y comprueba el contenido al leer. La política estricta contrasta tipo, tarea, intento admisible, candidato y base. `core/artifacts.py:75-117,126-143`, `core/evidence.py:72-129` e `integration/test_artifacts.py:17-53`.
- **Dependencia** — Almacenamiento protegido y productor confiable. **Riesgo** — Una huella correcta acredita los bytes, pero el informe puede ser insuficiente. La comprobación del intento de la evidencia no demuestra por sí sola que el productor ejecutó la prueba declarada.
- **Prueba** — Comparar contenido ausente, alterado, de otra tarea, con intento discordante y con productor sin autorización para certificar. Ninguno debe habilitar publicación estricta. Incluir un documento sin Git.

### 14. Cada proyecto mantiene un límite de acceso explícito

- **Motivo** — Evitar mezclar permisos, decisiones o entregas entre equipos. **Alcance** — Sesión, base, bandeja, archivos, artefactos y referencias externas.
- **Garantía** — El proyecto autenticado delimita cada lectura y escritura protegida. Una referencia externa requiere también autorización en el destino.
- **Control actual** — La base se vincula a un proyecto y la sesión se comprueba por proyecto, vigencia y revocación. Las bandejas personales tienen control de identidad y las tareas son compartidas dentro del proyecto. `reputation/database.py:433-467`, `security.py:73-84`, `core/bus.py:240-266,560-572` e `integration/test_project_isolation.py:71-137`.
- **Dependencia** — Separación de credenciales, rutas, copias y permisos del sistema operativo. **Riesgo** — Dos clientes con datos incompatibles dentro de un mismo dominio compartido no obtienen aislamiento individual por usar agentes distintos.
- **Prueba** — Repetir nombres de agente, tarea y archivo en dos proyectos. Tras reconexión, reasignación y restauración de una copia, comprobar que el acceso legítimo continúa y que las referencias ajenas carecen de acceso.

## Decisión que necesita el operador

La propuesta mínima mantiene sencillo el cierre de trabajo de bajo riesgo. Para una acción protegida, el consumidor tendría que poder responder **quién autorizó qué resultado, para qué destino, con qué comprobaciones y qué ocurrió al aplicarlo**. Si falta una respuesta obligatoria, el resultado queda pendiente de verificación o conciliación. La decisión por aprobar es qué acciones requieren esa exigencia y quién puede autorizar excepciones. La fusión de cambios compartidos es un primer caso medible.
