# Decisiones que requieren aprobación y orden de trabajo

**Controles 3 y 4 · Propuestas del 15 de diciembre de 2026.** Ninguna de las decisiones siguientes modifica el repositorio operativo. Los números son tentativos. [ADR-001](../../adr/001-pluggable-planning-and-runtime.md) conserva su estado de límite aceptado con integraciones externas sin demostrar.

## Alcance de la aprobación del operador

El 15 de diciembre de 2026 el operador aprobó [1.1, coordinación híbrida](05-arquitectura.md#11-coordinación-híbrida-bajo-autoridad-humana), y [1.2, unidades de trabajo](05-arquitectura.md#12-unidades-de-trabajo-y-continuidad-del-objetivo). El texto de 05 conserva las 16 invariantes y las precisiones acordadas. El operador aprobó también las nueve subdecisiones de [1.3, memoria y continuidad](05-arquitectura.md#13-reemplazabilidad-de-los-participantes), y la orientación de su experimento. En [2.1](05-arquitectura.md#responsabilidades-y-dependencias) aprobó el control del trabajo con ejecución opcional, los tres planos y garantías limitadas por la evidencia de cada actuación. En [2.2](05-arquitectura.md#22-agente-coordinador-y-autoridad-delegada) aprobó la coordinación contextual bajo mandato verificable, delimitado, explícito y revocable. En 2.2.1 acordó la autoridad híbrida con preferencia institucional para el trabajo estable. En [2.3](05-arquitectura.md#23-agente-harness-y-runtime) aprobó la interoperabilidad por significado, capacidades efectivas y garantías verificables. En [2.4.1](05-arquitectura.md#241-naturaleza-del-workspace) aprobó el workspace opcional y las garantías materiales exigibles por encargo. En [2.4.2](05-arquitectura.md#242-identidad-pertenencia-y-relaciones-del-workspace) aprobó la identidad propia y la procedencia de las relaciones. En [2.4.3](05-arquitectura.md#243-aislamiento-compartición-y-concurrencia) aprobó el aislamiento proporcional al ámbito de interferencia. En [2.4.4](05-arquitectura.md#244-preservación-material-y-coherencia-con-la-memoria-operativa) aprobó la recuperación compuesta y suficiente para la actuación prevista. Por aplicación de los principios acordados se consolida [2.4.5, equivalencia por propósito](05-arquitectura.md#245-transferencia-portabilidad-y-equivalencia-por-propósito). En [2.4.6](05-arquitectura.md#246-resultados-candidatos-versiones-y-evidencia) se aprobó revalidar por afirmación y comprobar la composición. En [2.4.7](05-arquitectura.md#247-economía-del-almacenamiento-ciclo-de-vida-y-retención) se aprobó la alternativa C de retención por compromisos. En [2.4.8](05-arquitectura.md#248-efectos-externos-restauración-y-compensación) se aprobó la alternativa C con prevención proporcional dentro del control efectivo. En [2.5](05-arquitectura.md#25-persistencia-memoria-operativa-y-conocimiento-externo) se aprobó la alternativa C de custodia proporcional a las dependencias efectivas. En [2.6](05-arquitectura.md#26-verificación-aplicación-y-destinos-externos) se aprobó la alternativa C de imposición cercana al efecto. En [2.7](05-arquitectura.md#27-urdivo-clientes-y-ecosistemas-de-dominio) el operador aprobó definitivamente la alternativa C y el reconocimiento de decisiones bajo mandato delimitado. Cierra el punto 2. El operador aprobó el [plan de cuatro experimentos](11-plan-experimental.md). Tras la [caracterización](12-resultados-experimentales.md) se aprobaron las [fases A y B](13-revision-experimental-y-runtime.md). El siguiente control es la [revisión de ADR-004 para E4](14-contrato-identidad-e4.md). Las reglas particulares de delegación y gobernanza quedan para el punto 3. Los ADR-002 a 005 conservan el estado `Proposed`. La forma de almacenamiento, las interfaces públicas y la implementación siguen pendientes.

### Clasificación y contraste con el código en 12f3316

| Clase | Alcance y evidencia | Consecuencia |
|---|---|---|
| Principios fundacionales acordados | Autoridad humana y coordinación híbrida. [Planificador estático y backend simulado](../../../tests/unit/test_plan_contract.py#L54) ya comparten contrato. | Conservar la capacidad de coordinar sin inferencia. Queda por demostrar la sustitución segura por función. |
| Principios fundacionales acordados | Tres unidades de trabajo, plan revisable, resultado contextual, identidades separadas, conservación de decisiones, autoridad y coste. [Task](../../../src/agent_bus/types.py#L87), [asignación](../../../src/agent_bus/core/instructions.py#L129) e [intentos](../../../src/agent_bus/reputation/database.py#L637) aportan componentes parciales. | Son criterios para juzgar el diseño. Su aceptación no certifica que todas las rutas los cumplan. |
| Necesidad inmediata reproducida | [La corrección posterior al rechazo](01-estado.md#reproducción-del-primer-caso--15-de-diciembre-de-2026) recuperó dos veces el intento anterior en la cola libre con comando externo. | Prioridad técnica para el primer ensayo de regresión una vez autorizado. No extrapolar a otros adaptadores. |
| Evolución futura condicionada | [El formato del plan](../../../tests/unit/test_plan_contract.py#L29) y [el registro de decisiones](../../../src/agent_bus/core/decisions.py#L14) permiten distinguir contratos y motivos. [La asignación actual](../../../src/agent_bus/core/instructions.py#L207) crea una tarea con identificador derivado del encargo, rol y agente. | Estudiar revisiones e identidad durable, incorporación posterior, cancelación con contribuciones compartidas y aceptación del objetivo. Objetivos relacionados se admiten conceptualmente. La jerarquía recursiva queda fuera. |
| Evolución futura condicionada | [El verificador](../../../src/agent_bus/core/evidence.py#L72) acota los intentos a la tarea o sus dependencias y exige informe de la tarea evaluada. [El registro de uso](../../../src/agent_bus/core/usage.py#L25) agrupa por tarea o flujo, sin atribución directa por objetivo e intento. | Evaluar reutilización de resultados por afirmación y coste por objetivo. Reutilizar primero referencias y mediciones existentes. |

### Hallazgos que deben convertirse en trabajo verificable

El primer caso es un fallo reproducido. Los siguientes son comprobaciones propuestas a partir del código. Ninguno constituye autorización para modificarlo.

| Prioridad de investigación y base | Prueba de aceptación futura | Evidencia que conservar |
|---|---|---|
| 1 · Corrección omitida. [El despacho](../../../src/agent_bus/runtimes/registry.py#L81) usa una clave por tarea, [el adaptador](../../../src/agent_bus/runtimes/external.py#L40) devuelve el intento existente y [el avance](../../../src/agent_bus/workflows/runner.py#L73) acepta el estado completado. | Repetir E sin insertar intentos a mano. Reenviar la misma operación conserva el intento. Pedir cambios y ejecutar un comando que debe fallar crea otro intento y no vuelve a cerrar por el éxito anterior. Evaluar por separado titular fijo y ejecución nativa. | Identidad de tarea, operación, inicios efectivos, intentos, estados, candidato y decisión. Contrastar con [la prueba que prepara el siguiente candidato](../../../tests/integration/test_review_verdict.py#L128). |
| 2 · Conciliación y relevo. [El integrador](../../../src/agent_bus/worker/integrator.py#L489) contempla publicación con conciliación pendiente. [El flujo](../../../src/agent_bus/workflows/runner.py#L186) evalúa primero la fusión. | Interrumpir tras el efecto, cambiar el titular y simular el regreso del anterior. Comprobar que el operador ve la incertidumbre y que nadie vuelve a publicar al recuperar la respuesta. | Referencia del destino antes y después, recibo, autorización, titulares y número de efectos. |
| 3 · Claves de lote. [La creación de tareas](../../../src/agent_bus/core/tasks.py#L245) recupera una clave previa. [La entrega compacta](../../../src/agent_bus/core/coordination.py#L161) compara también contenido. | Repetir con contenido idéntico y después diferente. Exigir recuperación en el primer caso y conflicto explícito en el segundo. Probar cambio de sesión sin otorgar acceso al actor indebido. | Huella, alcance, respuesta y recuento de filas. |
| 4 · Replanificación y coste. [El observador](../../../src/agent_bus/observe/sessions.py#L399) asocia actividad al intento reciente por titular. Es una atribución aproximada. | Dos tareas simultáneas del mismo proveedor. Incorporar una tarea previa, compartir el resultado, descartar una estrategia y cancelar el objetivo principal. Verificar continuidad autorizada, criterios propios, costes sin duplicación y exposición de lo desconocido. | Historia de la vinculación, decisiones, permisos, cargos únicos y conciliación por objetivo. Usar primero un registro independiente en laboratorio. |

#### Conformidad del inicio de ejecución

**Hallazgo derivado de 2.1 por inspección estática.** El [contrato común](../../../src/agent_bus/runtimes/protocol.py#L53) devuelve una sesión. [Native](../../../src/agent_bus/runtimes/native.py#L26) registra el intento, [External](../../../src/agent_bus/runtimes/external.py#L40) persiste `started` antes de crear el proceso, [OpenHands](../../../src/agent_bus/runtimes/openhands.py#L45) prepara un entorno y ejecuta en `send()`, y [Fake](../../../src/agent_bus/runtimes/fake.py#L29) simula la sesión. El riesgo es interpretar un registro, una preparación o una retransmisión como inicio efectivo. Este hallazgo es distinto de la corrección omitida del caso 1.

**Trabajo futuro.** Revisar qué promete `start()` a sus consumidores y qué evidencia aporta cada implementación. Aplicar el mismo conjunto de preguntas a las cuatro, admitiendo capacidades diferentes. Contrastar el registro con un observador independiente de procesos, entornos o mensajes según el caso.

1. Iniciar una operación nueva y repetir su clave. Distinguir primera alta, sesión recuperada y número de arranques reales. No presentar una simulación como ejecución real.
2. Forzar un fallo tras guardar y antes de crear el proceso o abrir el entorno. Reiniciar el observador. Conservar el registro sin afirmar inicio probado. Contrastar con un proceso creado cuya respuesta se perdió.
3. Abrir un entorno sin enviar trabajo y después enviar una operación identificada. Distinguir recepción, inicio y finalización del trabajo. Inyectar acuses duplicados, tardíos, en orden inverso y contradictorios de dos intentos.
4. Exigir que ninguna observación tardía cambie el intento vigente, autorice un efecto o convierta por sí sola la finalización en aceptación. Ante incertidumbre material, bloquear solo el paso dependiente hasta conciliar.

Conservar petición, intento, respuesta, observador, orden de hechos y recepción, referencias externas y recuento de operaciones. La conformidad consiste en poder justificar cada afirmación sin inventar las observaciones ausentes. Evaluar primero si bastan documentación y pruebas. Una modificación incompatible del contrato requeriría decisión técnica posterior.

### Conformidad de integraciones

**2.3 · Pendiente de reproducción experimental y resolución.** Ampliar el caso anterior de `start()` a [`send()` y `cancel()`](05-arquitectura.md#conformidad-pendiente). La inspección estática identifica diferencias reales en los métodos. Falta reproducir sus consecuencias por ruta, determinar qué exige el consumidor y comprobar la corrección de cada discrepancia. El éxito de una simulación no certifica un entorno real.

| Prueba propuesta | Observación independiente y criterio |
|---|---|
| Información y notificación | Enviar el mismo contenido inocuo como información y aviso. Observar cola, recepción y actividad. Exigir cero ejecuciones del texto y separar cualquier reacción ya autorizada por política. |
| Solicitud, inicio y ejecución | Usar una operación de laboratorio con efecto contado. Contrastar registro, apertura, arranque real, terminación y efecto. Fallar antes de crear el proceso. No equiparar preparación con ejecución. |
| Cancelación y pérdida de referencias | Cancelar con referencia y tras perderla o reiniciar el adaptador. Observar proceso, entorno y destino desde fuera. Distinguir solicitud, registro, parada comprobada y efecto previo. |
| Retransmisión y recuperación | Cortar la respuesta antes y después del efecto. Reabrir con la misma operación. Comprobar ausencia de duplicados o bloqueo hasta conciliar cuando no se pueda demostrar repetición segura. |
| Respuestas tardías | Entregar observaciones de dos intentos duplicadas, contradictorias y en orden inverso. Mantener el vínculo original sin cerrar ni reactivar el intento incorrecto. |
| Capacidad ausente | Contrastar función no ofrecida, retirada de disponibilidad, prohibición y fallo de ejecución. Exigir diagnóstico distinguible y abstención cuando falte una garantía obligatoria. |
| Sustitución | Variar por separado modelo, sesión, harness, runtime, adaptador y agente. Comprobar intención, privacidad previa al envío, identidad, consumo, procedencia y permisos. Retirar una garantía indispensable y comprobar que no hay degradación silenciosa. Probar aparte transferencia de responsabilidad. |

Conservar versión de integración, configuración relevante sin secretos, petición, autorización, respuestas, observador, eventos, recuento de efectos y lagunas. Resolver primero las discrepancias demostradas en los recorridos actuales. Extraer después una **suite común futura** reutilizable por terceros. Una integración puede carecer de una capacidad opcional y cumplir su contrato. Debe fallar la comprobación si declara una garantía que no puede acreditar o intensifica el efecto solicitado.

### Escenarios para workspace y Git

**2.4.1 a 2.4.8 acordadas. Punto 2 cerrado, comprobación experimental pendiente.** Casos de contraste para la [frontera material](05-arquitectura.md#24-workspace-git-y-persistencia-del-trabajo-material). Ninguno se ha ejecutado en esta revisión. Usar datos de laboratorio y evitar efectos reales sobre terceros.

| Escenario | Criterio observable |
|---|---|
| Dos agentes modifican un módulo Odoo | Preservar ambas versiones, detectar ediciones incompatibles y evitar sobrescritura silenciosa. Comparar lectura compartida con escritura simultánea. |
| Claude agota su cuota sin commit | Restaurar y comparar contenido modificado, altas, bajas y cambios parcialmente preparados hasta el corte. Identificar material no cubierto, sin copiar secretos indiscriminadamente. |
| Codex continúa desde otra máquina | Reconstruir con identidad propia y comprobar versiones, dependencias y restricciones. Distinguir incompatibilidad del entorno de fallo del resultado. |
| Tres soluciones en paralelo | Comparar tres candidatos contra criterios comunes. Modificar un área tras entregar y verificar que no cambia el candidato revisado. Conservar el motivo del rechazo. |
| Investigación de un PDF | Reabrir la versión citada y verificar el dictamen y sus páginas sin repositorio ni área mutable obligatoria. |
| Informe financiero | Vincular fuentes autorizadas, corte y cálculos con la versión entregada. Detectar sustitución de entradas y evitar exposición innecesaria. |
| Consulta PostgreSQL | Probar lectura acotada, impedir escritura indebida y distinguir una nueva consulta de la reproducción sobre los mismos datos. |
| Documento colaborativo | Conservar revisión y autoría en origen, detectar modificación concurrente y evitar que el participante relevado continúe escribiendo sin facultad. |
| API con respuesta perdida | Restaurar materiales anteriores, consultar el efecto antes de reenviar y bloquear la repetición si sigue incierto. Registrar por separado cualquier compensación autorizada. |
| Desaparición de la máquina | Restaurar sin acceso al equipo original. Retirar también una fuente de control para demostrar detección de pérdidas. Comparar el corte material con el contexto y los efectos conocidos. |
| Cancelación en ejecución | Impedir nuevas actuaciones dependientes, comprobar si persisten escritores y preservar evidencia y materiales todavía necesarios por otro objetivo. |
| Retirada de un área histórica | Detectar una copia única y una dependencia compartida antes de limpiar. Tras eliminación autorizada, comprobar que se conserva la trazabilidad permitida y se declara la pérdida de verificabilidad. |

#### Cinco investigaciones prioritarias

**Estado de la evidencia.** En `12f3316` se observan las condiciones de la segunda columna por inspección estática. Las consecuencias sobre trabajos reales de la tercera columna están pendientes de reproducción. Ningún caso de esta tabla se clasifica aquí como defecto reproducido. El [inventario anterior](01-estado.md) recoge comprobaciones de worktrees y detección de alteraciones de artefactos. El defecto de corrección omitida del flujo de revisión es un caso distinto.

| Investigación | Hecho observado | Prueba pendiente y resultado exigible |
|---|---|---|
| Identidad por agente | [Worktree](../../../src/agent_bus/workspaces/worktree.py#L16) usa el agente y [Direct](../../../src/agent_bus/workspaces/direct.py#L12) usa la tarea o el nombre de ruta. | Identificar dos áreas de una tarea y dos tareas de un agente. Comprobar que se distingue qué versión pertenece a cada intento sin identificarla solo por participante. |
| Reutilización entre tareas | [WorktreeManager.create](../../../src/agent_bus/worker/worktrees.py#L70) puede devolver el área existente antes de crear otra con la base solicitada. | Pedir otra base al mismo agente con cambios locales pendientes. Exigir comprobación de base y preservación sin mezcla silenciosa. |
| Continuidad entre agentes | [Apertura del worktree](../../../src/agent_bus/workspaces/worktree.py#L20) busca por agente. | Sustituir A por B con identidad propia, primero conservando el área y después sin la máquina original. Verificar cambios, permisos, procedencia y detección de material ausente. |
| Alcance de HEAD | [Direct](../../../src/agent_bus/workspaces/direct.py#L20) y [Worktree](../../../src/agent_bus/workspaces/worktree.py#L33) consultan referencias Git. | Mantener HEAD fijo y cambiar contenido preparado, sin preparar, nuevo y eliminado. Comparar bytes restaurados y memoria con un control independiente. Detectar la discrepancia aunque coincidan los SHA. |
| Límites de los artefactos | [ArtifactStore](../../../src/agent_bus/core/artifacts.py#L69) guarda bytes localmente junto a la base, bajo el proyecto, y aplica [256 KiB por contenido](../../../src/agent_bus/core/artifacts.py#L23) en esta vía. | Comparar un contenido válido en el límite y otro un byte mayor. Retirar el archivo en una copia de laboratorio y simular pérdida de máquina. Distinguir rechazo explícito, pérdida detectada y recuperación real desde otra fuente. |

**Contrastes adicionales.** Mantener el PDF como control sin Git. En Odoo, comparar dos áreas con código aislado y datos de prueba compartidos frente a copias coherentes de PostgreSQL y filestore. Introducir después un filestore de otro corte, una dependencia ausente y una nota que afirme un cambio posterior. Exigir diagnósticos distinguibles, sin repetir efectos externos ni usar secretos del participante anterior. Comparar en 2.4.4 la recuperación desde un punto compuesto y desde referencias consistentes. Son pruebas propuestas.

**Métricas por evaluar en 2.4.4, 2.4.5 y 2.4.7.** Tomar como referencia los [objetivos de recuperación ante interrupción y pérdida de datos](https://docs.aws.amazon.com/wellarchitected/2024-06-27/framework/rel-13.html). Evaluar RPO como intervalo máximo tolerable de pérdida respecto del último corte recuperable y RTO como plazo objetivo desde la interrupción hasta recuperar la función requerida. Definir fallo, materiales y función antes de medir. Distinguir volver a consultar el expediente de poder ejecutar y verificar con seguridad. Medir además cambios irrecuperables, trabajo repetido, tiempo hasta la primera acción útil, tokens, transferencia, coste total y calidad según [1.3](07-validacion.md#experimento-de-continuidad-contextual). Un intervalo corto puede ocultar la pérdida de un resultado único. Mantener separados objetivos, observaciones y garantías demostradas. No se han fijado umbrales.

**Decisiones posteriores.** Mantener como principios de partida la trazabilidad, la separación de materiales y efectos y la continuidad verificable de 1.3. Antes de fijar contratos duraderos, considerar por separado identidad y aislamiento del área, preservación coherente con la memoria y vinculación de candidato, evidencia y destino. Reutilizar los asuntos de ADR sobre preservación y relevo ya identificados. Dejar para la [investigación económica](09-investigacion-persistencia.md) la comparación de copias, deltas, deduplicación, reconstrucción, transferencia selectiva y coste de conservación a escala. No se elige tecnología.

#### Variantes de identidad y aislamiento

Reutilizar los escenarios anteriores y el [ensayo vertical propuesto](07-validacion.md#relevo-de-claude-a-codex-en-odoo). Estas seis comprobaciones no requieren seis proyectos ni una infraestructura distinta. Siguen pendientes de reproducción.

| Variación | Evidencia que discrimina el resultado |
|---|---|
| Un agente con dos tareas simultáneas y bases diferentes | Identificar ambas áreas y conservar sus cambios sin que la segunda herede la base o los archivos de la primera. |
| Una tarea, dos agentes sucesivos | Cambiar el titular sin perder versión, autoría ni responsabilidad anterior. Verificar accesos del sucesor. |
| Dos alternativas desde el mismo corte | Distinguir áreas y candidatos, comparar contra la misma base y atribuir cambios, motivación y consumo por alternativa. |
| Restauración en otra máquina y retorno de la original | Distinguir procedencia de ambas instancias, detectar escrituras tardías y preservar aportes alternativos sin sustituir la versión vigente. |
| Dos worktrees con PostgreSQL y filestore compartidos por error | Detectar cada recurso común por separado, incluida una variante con bases separadas y archivos compartidos. Contrastar con copias realmente independientes. |
| Entorno válido para continuar pero insuficiente para reproducir | Variar una dependencia relevante. Demostrar la acción que todavía funciona y rechazar la afirmación de reproducción mientras falte la condición original exigida. |

#### Comprobar si bastan las referencias existentes

Para [2.4.4](05-arquitectura.md#244-preservación-material-y-coherencia-con-la-memoria-operativa), intentar responder las [ocho variantes](07-validacion.md#recuperación-frente-a-cambios-posteriores) usando primero el trabajo, decisiones, intentos, eventos, consumo, artefactos y evidencia disponibles. Diferenciar una relación que nunca se conservó de una fuente inaccesible o una regla de dominio que exige comprobación externa. Una entidad nueva no resuelve por sí sola ninguna pérdida material. Antes de proponerla, identificar el primer vínculo que no se puede reconstruir, demostrar su impacto y comprobar si basta una referencia ya disponible. En el ensayo de 2.4.7 evaluar cómo detectar los diagnósticos que pierden validez tras retirar o caducar una fuente.

#### Portabilidad y alcance de la evidencia

La [comparación macOS ARM y Linux x86](07-validacion.md#equivalencia-por-propósito) es una variante del ensayo vertical, sin resultados experimentales todavía. Conservar evidencia separada de la versión aportada, la base y el resultado integrado. Comparar los métodos existentes antes de diseñar otra representación. La [comparación completa y selectiva](07-validacion.md#verificación-de-candidatos-compuestos) es investigación futura. La política aprobada permite repetir todas las pruebas cuando sea más sencillo, seguro o económico.

### Prioridad de verificación en el integrador

**Investigación prioritaria pendiente de reproducción experimental.** En la inspección estática de `12f3316`, [la preparación del candidato](../../../src/agent_bus/worker/integrator.py#L698) devuelve un indicador de pruebas negativo ante ciertos fallos de creación del worktree, resolución de versión o conservación de la referencia. [La solicitud de revisión](../../../src/agent_bus/worker/integrator.py#L321) transmite ese indicador. Si no se activa antes el bloqueo de seguridad, [el revisor automático](../../../src/agent_bus/worker/gatekeeper.py#L159) interpreta el valor negativo como `CHANGES_REQUESTED`. La [ruta con aprobación obligatoria](../../../src/agent_bus/worker/integrator.py#L412) puede contabilizar reintentos y [avisar al autor](../../../src/agent_bus/worker/integrator.py#L473). La persistencia del dictamen, la política de evidencia y otros controles pueden interrumpir el recorrido. No se afirma que se haya observado el efecto final.

**Criterio de resolución futura.** Contrastar fallo de preparación, prueba funcional fallida y control válido con el mismo candidato. Registrar si se inició el comando, salida, dictamen durable, motivo, notificación, titular y contador de reintentos. Un error de infraestructura debe impedir una publicación carente de prueba sin exigir por sí solo corrección al autor ni imputarle un defecto. Conservar el coste real del intento fallido. Verificar por separado una prueba cancelada y una inconclusa. Antes de cambiar contratos, localizar dónde se pierde la distinción.

### Exclusión de actuaciones tardías

**Investigación pendiente de 2.4.3.** Comparar generaciones de autoridad, credenciales limitadas o revocables, separación material de instancias y precondiciones nativas del destino. La elección de reservas, controles físicos y tecnologías queda abierta. Usar las [variantes del relevo](07-validacion.md#variantes-del-relevo) antes de ampliar contratos.

**Referencia.** El artículo de Mike Burrows sobre [Chubby y el uso de secuenciadores](https://research.google.com/archive/chubby-osdi06.pdf#page=5) describe cómo el receptor de una petición puede comprobar la vigencia de una concesión mediante un secuenciador. Para Agent Bus interesa evaluar si un recurso o una vía obligatoria de escritura puede reconocer y rechazar una generación anterior (fencing token). Un valor registrado solo en el bus no protege una escritura directa. Las precondiciones de versión detectan ciertos cambios de contenido, pero la versión podría seguir intacta tras una revocación.

**Prueba discriminante.** Retener una petición autorizada de A, transferir a B y dejar llegar la petición antigua primero antes y luego después de que el recurso observe la nueva generación. Si solo rechaza valores inferiores al máximo ya visto, la primera ventana puede quedar abierta. Determinar en qué momento se hizo efectiva la exclusión, qué vías la comprueban y cómo se contienen peticiones ya aceptadas. Contrastar con una copia aislada y una automatización antigua que conserve acceso a un destino común. Una espera temporal por sí sola no prueba exclusión.

**Base actual.** [Renovar una reserva](../../../src/agent_bus/core/locks.py#L117) comprueba sesión, adquisición y vencimiento. [Transferir](../../../src/agent_bus/core/tasks.py#L679) actualiza titularidad y auditoría. [Publicar en Git](../../../src/agent_bus/worker/integrator.py#L853) comprueba rama, limpieza y base y contempla conciliación. Son controles diferentes. Verificar qué vías cubre cada uno antes de atribuir protección a otros recursos. Si no hay exclusión comprobable, restringir actuaciones incompatibles y conservar la posibilidad de revisar aportes tardíos por separado.

### Validación de la coordinación delegada

**Trabajo futuro derivado de 2.2.** Inspección estática de `12f3316`. Los casos siguientes son criterios propuestos, sin ejecución experimental. Empezar por las rutas existentes y contrastar cada autorización con una denegación observable.

| Mecanismo reutilizable | Qué demuestra y qué falta |
|---|---|
| [Asignación por instrucción](../../../src/agent_bus/core/instructions.py#L165) y [transferencia auditada](../../../src/agent_bus/core/tasks.py#L679) | Permiten contrastar coordinador, participantes y roles en la primera ruta y comprobar el cambio de titular en la segunda. Registrar un nuevo titular no demuestra que pueda conceder permisos a terceros. |
| [Preparación de candidatos](../../../src/agent_bus/core/bus.py#L1847) y [selección](../../../src/agent_bus/routing/router.py#L31) | Se cuentan tareas en curso y se considera presencia reciente, capacidades declaradas y aprobadas, carga máxima y permiso de edición para implementación. Se ordena por prioridad, carga, clase de coste e identidad. Esa lectura no reserva capacidad ni acredita cuota, contexto suficiente o independencia. |
| [Registro de uso](../../../src/agent_bus/core/usage.py#L25) | Conserva fuente, confianza, tokens y coste estimado. El resumen distingue registros de coste desconocido. Contabilizar a posteriori no demuestra control de compromisos simultáneos ni un techo de facturación externo. |
| [Autenticación y revocación](../../../src/agent_bus/security.py#L72) | Se comprueba el proyecto, vencimiento y revocación de una sesión. Retirar esa credencial no acredita retirada del mandato en otras sesiones, cancelación de procesos o invalidación en destino. |

| Escenario | Prueba y criterio de aceptación | Evidencia mínima |
|---|---|---|
| Subdelegación indebida | A puede asignar a B y B puede ejecutar. B intenta habilitar a C y extender acceso o vencimiento. Exigir rechazo sin divulgar datos. Repetir con permiso expreso de subdelegar en alcance reducido y admitir únicamente lo permitido. | Origen, límites, actores, destinatario, decisión y acceso observado. |
| Doble compromiso | Partir del ejemplo de 50 disponibles. Solicitar dos compromisos simultáneos de 40, repetir la petición admitida y convertir parte de su reserva en consumo. Nunca comprometer 80 ni descontar dos veces. Con coste opaco, declarar el límite de la garantía. | Saldo antes y después, obligaciones únicas, reservas restantes, consumo y cobertura. |
| Coordinadores concurrentes | Permitir revisar documentación y organizar pruebas en paralelo. Luego intentar dos transferencias incompatibles sobre el mismo titular de partida. Exigir una sola resolución válida o escalamiento, sin sobrescritura silenciosa. | Ámbito, recurso, titular esperado, operaciones, decisión y auditoría. |
| Sustitución en trabajo activo | Perder contacto con el coordinador durante una revisión autorizada directamente por el proyecto. Mantener la revisión, comprobar al sustituto y simular regreso del anterior tras retirarle su facultad. Repetir con cuota compartida agotada. | Fundamento de continuidad, instante de relevo, saldo y rechazo de la acción caducada. |
| Revocación con facultades derivadas | Retirar la única base de una delegación con una publicación despachada y otra pendiente. Impedir la segunda, verificar el destino de la primera y evitar duplicados. Conservar una lectura habilitada por otra fuente vigente. | Alcance retirado, dependencias afectadas, acción independiente, intento de contención y recibo o incertidumbre. |
| Independencia | El autor intenta aprobar su versión desde otra sesión cuando se exige revisión independiente. Denegar incluso con reputación alta. Admitir revisión por un tercero elegible y coordinación simultánea del autor en un ámbito compatible. | Identidad efectiva, relación con la versión, política aplicable y ambos veredictos. |
| Disponibilidad cambiante | Tras seleccionar a un candidato, agotar su capacidad o retirar el contexto imprescindible. Antes de ejecutar, exigir nueva comprobación, recuperación autorizada, aplazamiento o sustitución. Al recuperar disponibilidad, mantener intactos los límites de autoridad. | Señal, momento de lectura, información faltante y motivo de la decisión. |

#### Pruebas de procedencia y legitimidad de 2.2.1

Comparar, sobre un mismo encargo y una política identificable, las siguientes variaciones. Conservar actor, asignación, fundamento, versión, restricciones, resolución, hechos observados y consecuencias pendientes. Separar el motivo de la denegación del resultado real en destino.

1. Permitir que una coordinadora sin acceso al contenido asigne una revisión a un participante ya habilitado por el proyecto. Denegarle a ella la lectura. Repetir sin la habilitación del revisor y comprobar que la asignación por sí sola no concede acceso.
2. Sustituir a la coordinadora. Mantener la revisión institucional y comprobar que el sucesor carece de la excepción personal de exportación. Retirar después el mandato del que dependía una facultad temporal y bloquear su nuevo uso.
3. Retirar por separado sesión, responsabilidad, facultad, mandato y acceso al recurso. Cancelar después una tarea y, en otra variante, un objetivo con una contribución compartida. Exigir que cese la actuación afectada y que otra tarea con autorización independiente siga siendo posible. Repetir con una orden ya despachada y comprobar el destino.
4. Intentar eludir una prohibición cambiando de sesión o combinando lectura y escritura concedidas para trabajos distintos. Denegar. Repetir con una política que permita expresamente la operación completa y comprobar el fundamento válido.
5. Cambiar una política después de la decisión. Reconstruir el dictamen histórico con su versión original y evaluar de nuevo la actuación presente. La reproducción de la decisión no debe repetir la operación.

### Mandato y gobernanza del trabajo

**Punto 3 · Investigación comparativa pendiente.** Lectura inicial de Giovanni Racioppi, [Mandato, arXiv:2608.14074v1](https://arxiv.org/abs/2608.14074v1), 14 de agosto de 2026. La [publicación, apartados 3 a 7](https://arxiv.org/pdf/2608.14074v1), describe un modelo, una arquitectura de referencia y un plan de evaluación. Sus objetivos de rendimiento y cobertura no son resultados experimentales acreditados para Agent Bus.

| Aspecto | Idea del trabajo | Evaluación para Agent Bus |
|---|---|---|
| Procedencia | Mandatos firmados y referencia a la cadena y versiones evaluadas. | Reconstruir por qué se admitió o denegó una operación. En 2.2.1 una política institucional puede ser el fundamento directo. Evitar inventar una cadena personal a través del coordinador que asignó. |
| Delegación delimitada | Cada submandato restringe alcance y vigencia y conserva o refuerza la supervisión. | Probar que delegar nunca elimina una confirmación obligatoria. La comparación de límites requiere conocer el significado de la operación. En particular, comparar solo el nombre de `send()` es insuficiente. |
| Auditoría | Separación de decisión y aplicación, registro encadenado de dictámenes y pruebas, con anclajes periódicos. | Conservar razones y referencias mínimas, incluidas denegaciones. La integridad del registro no acredita la verdad de una declaración ni cubre una vía omitida. Evaluar firmas o anclajes solo si el riesgo de alteración y la verificación entre partes lo justifican. |
| Revocación | Distribución de revocaciones y rechazo cuando la información supera un límite de antigüedad. | Comparar la revocación local con un ejecutor desconectado. Estudiar por riesgo cuánto puede envejecer la evidencia y cuándo suspender. Una orden ya recibida exige conciliación independiente. |

**Límites de transferencia.** La cobertura del intermediario MCP depende de que el destino solo acepte la vía protegida. En Agent Bus también hay participantes que operan por fuera. Separar decisión de aplicación es útil aun dentro del mismo proceso. No se adopta un intermediario obligatorio. El artículo contempla ratificación posterior. Para Agent Bus una decisión posterior se registra por separado y conserva el hecho de que faltaba permiso en su momento. No convierte una denegación en una ejecución ni legitima retroactivamente un efecto. El artículo deja cuestiones de cuotas y composición entre autoridades abiertas.

**Cómo decidir en el punto 3.** Repetir los casos anteriores primero con identidad, políticas, asignaciones y auditoría existentes. Comparar después con comprobación explícita de procedencia y vigencia solo donde falle la reconstrucción. Medir decisiones incorrectas, proporción de dictámenes reconstruibles, demora entre revocación y última aceptación indebida, vías cubiertas, latencia añadida y datos sensibles retenidos. Distinguir falta de visibilidad de ausencia de incidentes. Registrar qué fallo persiste y qué mejora demostraría la necesidad de un control adicional. Sin una brecha concreta, conservar la solución más simple. No se aprueba un motor de autorizaciones, una tecnología criptográfica ni un cambio de persistencia.

### Prioridades de continuidad

**Principios aprobados.** La [decisión 1.3](05-arquitectura.md#13-reemplazabilidad-de-los-participantes) fija nueve condiciones de diseño. El cuadro separa lo observado en `12f3316` de las pruebas que habría que superar antes de declarar esas condiciones garantizadas. Los dos primeros casos se comprobaron en el ensamblador aislado. Los demás describen límites de los mecanismos inspeccionados, sin atribuirles incidentes de producción.

| Hallazgo prioritario | Qué existe hoy y se puede aprovechar | Trabajo verificable una vez autorizado |
|---|---|---|
| **Contexto incompleto** | [AgentRunner.assemble_prompt](../../../src/agent_bus/worker/runner.py#L119) incluye identificación, descripción y mensajes. Al pasarle una tarea sintética con marcadores en criterios de aceptación, dependencias, capacidades e independencia, ninguno de esos cuatro campos apareció directamente en el texto. [El comando externo](../../../src/agent_bus/runtimes/registry.py#L44) prepara título y descripción. | Comparar ambos caminos con un criterio crítico que solo exista en un campo estructurado. El relevo debe recibirlo o detener la acción si el presupuesto impide incluirlo. Comprobar acceso y contenido, sin inferir del texto qué controles aplica el servidor. |
| **Vigencia de decisiones · prioritaria en 2.5** | En la misma comprobación con cuatro decisiones, la cuarta sustituía a la segunda. [La selección de las tres últimas](../../../src/agent_bus/worker/runner.py#L153) omitió la primera vigente y mostró la segunda junto a la cuarta sin explicar la sustitución. [DecisionLog](../../../src/agent_bus/core/decisions.py#L14) conserva identidad y relación. [Una consulta fallida](../../../src/agent_bus/worker/daemon.py#L592) puede devolver una lista vacía. | Exigir que una restricción antigua aplicable sobreviva, la sustituida quede fuera de las instrucciones vigentes y una consulta fallida se distinga de la ausencia de decisiones. Repetir tras varias compactaciones y una revocación. [Variar la longitud del historial con presupuesto fijo](07-validacion.md#dependencias-de-información) para distinguir selección pertinente de un simple aumento del límite. |
| **Cambios sin commit** | [El snapshot del worktree](../../../src/agent_bus/workspaces/worktree.py#L31) obtiene dos referencias HEAD. Por sí solas no representan modificaciones pendientes ni archivos nuevos. | En una copia aislada modificar un archivo, crear otro y excluir un señuelo sensible. Interrumpir y comparar los bytes autorizados recuperados desde otra copia. Si faltan, señalar exactamente qué progreso se perdió. No presuponer que sea necesario crear commits automáticos. |
| **Cursor de eventos y punto de recuperación operativo** | [EventLog.checkpoint](../../../src/agent_bus/core/events.py#L166) emite un cursor de entrega. [Pendientes](../../../src/agent_bus/core/coordination.py#L133) lo obtiene antes de leer la bandeja. [HandoffRequest](../../../src/agent_bus/core/coordination.py#L49) exige un estado de entrega y [handoff](../../../src/agent_bus/core/coordination.py#L252) modifica la tarea. | Guardar progreso durante la ejecución y recuperar con el cursor caducado. Comprobar que el guardado conservó estado, titular, reservas y dependencias, sin enviar una entrega o aceptar trabajo. Validar también el camino inverso, donde avanzar el cursor no acredita que se hayan preservado archivos. |
| **Prevención del agotamiento** | [El worker](../../../src/agent_bus/worker/daemon.py#L371) limita turnos, [el ejecutor](../../../src/agent_bus/worker/runner.py#L511) termina procesos al vencer el plazo y [el registro de consumo](../../../src/agent_bus/worker/daemon.py#L478) puede llegar después del turno. [La sesión de acceso](../../../src/agent_bus/security.py#L40) tiene vencimiento propio. | Simular aviso temprano, ausencia de aviso, cuota rechazada, ventana insuficiente, presupuesto limitado, sesión próxima a expirar y corte abrupto. Verificar qué se preservó antes del límite, cuánto tardó y si se evitó iniciar una acción que no podría cerrarse. |

**Reutilización antes de ampliar.** Contrastar [HandoffContext](../../../src/agent_bus/types.py#L195), el [contexto de proyecto](../../../src/agent_bus/core/bus.py#L1681), registros de decisiones, pendientes, artefactos y evidencia con el [ensayo de continuidad](07-validacion.md#experimento-de-continuidad-contextual). Una estructura declarada no garantiza uso operativo. El YAML global no aporta por sí mismo un historial versionado por trabajo. El patrón de [descubrir y ampliar en Ops Brain](02-ops-brain.md) inspira el acceso progresivo, sin importar sus límites de truncamiento.

**Evolución condicionada.** Empezar por verificar recuperación determinista y en frío. Evaluar después si merece la pena materializar índices y vistas, añadir compactación semántica local o adaptar intervalos y reinicios al consumo observado. Justificar cada mecanismo por menor pérdida o coste total sin degradación de calidad. Esta decisión no impone un nuevo almacén, agente de memoria ni servicio de caché.

### Qué requiere una decisión arquitectónica independiente

Los ADR existentes de este documento tratan autoridad operativa (002), aceptación y publicación (003), identidad y conciliación (004) y conocimiento externo (005). No se requiere un ADR por cada invariante. Antes de comprometer contratos duraderos, resolver por separado los asuntos siguientes.

- **Ciclo de vida del objetivo.** Definir revisión, aceptación, cancelación, transferencia y contribución compartida antes de exponer vínculos persistentes. Considerar descomposición solo cuando un caso exija aceptación independiente.
- **Resultados y verificación.** Decidir cómo identificar procedencia, vigencia y reutilización de afirmaciones cuando el primer caso entre tareas exceda las referencias disponibles. Separarlo de la aprobación editorial de conocimiento del ADR-005.
- **Atribución económica.** Acordar identificación de cargos, reparto y cobertura antes de automatizar presupuestos o comparar costes entre estrategias.
- **ADR sobre autoridad documental y compactación.** Definir cómo distinguir contenido original y derivado, resolver ediciones concurrentes, invalidar vistas, proteger metadatos y respetar retención y revocación. Relacionarlo con ADR-002 y ADR-005. Probar que editar una nota no altera la autoridad operativa y que regenerar la vista conserva el original.
- **ADR sobre preservación y recuperación del espacio de trabajo.** Determinar qué constituye un punto recuperable, qué cambios se pueden guardar, cómo comprobar la consistencia entre archivos y registros y cómo participar ante señales incompletas de agotamiento. Anclarlo al corte sin nota final y a la recuperación sin commit.
- **ADR sobre relevo seguro.** Precisar cómo impedir efectos tardíos del titular anterior, distinguir renovación de transferencia y delimitar las acciones independientes durante la conciliación. Coordinarlo con ADR-002 y ADR-004. Probar pérdida de respuesta y retorno del actor anterior.

Son temas pendientes, sin numeración ni decisión técnica anticipada.

## Cómo registrar una decisión

Reservar un ADR para una elección costosa de revertir o que cambie una garantía entre componentes. Conservar los campos de las fichas siguientes, enlazar la evidencia y registrar fecha, autor de la decisión y alcance cuando el operador se pronuncie. Una decisión puede quedar en `Proposed`, pasar a `Accepted` o `Rejected` y, con el tiempo, quedar `Deprecated` o `Superseded`. Si otra la sustituye, enlazar ambas sin reescribir la historia. La aprobación del diseño y la autorización para iniciar cambios son pasos separados.

## ADR-002 · Una autoridad operativa por proyecto

**Fecha y estado** — 2026-12-15 · **Proposed**

**Contexto y problema.** Hoy coexisten rutas de coordinación, planificación, consola, MCP, ejecución y publicación. Un segundo tablero con autoridad propia o un coordinador dueño de la conversación obligaría a resolver cuál de dos titulares o dos decisiones prevalece tras un corte.

**Alternativas.** Dejar que la conversación del coordinador sea el registro, sincronizar dos gestores editables o conservar un único estado de trabajo con adaptadores. Un coordinador inteligente simplifica encargos ambiguos, pero su disponibilidad y su criterio no deberían condicionar la validez de una transición.

**Decisión propuesta y justificación.** Conservar el hub por proyecto y sus registros actuales como autoridad del trabajo. Reutilizar reglas deterministas al autorizar transiciones desde cualquier cliente. Mantener la inferencia, la elección del plan, la experiencia de Urdivo y el acceso a sistemas externos detrás de sus propias fronteras. El destino acredita el efecto que recibió. Se puede ensayar dentro del proceso actual.

**Consecuencia positiva.** Un relevo puede reconstruir la tarea sin el planificador, el chat ni una interfaz determinada. **Coste y riesgo.** Un hub caído limita la coordinación. Una restauración antigua puede contradecir un efecto ya ocurrido. Exigir recuperación independiente y conciliación antes de reanudar escrituras.

**Evidencia.** [Arquitectura observada](01-estado.md), [responsabilidad por sistema](05-arquitectura.md) y [prueba de recuperación manual](07-validacion.md). **Revisar si** se demuestra que dos ubicaciones necesitan trabajar desconectadas con escrituras simultáneas o que la recuperación de un solo hub no satisface un objetivo operativo medido. **Relación.** Extiende la separación de planificación y ejecución del ADR-001 sin sustituirla.

## Prioridad de publicación y cierre

**Inspección estática.** [Preparar la combinación](../../../src/agent_bus/worker/integrator.py#L698) y [publicarla](../../../src/agent_bus/worker/integrator.py#L853) son momentos distintos. La lectura de la referencia esperada precede al avance rápido. El [ensayo pendiente](07-validacion.md#publicación-condicionada-y-cierre-administrativo) debe establecer si se incumple una precondición exacta en el recorrido completo. Quedan abiertos concurrencia, transacciones y coherencia local y remota.

[El integrador](../../../src/agent_bus/worker/integrator.py#L1052) solicita el cierre por [HTTP](../../../src/agent_bus/core/bus.py#L1095), donde se comprueba el actor y, con principal autenticado, el rol de administrador o coordinador. La [prueba de permisos](../../../tests/test_coordination_workflow.py#L360) contempla un cierre y su repetición sin publicar en Git. [El flujo interno](../../../src/agent_bus/workflows/runner.py#L185) puede llamar directamente a [finish_integration](../../../src/agent_bus/core/tasks.py#L562) si recibe `merged` y aún no observa `done`. El método recibe la tarea, actualiza estados distintos de `done` y en ausencia de actualización consulta el registro. Investigar qué hechos aporta cada llamador y si el cierre oculta una conciliación pendiente. El ADR-003 sigue abierto.

## ADR-003 · Separar cierre, aceptación y permiso de aplicar

**Fecha y estado** — 2026-12-15 · **Proposed**

**Contexto y problema.** El cierre del responsable, el informe de pruebas, el veredicto del revisor, la respuesta a una pregunta y la escritura en Git prueban hechos distintos. Un consumidor puede atribuir a `done` una garantía que la ruta utilizada no exigió.

**Alternativas.** Exigir revisión y aprobación manual para toda tarea, confiar en el cierre del autor o exigir comprobaciones proporcionales en la acción que produce el efecto. El primer extremo encarece consultas sencillas. El segundo deja sin protección la publicación.

**Decisión propuesta y justificación.** Conservar la tarea. Hacer explícitos declaración, revisión, prueba, cumplimiento de política, autorización y efecto observado según el riesgo. Empezar por aplicar un candidato a una rama compartida protegida. Antes del efecto comprobar sujeto, acción, destinatario, versión, base pertinente, vigencia y posibilidad de revocación. Registrar quién autorizó, con qué evidencia y qué ocurrió. Para un informe usar la versión de la fuente y la huella de la salida. Una delegación previa puede cubrir una acción ordinaria y acotada.

**Consecuencia positiva.** Se puede reusar una verificación válida sin transferir permisos a otro destino. **Coste y riesgo.** Puede introducir esperas y romper supuestos de clientes que tratan el cierre como aceptación. Si hay otra vía de escritura, la garantía se limita al camino mediado. Inventariar los accesos directos y exigir protección en destino antes de anunciar una garantía global.

**Evidencia.** [Prueba de informe insuficiente](../../../tests/integration/test_evidence_policy.py#L26), [entradas de cierre e invariantes 2, 3, 5 y 9](06-garantias.md) y [manuscrito, pp. 13–23](03-manuscrito.md). **Revisar si** el caso simple exige pasos innecesarios, el verificador carece de independencia o un destino no permite comprobar la versión. **Relación.** Precisa el límite de autoridad del ADR-002 y la separación del integrador del ADR-001.

## ADR-004 · Distinguir retransmisión, corrección y efecto incierto

**Desarrollo contractual en revisión.** El [documento 14](14-contrato-identidad-e4.md) desarrolla esta propuesta para E4. El operador adoptó provisionalmente C con custodia previa del emisor. D se reserva para compromisos de coordinación anticipada, descubrimiento independiente o recuperación adicional. Cada garantía declara inicio, custodio y pérdidas cubiertas. El hub gobierna los compromisos que le corresponden sin exigir la entrega universal de intenciones privadas. Distinguir idempotencia, concurrencia y recuperación de consecuencias. El operador aprobó conceptualmente la exclusividad por ámbito, la separación de dictámenes, resoluciones y consecuencias con evidencia propia y las facultades ordinarias del sucesor sujetas a elegibilidad y política. Aprobadas las cinco propuestas del tercer punto y la alternativa C de resolución con obligaciones recuperables. El ADR permanece en `Proposed` durante la validación. La nueva sesión se regirá por el [mandato E4](AGENT-BUS-IMPLEMENTACION-E4.md).

**Fecha y estado** — 2026-12-15 · **Proposed**

**Contexto y problema.** Al repetir una petición por pérdida de respuesta se quiere recuperar la operación original. Al corregir una entrega rechazada se quiere conservar la misma tarea y ejecutar trabajo nuevo. En dos reproducciones, un avance con comando externo recuperó el éxito anterior después del rechazo.

**Alternativas.** Una clave por tarea impide distinguir correcciones. Una clave aleatoria por llamada puede duplicar efectos. Crear otra tarea para cada corrección fragmenta el historial. Una operación lógica estable por intención autorizada permite diferenciar las situaciones sin exigir infraestructura distribuida.

**Decisión propuesta y justificación.** Distinguir el identificador duradero de tarea, la operación con intención y alcance comprobables, el intento de ejecución y la referencia del efecto en destino. Reenviar la misma operación devuelve su estado. Si la clave se reutiliza con otra intención, declarar conflicto. Autorizar una corrección abre un intento diferente sin borrar el anterior. Una respuesta perdida tras una escritura exige consultar primero el destino. Si sigue incierta, bloquear la repetición y escalar. Al cambiar de sesión, autenticar al nuevo actor antes de mostrar o retomar nada.

**Consecuencia positiva.** Permite probar ambos tipos de repetición y atribuir el gasto de corregir. **Coste y riesgo.** Relacionar intentos antiguos puede dejar casos ambiguos. Dos actores pueden competir al reanudar. El destino puede carecer de recibo o idempotencia. Limitar la promesa a lo comprobable y mantener intervención manual. No se promete ejecución externa exactamente una vez.

**Evidencia.** [Reproducción local y control negativo](01-estado.md#reproducción-del-primer-caso--15-de-diciembre-de-2026), [invariante 11](06-garantias.md) y [escenarios D y E](07-validacion.md). **Revisar si** un adaptador no distingue intento y efecto, una retransmisión lanza otro proceso o un relevo no puede conciliar. **Relación.** Concreta la continuidad de ADR-002 y evita atribuir al candidato de ADR-003 un intento anterior.

## ADR-005 · Mantener el conocimiento aprobado en su fuente

**Fecha y estado** — 2026-12-15 · **Proposed**

**Contexto y problema.** Las decisiones y pruebas sirven para aprender. Duplicar un corpus crea problemas de vigencia, permisos, coste y retirada. Un resumen útil en la sesión de origen puede ser erróneo o confidencial en otra.

**Alternativas.** Guardar el conocimiento corporativo y la búsqueda en el bus, depender de la memoria privada del agente o conservar referencias comprobables a fuentes bajo autoridad editorial.

**Decisión propuesta y justificación.** Conservar en Agent Bus lo necesario para explicar y reanudar el trabajo. Referenciar el procedimiento y la versión empleados. Proponer lecciones con evidencia y dejar que el responsable de la fuente las valide, publique y retire. Comenzar con archivos autorizados. Posponer puente a Ops Brain, índices semánticos compartidos y sincronización de estados.

**Consecuencia positiva.** Menor duplicación y posibilidad de revertir una regla sin perder la historia. **Coste y riesgo.** Una referencia rota o revocada puede impedir el relevo. Exigir huella, procedencia, ámbito, dueño y tratamiento de la ausencia. Preservar una instantánea autorizada solo si la comprobación posterior lo justifica.

**Evidencia.** [Retirada del almacén de conocimiento en Ops Brain](02-ops-brain.md), [manuscrito, pp. 27–31](03-manuscrito.md) y [matriz de reutilización](04-contraste.md). **Revisar si** se mide una pérdida repetida por acceso entre máquinas o una mejora reproducible de una fuente indexada con aislamiento equivalente. **Relación.** Delimita la memoria de ADR-002. La promoción de una lección puede tratarse como una aplicación protegida según ADR-003.

## Hoja de ruta condicionada a la aprobación

Las fases corresponden a los temas del mandato. Su orden práctico se indica en la tabla. **P0** condiciona la confianza en el resultado, **P1** permite medir y recuperar, **P2** requiere evidencia de necesidad. El esfuerzo bajo, medio o alto expresa alcance relativo, sin estimaciones ficticias de calendario. Se conserva la operación existente durante la evaluación.

| Orden y punto de partida | Problema y valor esperado | Dependencia, riesgo y esfuerzo | Criterio de aceptación y evidencia | Alternativa mínima |
|---|---|---|---|---|
| 1 · Fase 0, P0. 1.1 a 1.3, 2.1, 2.2, 2.3, 2.4.1, 2.4.2, 2.4.3, 2.4.4, 2.4.5, 2.4.6, 2.4.7, 2.4.8, 2.5, 2.6 y 2.7 acordadas conceptualmente. ADR pendientes. | Las guías mezclan visión y comportamiento. Acordar qué se garantiza y qué queda abierto. | Revisión del operador. Riesgo de convertir borradores en política. Bajo. | Pronunciamiento explícito por ADR, acción sensible inicial y tratamiento de excepciones. Conservar el alcance de la decisión. | Revisar solo los cuatro enunciados y el fallo reproducido. |
| 2 · Fase 1, P0. Existen tarea, operación, titular, reservas e intentos. | La devolución externa puede cerrar una corrección sin ejecutarla. Evitar falsos avances y repeticiones. | ADR-004. Compatibilidad con operaciones previas, carreras y pérdida de respuesta. Medio. | E debe fallar con el comportamiento actual y distinguir reenvío de corrección. D debe impedir doble efecto o detenerse. Conservar historial, candidato, recibos y resultado de interrupciones. | Caracterizar la ruta externa y comprobar manualmente el nuevo intento antes de continuar. |
| 3 · Fases 1 y 2, P0. Reclamación y asignación aplican condiciones distintas. | Un encargo con titular podría avanzar con dependencias pendientes o tras perder autoridad. Proteger inicio y relevo. | ADR-002. Afecta a varios clientes. Medio. | Misma decisión esperada por entrada para dependencias, cambio de titular, proyecto, revocación y vencimiento. Probar carrera y actor tardío. Registrar negativas y efectos ausentes. | Exigir comprobación en el punto único de despacho usado por el primer caso. |
| 4 · Fase 2, P0. Hay controles estrictos en una ruta Git. | Acreditar versión aceptada y efecto sin confundirlos con cierre. | ADR-003, acceso protegido al destino y verificador confiable. Riesgo de vía alternativa y bloqueo excesivo. Medio a alto. | B, E y H. Rechazar versión o base obsoletas y permiso revocado. Probar fallo entre publicación y registro. Contrastar evidencia, decisión y referencia en destino. | Una rama de laboratorio protegida y una decisión humana acotada. |
| En paralelo desde el inicio del ensayo · Fases 3 y 6, P1. Consumo parcial, suite y recuperación disponibles. | Sin línea base, una tarea fallida rápida aparenta eficiencia. Medir coste humano, calidad y continuidad. | Rúbrica fija, presupuesto del ensayo y registro independiente. Riesgo de doble conteo. Bajo para registro manual, medio para automatizarlo. | [Seis bloques emparejados](07-validacion.md), cobertura de atribución, fallos incluidos, corte seguro y restauración por una persona sin hub. Informar huecos antes de comparar precios. | Hoja externa del observador y un bloque de calibración excluido del análisis. |
| Después de contrastar el relevo · Fase 4, P1. Contexto, decisiones y referencias ya existen. | Evitar reconstruir el chat o repetir una lección retirada. | ADR-005 y dueño editorial. Riesgo de fuga o referencia obsoleta. Bajo. | I y G. Recuperar una versión disponible y detenerse ante una retirada. Reutilizar una lección aprobada y demostrar su reversión. | Una ficha manual versionada y enlazada. |
| Solo si aparece demanda · Fase 5, P2. Ya hay varios clientes y contratos de ejecución. | Comprobar qué puede sustituirse sin perder controles ni copiar estado. | Evidencia de limitación en K, contrato actual y segundo cliente o ejecutor. Riesgo de dependencias y compatibilidad. Medio a alto. | Mismo caso permitido y denegado desde dos clientes. Repetir al desconectar el adaptador y comparar titular, visibilidad y efectos. | Sin puente. Compartir una referencia a la fuente si el receptor ya tiene acceso. |
| Antes de ampliar uso · Fase 6, P1. Hay pruebas locales, falta validación operativa representativa. | Cuantificar seguridad, recuperación, rendimiento y fricción de adopción. | P0 resueltos y piloto favorable. Riesgo de extrapolar un laboratorio. Alto. | C, F, J y K en entornos autorizados. Registrar restauración, aislamiento, consumo, latencia y colas bajo carga acordada. Un nuevo usuario completa la guía sin asistencia oculta. | Simular en dos procesos, sin clientes reales ni despliegue distribuido. |

**Orden recomendado.** Fijar la rúbrica y medir el estado inicial antes de atribuir mejoras a una corrección. Empezar por E como prueba diagnóstica independiente del piloto. No mezclar versiones del bus en una condición experimental. Si el diagnóstico impide completar un bloque con seguridad, registrar el fallo, detener ese bloque y repetir la comparación en otra serie después de una decisión separada. Adelantar las pruebas de recuperación y la comprobación sin Git. Aplazar el motor de cuotas, el enrutamiento por coste, una memoria central y la distribución entre servidores.

## Cambios documentales propuestos

| Fuente que ya existe | Cambio sujeto a aprobación | Qué evitar |
|---|---|---|
| [README](../../../README.md) y [docs/README](../../README.md) | Mantener entrada corta y un solo índice. Añadir una ruta para entender propósito, recorrido real, garantías y límites con ejemplos de entrega, devolución y publicación. | Otro portal con la misma lista de funciones. |
| [AGENTS](../../../AGENTS.md), [CLAUDE](../../../CLAUDE.md), [contribución](../../../CONTRIBUTING.md) y [desarrollo](../../development.md) | Mantener AGENTS como entrada de agentes. CLAUDE ya remite a esa fuente. Conservar instrucciones de instalación separadas de las de trabajo. Enlazar validación y recuperación manual desde desarrollo. | Repetir reglas por cliente o modificar el protocolo con una hipótesis. |
| [CONTEXT](../../../CONTEXT.md), [coordinación](../../coordination-workflow.md) y [workflows](../../workflows.md) | Definir entrega, transferencia, reintento y corrección. Mostrar los dos destinos tras rechazo y qué se debe comprobar al reanudar. | Usar una sola acepción de traspaso o equiparar `done` con una prueba. |
| [Arquitectura V2](../../../ARCHITECTURE_V2.md), [hoja V2](../../../ROADMAP_V2.md) y [ADR-001](../../adr/001-pluggable-planning-and-runtime.md) | Fechar la situación histórica. Consolidar una vista vigente con límites, modelo e invariantes en el índice de arquitectura. Vincular el compilador que ya existe. Promover únicamente decisiones autorizadas al directorio de ADR. | Reescribir el razonamiento histórico o mantener dos hojas de ruta activas. |
| [Seguridad](../../../SECURITY.md), [autenticación](../../authentication.md), [reservas](../../locks.md) y [demostración](../../demo.md) | Explicar frontera local, autenticación, revocación y control del destino. Asociar cada garantía a una prueba y declarar qué partes de la demo son simuladas. | Prometer aislamiento de procesos mediante una reserva o tratar un administrador automático como prueba de voluntad humana. |

## Respuestas a las 28 preguntas del mandato

Las respuestas sintetizan juicio de diseño y alcance observado. Para auditar un mecanismo concreto, consultar [estado](01-estado.md), [contraste](04-contraste.md), [dominio](05-arquitectura.md), [invariantes](06-garantias.md) y [validación](07-validacion.md).

| Nº | Pregunta abreviada | Respuesta |
|---|---|---|
| 1 | Problema fundamental | Al cambiar el ejecutor se pueden perder propósito, autoridad y prueba. El coste recae en quien reconstruye el trabajo o asume el riesgo de repetirlo. |
| 2 | Unidad fundamental | Objective mide el resultado estratégico, Task delimita la responsabilidad operativa y Attempt identifica la ejecución. Una tarea puede ser independiente. |
| 3 | Ventaja sobre tareas y mensajes | Relacionar una transición con el actor autorizado, la versión, el intento y la evidencia, y bloquear acciones cuando faltan requisitos. El alcance actual varía por ruta. |
| 4 | ¿Orquestador inteligente central? | Prescindible. Una persona o plantilla puede planificar. Un modelo puede proponer cuando hay ambigüedad. |
| 5 | Trabajo determinista | Autenticar, controlar titularidad y dependencias, filtrar candidatos, comprobar vencimiento, comparar huellas, deduplicar y aplicar reglas explícitas. |
| 6 | Fuente de verdad | El hub y su persistencia por proyecto para trabajo y decisiones. El sistema de destino para el efecto observado. Documentar la discrepancia si divergen. |
| 7 | Intención y permiso | Un encargo pide una acción. La autoridad vigente sobre esa acción, versión, recurso y destino permite realizarla. |
| 8 | Incumplimiento | Conservar evidencia, contener efectos, clasificar causa y pedir corrección, aclaración, reasignación o interrupción bajo límites. |
| 9 | Resultado correcto | Contrastar el criterio con la versión exacta y la fuente original. Exigir pruebas, revisión y decisión proporcionales al riesgo. Comprobar el efecto cuando corresponda. |
| 10 | Continuidad | Conservar referencias recuperables, responsable, límites, decisiones, fallos y último efecto. Revalidar acceso del sustituto y conciliar primero. |
| 11 | Compartir y aislar | Compartir el mínimo autorizado para la tarea. Separar credenciales, otros proyectos, datos ajenos, trazas sensibles y conversación privada. |
| 12 | Independencia de la buena conducta | Validar transiciones en el hub y aislar herramientas y destinos fuera del modelo. Probar denegaciones y vías alternativas. |
| 13 | Estado, contexto, memoria y conocimiento | Estado es lo que rige hoy. Contexto es la selección para actuar. Memoria es lo que se conserva a través del tiempo. Conocimiento es información validada para reutilización bajo condiciones. |
| 14 | Fuera del núcleo | Inferencia, interfaz de colaboración, control físico del equipo, secretos del destino, edición del corpus, entrenamiento y reglas empresariales. |
| 15 | Sobreingeniería | Un motor de políticas universal, sincronizar dos gestores, crear servicios por entidad o distribuir una carga que aún no se ha medido. |
| 16 | Simplificaciones | Reusar tarea, intento y artefacto. Consolidar criterios de autorización por acción. Leer fuentes externas por referencia. |
| 17 | Adoptar de Ops Brain | Separar acciones de avisos, leer primero pendientes compactos, ampliar por referencia y limitar integraciones por remitente y destinatario. |
| 18 | Ideas incompatibles | Cerrar por visibilidad en un dominio de confianza amplio perdería separación de funciones. Un agregado de alertas tampoco sirve como recibo de ejecución. |
| 19 | Consecuencias del manuscrito | Exigir criterio, parada, procedencia, verificación externa y evaluación por resultado aceptado. Tratar ahorro y aprendizaje como hipótesis medibles. |
| 20 | Urdivo | Mantiene proyectos y revisiones locales. Al vincular trabajo delegado, distinguir el dictamen sobre la integración del veredicto sobre cada implementación. Véase el [contraste](10-urdivo.md). |
| 21 | ¿Sin MCP? | Sí para coordinación mediante HTTP y CLI. Algunos clientes perderían su vía de integración. |
| 22 | ¿Sin Git? | Mensajería, tareas y artefactos permiten trabajo general. La aceptación completa de un resultado sin Git debe validarse en I. El integrador Git requiere Git. |
| 23 | ¿Sin coordinador LLM? | Sí. Las operaciones explícitas y flujos deterministas permiten coordinar sin inferencia de planificación. |
| 24 | Garantía propia | Decisiones y registros que el hub media bajo autenticación, almacenamiento y entorno de confianza. La verdad del contenido y las escrituras directas de terceros quedan fuera de ese alcance. |
| 25 | Versión mínima | Un proyecto, identidad, tarea y criterio, titular, intercambio persistente, control de conflictos, intento, resultado verificable, decisión y recuperación. Un cliente basta para demostrarla. |
| 26 | Aportación propia | La combinación de continuidad entre ejecutores con control humano sobre una entrega identificable y sus efectos. Es una hipótesis de valor diferenciador, sin pretensión de prioridad histórica. |
| 27 | Refutación | En casos comparables, depender del chat privado para retomar, duplicar escrituras o perder autoridad refuta la garantía en ese caso. No mejorar tiempo humano con calidad constante cuestiona la ventaja económica. |
| 28 | Qué conservar al recortar | Proteger el recorrido mínimo de la pregunta 25 y sus pruebas. Sacar primero del camino obligatorio paneles avanzados, control de terminales, planificación especializada, elección automática de proveedor y adaptadores experimentales. Ninguno es indispensable para demostrar un relevo seguro. |
