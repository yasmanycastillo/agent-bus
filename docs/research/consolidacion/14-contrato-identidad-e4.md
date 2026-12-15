# 14 · ADR-004 · Identidad lógica e idempotencia de veredictos E4

**Proposed · 15 de diciembre de 2026 · Validación experimental pendiente.** Desarrollo de [ADR-004](08-decisiones.md#adr-004--distinguir-retransmisión-corrección-y-efecto-incierto). El operador aprobó las fases A y B del [informe 13](13-revision-experimental-y-runtime.md). Se adopta provisionalmente C como mecanismo general y se reserva D para compromisos explícitos de coordinación anticipada, descubrimiento independiente del emisor o recuperación adicional. El operador aprobó conceptualmente la exclusividad por ámbito, la separación entre dictamen, resolución y consecuencia y la habilitación ordinaria del sucesor por política del proyecto. También aprobó las cinco propuestas del tercer punto y su alternativa C, con resolución y obligaciones recuperables. La matriz ampliada sigue sin ejecutar.

## Decisión propuesta

Antes de transmitir un veredicto, el emisor conserva una identidad estable para la operación. El hub la reconoce dentro del proyecto y la clase de operación. Antes de admitir una decisión nueva exige además la revisión esperada del objeto, el candidato examinado y autoridad vigente. Cada consulta o retransmisión conserva su propia procedencia.

**Ejemplo decisivo.** Con mandato para resolver individualmente, Bob aprueba A sobre la revisión 7. El hub registra D y avanza a 8, pero se pierde la respuesta. Desde otra sesión Bob recupera D. Si después llega B, la constancia de D sigue refiriéndose a A. Una aprobación nueva basada en 7 debe encontrar conflicto. Una nueva intención sobre la revisión actual requiere otra identidad y que la política permita decidir de nuevo. Los números ilustran la semántica propuesta.

**Tres garantías independientes.** La idempotencia evita repetir el acto propio de cada operación. La concurrencia impide decisiones incompatibles sobre la misma revisión. La consistencia y recuperación de consecuencias permite determinar qué obligaciones generó una decisión, cuáles se cumplieron y cómo resolver las restantes. Un único rechazo válido puede dejar una implementación sin reabrir aun cuando las dos primeras garantías se hayan cumplido.

**Límite de responsabilidad.** Para los compromisos que gobierna, Agent Bus debe poder identificar el alcance, el custodio, la garantía ofrecida, la evidencia para comprobarla y la respuesta ante incumplimiento. Si una intención nunca se le comunicó y tampoco existe una fuente recuperable accesible, no se le exige descubrirla. Cuando el encargo exija descubrimiento independiente, exigir antes una vía demostrable o limitar esa actuación. La ausencia de registro local después de un envío posible no prueba que nada ocurrió.

## Evidencia e inventario acotado

Inspección del árbol local sobre `b1c7fe2` con la corrección del informe 13. [E4 original](12-evidencia.json) y [E4 posterior](13-evidencia.json) contienen las mismas 36 observaciones por tanda. El [laboratorio](../../../experiments/architecture/test_arch_decision_replay.py) usa HTTP sintético. La simultaneidad ya ensayada corresponde a entregas con clave. La interrupción controlada tras persistir un veredicto y la competencia entre dos veredictos siguen pendientes.

| Mecanismo actual | Qué se puede reutilizar | Límite y contraste |
|---|---|---|
| [CLI](../../../src/agent_bus/cli/main.py#L620) y [worker](../../../src/agent_bus/worker/daemon.py#L413) | Publican a la ruta de veredicto. El worker distingue implementaciones. | La CLI permite omitir SHA. El worker indica implementación sin fijar SHA en esta llamada. Un reenvío tardío podría resolver otro candidato. Riesgo estático. |
| [Ruta de veredicto y lecturas](../../../src/agent_bus/core/bus.py#L1201) | Con sesión, el principal determina el actor. El historial permite localizar una decisión ya conocida. | La ruta también contempla identidad declarada sin principal. El cuerpo procesado no vincula clave lógica y revisión esperada. En `same` y `new_session` se observan dos decisiones con IDs distintos y dos auditorías por repetición. |
| [ReviewLog](../../../src/agent_bus/core/reviews.py#L22) | Comprueba titularidad, independencia, política de proveedor y candidato. Guarda la implementación elegida. | Busca el último candidato completado. Si varias implementaciones comparten SHA se toma la primera coincidencia. Las comprobaciones preceden a la transacción de escritura. La sesión del revisor se construye vacía en esta vía. Hay que ensayar ambigüedad y cambios concurrentes. |
| [Escritura y auditoría](../../../src/agent_bus/core/reviews.py#L122) | Una transacción inserta revisión y evento `gatekeeper_review` y ejecuta el cierre condicional. Hay consulta interna por `review_id`. | El identificador de la decisión surge al construirla. El evento observado se relaciona por tarea y actor, sin enlace explícito a la operación en esa inserción. [POST /reviews](../../../src/agent_bus/core/bus.py#L1158) es otra vía con identidad autenticada. Comprobar qué consumidores le atribuyen valor vinculante antes de equipararla. |
| [Solicitud de cambios](../../../src/agent_bus/core/bus.py#L1231) y [reapertura](../../../src/agent_bus/core/bus.py#L1929) | Distingue implementación rechazada, notificación y espera de nueva entrega. | La reapertura sigue al guardado y contiene escrituras separadas. Posible interrupción con decisión persistida y efectos incompletos. Requiere reproducción. |
| [Coordinación](../../../src/agent_bus/core/coordination.py#L161) y [entrega](../../../src/agent_bus/core/coordination.py#L229) | Huella de argumentos, revalidación de sesión dentro de la escritura, conflicto y devolución del resultado. | [La clave](../../../src/agent_bus/reputation/database.py#L37) combina sesión, clase y operación. `key_parallel` produce un intento y una repetición reconocida, `key_conflict` devuelve 200 y 409, `key_session` produce dos intentos. No retirar el ámbito de sesión de reservas o credenciales. |
| [Lotes de tareas](../../../src/agent_bus/core/tasks.py#L245), [mensajes](../../../src/agent_bus/reputation/database.py#L101) e [intentos](../../../src/agent_bus/runtimes/external.py#L39) | El lote busca tareas por clave, mensajes combinan remitente y clave, el runtime recupera un intento conocido y restringe el inicio ante un intento desconocido. | Los ámbitos y los resultados reutilizados difieren. No inferir identidad de veredicto de una clave de tarea, mensaje o intento. |

En `later` hay dos decisiones deliberadas y ninguna adicional por el reenvío. En `next` la solicitud antigua recibe 409. Conservar esa protección. El [comparador histórico](../../../experiments/architecture/test_arch_decision_replay.py#L135) detecta repeticiones de SHA, veredicto y actor en su montaje. Esa coincidencia es insuficiente para decidir si dos intenciones reales eran la misma. La igualdad numérica de auditorías y revisiones usada en el ensayo original tampoco identifica por sí sola al autor de cada transmisión. Mantener intactos los criterios de 11–13 y comprobar la correlación nueva aparte.

## Vocabulario y autoridad

| Concepto | Alcance contractual |
|---|---|
| Intención | Propósito legítimo, por ejemplo pedir una corrección concreta. Puede exigir varias operaciones. |
| Operación lógica | Actuación identificable y delimitada que se desea reconocer al repetir la solicitud. En E4, emitir un veredicto sobre una implementación concreta. |
| Intento | Ejecución de trabajo con desenlace y consumo propios. Consultar o retransmitir no exige abrir otro intento de trabajo. |
| Transmisión | Cada envío concreto, incluso el que pierde su respuesta. Un reintento de transporte conserva la operación. |
| Participante | Persona, agente o procedimiento identificable que actúa bajo una responsabilidad. Distinguir al autor original del intermediario y del sucesor. |
| Sesión | Contexto de autenticación y vigencia del acceso. Puede cambiar sin cambiar la operación. |
| Efecto | Cambio acreditable en un ámbito. Decidir, cerrar, reabrir, notificar y publicar tienen confirmaciones distintas. |

Estas distinciones no prescriben siete registros, tablas o servicios. Una decisión de dominio conserva un identificador y un autor. Las consultas, retransmisiones y denegaciones pueden producir varios eventos de auditoría legítimos. Un evento de consulta no cuenta como nueva emisión. Una repetición de la emisión vinculante sí supone un problema aunque el estado final parezca idéntico.

**Tres actos con evidencia propia.** Un dictamen expresa el juicio emitido por un participante sobre una versión y cita las pruebas, limitaciones y fuentes que lo sustentan. Una resolución fija la disposición vinculante del ámbito. Debe identificar autoridad, revisión, política y procedimiento aplicados, dictámenes considerados, discrepancias, exclusiones justificadas y evidencias determinantes. Una consecuencia materializa una obligación concreta de esa resolución y requiere prueba de su cumplimiento en la fuente competente. Un mismo acto puede emitir y resolver bajo mandato individual. Distinguir esos significados no requiere duplicar registros.

El proyecto define mandatos, incompatibilidades y reglas sobre cuántas decisiones admite cada revisión. El revisor responde por su juicio. El cliente conserva la identidad antes del envío, la versión vista y la intención pendiente. Agent Bus decide el reconocimiento del trabajo delegado y protege la transición que controla. El custodio de cada efecto confirma su propio cambio. Urdivo podría custodiar un dictamen bajo mandato según [2.7](10-urdivo.md). Emitirlo y reconocerlo son operaciones relacionadas con autoridades distinguibles.

| Facultad comprobada al actuar | Alcance mínimo |
|---|---|
| Consultar historia | Descubrir operaciones y ver metadatos autorizados sin revelar contenido restringido. |
| Recuperar resultado | Acceder a la constancia y a las partes permitidas de su contenido. No reactivar vigencia ni descargar evidencias sin permiso. |
| Conciliar | Contrastar fuentes y, si el mandato lo cubre, corregir la correspondencia local dejando rastro. |
| Ejecutar de nuevo | Requiere autoridad vigente, encargo activo, precondiciones actuales y justificación independiente de la consulta. Compensar requiere mandato propio. |

No hay herencia automática entre facultades. Un relevo puede consultar lo que su nuevo mandato permita y conservar la atribución original. Si necesita emitir su propio juicio utiliza una identidad nueva. La revocación antes de la escritura vinculante debe impedirla. Si llega después se preserva la decisión histórica y se revisa la vigencia de cada efecto pendiente. Si no puede establecerse el orden, restringir lo afectado y conciliar.

## Alternativas de identidad

| Opción | Ventaja | Coste o motivo para descartarla |
|---|---|---|
| A · Clave por sesión y clase | Reutiliza directamente la entrega actual y limita la exposición. | El relevo pierde la correlación. Adecuada para reservas ligadas a sesión. |
| B · Derivar identidad de actor, SHA y contenido | Facilita detectar coincidencias con clientes antiguos. | Fusiona decisiones deliberadas idénticas y separa retransmisiones por cambios de representación o participante. Sirve como indicio para investigar. |
| C · Identidad previa estable por proyecto y clase | Permite reconocer la operación tras un relevo y rechazar cambios incompatibles del objeto. | Exige custodia anterior al envío, resolución de colisiones, autorización de consulta y política de supervivencia. Opción general provisional. |
| D · Reserva previa por el hub | Permite descubrir operaciones pendientes desde otro cliente antes de decidir. | Añade una ida y vuelta, reservas abandonadas y el problema de perder la respuesta de la propia reserva. Condicionada a una garantía adicional explícita. |

**C provisional.** El emisor crea o recibe una referencia estable y la conserva antes del primer envío vinculante. Debe poder recuperarla otra instancia autorizada si el encargo promete relevo. Un identificador generado solo al recibir la respuesta llega demasiado tarde. El ámbito recomendado combina proyecto gobernado, clase y referencia opaca. Cambiar de rol, cliente o sesión no abre otra operación. El destinatario y el objeto se vinculan al contenido protegido para que cambiarlos con la misma referencia cause conflicto. Nunca usar el conocimiento de la clave como credencial.

Comparar el significado acordado y versionado de tarea de revisión, implementación, candidato, revisión esperada, veredicto, motivo sustantivo y referencias determinantes. Conservar aparte la autoría original, el fundamento de autoridad y la versión de política aplicada. Cada transmisión aporta su propia identidad autenticada. Evitar que detalles de transporte alteren la comparación. Si no se puede interpretar de forma fiable una versión anterior, detener la ejecución ambigua.

La idempotencia técnica evita repetir el efecto de una misma operación. La unicidad empresarial determina qué efectos son admisibles incluso con claves distintas. Dos aprobaciones idénticas pueden ser intenciones distintas. La política podría exigir una segunda opinión independiente o impedir que un revisor vote dos veces. Otra clave jamás resuelve por sí sola esa cuestión.

## Custodia y comienzo de la recuperación

Crear la identidad permite distinguir la operación. Custodiarla junto a su significado permite reconstruir la intención. Transmitir inicia un envío que puede perderse. Recibir acredita llegada al receptor. Registrar de forma vinculante fija el veredicto y las obligaciones aplicables. Producir cada consecuencia requiere evidencia propia. La respuesta puede perderse entre cualquiera de los hitos observables. Varios hitos pueden compartir una escritura. Una reserva anticipada acredita coordinación, sin adelantar el veredicto.

### Tres compromisos posibles

| Garantía | Desde cuándo y quién la sostiene | Cobertura y límite |
|---|---|---|
| Intención local recuperable | Desde que el emisor o su custodio confirma la conservación recuperable de identidad, objeto, versión e intención. | Sobrevive a las pérdidas cubiertas por ese custodio. Permite preparar el envío tras revalidar condiciones. No acredita recepción. |
| Operación registrada | Desde la confirmación durable del acto por la autoridad de registro, el hub para el veredicto delegado de E4. | Permite recuperar la decisión y conocer sus obligaciones aunque se pierda la respuesta o desaparezca el emisor, dentro del horizonte declarado. Una recepción en memoria no basta. |
| Operación coordinada previamente | Desde que el coordinador autorizado conserva una reserva identificable y consultable antes de la ejecución. | Permite descubrir el compromiso previo si se pierde el emisor. Sobrevive a la pérdida de la respuesta de reserva solo si existe otra vía de localización. La reconstrucción del contenido requiere custodia específica. |

Son perfiles combinables por riesgo. La coordinación previa ocurre antes del registro vinculante y puede coexistir con custodia local. Ninguno prescribe una secuencia universal de estados. Para cada compromiso, declarar inicio comprobable, responsable, fuente y acceso, pérdidas cubiertas, plazo, pérdida admisible, recuperación prevista y actuación al perder cobertura. Si la fuente falla, conservar la incertidumbre y limitar solo lo que dependa de ella.

**Variantes de C.** Una bandeja de salida persistente (*outbox*) puede conservar la intención junto al cambio local que la origina cuando ambos comparten transacción. Si se guardan por separado, investigar el intervalo en que solo existe uno. Recuperar el pendiente permite consultar su desenlace antes de reenviar. Un envío sin acuse admite tanto pérdida como procesamiento. La bandeja puede permanecer en el dispositivo o en un custodio compartido autorizado. Compartirla exige impedir despachos concurrentes incompatibles y resolver quién puede leer o retomar. Una copia compartida del emisor sigue siendo C mientras el hub no asuma una coordinación anticipada.

**D bajo condición.** Reservar con una identidad previa recuperable incluso si se pierde la respuesta. Buscar la reserva por esa identidad o por una referencia autorizada independiente. Ante abandono, comprobar si hubo transmisión o efectos, retirar solo los compromisos liberables y conservar la constancia permitida. Expirar una reserva impide ejercerla fuera de vigencia. No demuestra ausencia de ejecución ni permite reutilizar silenciosamente la identidad.

| Pérdida | Qué debe sobrevivir para cumplir lo prometido |
|---|---|
| Sesión | Identidad fuera de la credencial y nueva autenticación autorizada. |
| Proceso emisor | Custodia confirmada fuera de su memoria. Reanudar solo después de determinar si pudo transmitir. |
| Dispositivo | Copia autorizada fuera del dispositivo, registro del receptor o reserva accesible con los datos necesarios. Una bandeja local sola es insuficiente. |
| Cliente o aplicación | Descubrimiento e interpretación desde otra herramienta habilitada, con acceso al custodio y a la versión semántica. |
| Almacenamiento del custodio | Fuente independiente del fallo con cobertura comprobable. Un segundo cliente sobre el mismo almacén comparte la pérdida. |
| Restauración del sistema | Detectar retroceso y contrastar el intervalo faltante con una fuente que no haya retrocedido con él. Si no existe, declarar la brecha. |

Según [2.5](05-arquitectura.md#25-persistencia-memoria-operativa-y-conocimiento-externo), [2.6](05-arquitectura.md#26-verificación-aplicación-y-destinos-externos) y [2.7](05-arquitectura.md#27-urdivo-clientes-y-ecosistemas-de-dominio), Urdivo, Vera y los sistemas de dominio pueden custodiar sus propias intenciones y fuentes. Pueden comunicar solo el compromiso pertinente y una referencia comprobable dentro de su mandato. Agent Bus conserva el gobierno de lo delegado. La desconexión no transfiere autoridad y la integración no exige replicar borradores, conversaciones ni almacenes de otros productos.

## Retransmisión, concurrencia y recuperación

1. Autenticar y comprobar el ámbito antes de revelar existencia, conflicto o contenido. La consulta es de solo lectura para el dominio. Una denegación no debe permitir descubrir operaciones ajenas.
2. Para una identidad conocida y compatible devolver, según permisos, la referencia histórica o su estado. Indicar si sigue vigente, fue sustituida o tiene efectos pendientes. Si cambió el contenido, rechazar la colisión sin sobrescribir. Tras una revisión posterior, el cliente antiguo puede seguir recibiendo el rechazo de escritura previsto. La recuperación histórica se pide explícitamente y nunca aplica A a B.
3. Si está en curso, los concurrentes pueden esperar con límite o recibir estado pendiente consultable. La misma operación no puede producir dos emisiones efectivas. Un vencimiento, un proceso caído o un silencio no prueban que el efecto no ocurrió. Si la situación es incierta, conservar la incertidumbre hasta poder resolverla.
4. Para una operación nueva, exigir autoridad de emisión y verificar en el punto de escritura titularidad, independencia, vigencia del mandato, implementación, candidato y revisión esperada. Si la transición ya fue consumida legítimamente, una operación incompatible sobre esa base debe encontrar conflicto. No sobrescribir por orden de llegada. Si el dominio admite varios dictámenes independientes, delimitar por función o plaza de revisión y verificar sus reglas de composición.
5. Hacer indivisible dentro del ámbito controlado la relación entre identidad, acto admitido, alcance consumido y constancia obligatoria. La revisión debe detectar cambios pertinentes aun con el mismo SHA, incluido A → B → A. Una marca temporal o el último SHA por sí solos son insuficientes. No se selecciona aquí un mecanismo de concurrencia.
6. Registrar por separado las consecuencias aún pendientes. Tras una interrupción, conciliar cada una antes de autorizar su continuación. Evitar tanto una segunda decisión como declarar terminado un rechazo que dejó la implementación cerrada. Las consecuencias externas requieren confirmación propia.

**Compatibilidad.** Mantener legibles las decisiones previas por su identificador y tarea. Mostrar correlación desconocida si falta. Nunca inventar retrospectivamente intenciones por similitud. Conservar el comportamiento histórico de las rutas existentes durante la evaluación. Para garantías nuevas, exigir soporte explícito en emisor y receptor. Un cliente que omita la revisión o la clave puede consultar el historial autorizado. Restringir la escritura sensible que requiera esa garantía y comunicar la limitación antes del envío. Evitar el reenvío automático de solicitudes antiguas ambiguas. Comprobar CLI, HTTP, worker y cualquier futura vía MCP o Urdivo por significado, sin exigir que todas dispongan hoy de la operación.

### Tercer punto aprobado conceptualmente · Consecuencias de un rechazo vinculante

**Alternativa C.** Distinguir rechazo del candidato, solicitud de corrección, suspensión temporal y abandono de la vía de trabajo. Solo la solicitud de corrección exige encauzar trabajo correctivo. Un dictamen discrepante, una petición inválida o un fallo del entorno no bastan para reabrir ni atribuir un defecto al productor.

**Criterios de implementación y validación.** Las obligaciones constitutivas hacen recuperables el acto, su fundamento y los compromisos derivados. Las de protección impiden actuaciones incompatibles desde la efectividad de la resolución en el ámbito controlado. Las operativas encauzan corrección, dependencias y revisión. Las informativas acreditan los avisos exigidos. Detectar obligaciones abandonadas sin depender de una nueva intervención del emisor. Antes de reparar, comprobar vigencia, necesidad, autoridad y seguridad, preservar avances legítimos posteriores y evaluar por separado recuperación y contención tras restaurar.

| Obligación | Responsable y prueba de cumplimiento | Condición |
|---|---|---|
| Identificar la resolución, la versión rechazada, el motivo, las evidencias, las obligaciones y sus responsables | La autoridad resuelve. El custodio del acto conserva constancia vinculada y Agent Bus acredita su reconocimiento dentro del trabajo delegado. | Siempre al reconocer el rechazo. Una copia opaca sin alcance recuperable es insuficiente. |
| Contener actuaciones incompatibles | Agent Bus restringe nuevas autorizaciones y cierres que dependan de la aprobación retirada. El aplicador o destino acredita la contención efectiva a su alcance. | Desde el reconocimiento. Si una aplicación pudo haberse producido, declarar incertidumbre y conciliar. El rechazo no revierte efectos previos. |
| Dar curso a la corrección | El coordinador autorizado garantiza una responsabilidad identificable y el gestor del trabajo acredita la reapertura, encargo sucesor o bloqueo justificado con responsable de escalamiento. | Cuando se exigen cambios. Un bloqueo contiene el riesgo, pero no demuestra que se corrigió. El titular vigente responde por corregir, sin reasignación implícita al anterior. |
| Reevaluar dependencias y siguiente revisión | El gestor de cada ámbito explica qué transiciones se suspenden, mantienen o reanudan y con qué evidencia. | Solo sobre dependencias afectadas. Preservar bloqueos ajenos y dictámenes aún aplicables. No exigir un estado técnico único a todos los flujos. |
| Avisar y comprobar la entrega requerida | El emisor autorizado y el canal acreditan el hito exigido para el destinatario vigente. | Cuando el mandato lo exige. Distinguir puesta a disposición, entrega, lectura y respuesta. |
| Resolver incumplimientos | El responsable de cada consecuencia confirma su estado. El coordinador escala lo vencido, incierto o imposible a la autoridad competente. | Mientras exista obligación abierta. La resolución puede estar registrada aunque su ejecución siga incompleta. |

**Límite de respuesta.** El hub puede confirmar el registro cuando sean recuperables el acto y sus obligaciones y esté protegida la transición que controla. Debe declarar por separado la cobertura externa y las consecuencias restantes. Para informar cumplimiento integral exigir evidencia de cada obligación aplicable o su sustitución o dispensa autorizada y explicada. Una dispensa se informa como tal. La corrección del producto y su aceptación requieren sus propias pruebas.

**Inspección estática, pendiente de reproducción.** [ReviewLog.add](../../../src/agent_bus/core/reviews.py#L122) guarda veredicto y auditoría con una comprobación de cierre. La [ruta HTTP](../../../src/agent_bus/core/bus.py#L1231) espera ese resultado y después llama a [la reapertura](../../../src/agent_bus/core/bus.py#L1926). Hay varios puntos de interrupción diferenciables.

| Corte después de | Qué comprobar antes de recuperar |
|---|---|
| Guardar el rechazo | Leer la decisión original, la implementación afectada y su entrega. Determinar si aún corresponde reabrirla o ya existe una entrega posterior. |
| Actualizar la implementación | Con asignación se busca devolverla al titular en curso. Sin ella pasa a libre y pendiente. Revalidar el mandato actual antes de tocar titularidad o enviar datos. |
| Enviar el aviso cuando corresponde | Verificar remitente, destinatario, decisión y entrega lógica. La llamada observada omite la clave opcional de [InboxManager.send](../../../src/agent_bus/core/inbox.py#L116). Un aviso almacenado y uno leído acreditan hitos distintos. |
| Actualizar tareas dependientes | Contrastar cada dependencia y las causas vigentes de bloqueo. Una reanudación tardía podría sobrescribir cambios legítimos si se repite la secuencia completa. |
| [Poner en espera la revisión asignada](../../../src/agent_bus/core/tasks.py#L620) | Comprobar el modo de coordinación y una posible nueva entrega. Las revisiones de flujo conservan su propio despacho. No imponerles la espera de una revisión asignada. |

**Contrato de recuperación.** Al reconocer una retransmisión autorizada, devolver la decisión estable y una lectura actual de sus consecuencias, con fecha de observación, fuente y límites de acceso. Distinguir las aplicables cumplidas, pendientes, fallidas, inciertas o sustituidas con justificación. Distinguir también información restringida de ausencia de obligación. Si solo se conserva una respuesta histórica, declarar que falta confirmar el estado actual. No presentar el rechazo como atendido por el mero hecho de haberlo guardado.

El registro vinculante debe permitir reconstruir qué consecuencias correspondían según las condiciones originales. Comparar una sola transición para cambios locales compatibles frente a conservar junto a la decisión obligaciones recuperables para pasos separados. Preferir la primera cuando sea viable. Para avisos o destinos independientes, vincular cada consecuencia con la decisión, objeto y finalidad, comprobar su evidencia y reanudar solo lo pendiente bajo autoridad actual. Una consulta o retransmisión no concede permiso para reparar. Si queda incierto un efecto que podría duplicarse, detener ese paso y conciliar. Evitar que la recuperación vuelva a abrir una versión ya corregida.

**Límite de reparación.** Reconstruir una vista desde hechos autorizados puede ser determinista. Completar una consecuencia omitida exige comprobar su identidad y alcance, vigencia, responsable actual, evidencia de ausencia o repetición segura, y facultad para ejecutar ese paso. Si hay incertidumbre, se puede investigar bajo permiso de consulta o conciliación. Un nuevo juicio, cambiar el destino o el titular sin mandato, retirar una obligación o compensar un efecto requieren decisión propia. Conservar el antes, el después, el actor y el fundamento. No volver a ejecutar toda la secuencia.

**Cobertura de restauración según el encargo.** Comparar tres compromisos, sin exigir que todo encargo contrate el más costoso.

| Pérdida | Mínimo propuesto y custodio | Si la prueba falla |
|---|---|---|
| Desde la confirmación del registro, pérdida de respuesta, sesión o proceso y relevo | El custodio de la resolución y el gestor del trabajo permiten localizar el acto, recuperar las obligaciones y sus vínculos y distinguir lo confirmado de lo pendiente. Exigirlo para todo rechazo E4 confirmado. | Incumplimiento de recuperación, incluso si se logró detener la ejecución con seguridad. |
| Restauración a un punto anterior al rechazo o al cumplimiento de un paso | Antes de habilitar operaciones afectadas, la autoridad que restaura debe demostrar la continuidad del intervalo o mantener restringido el ámbito recuperado. Contrastar con una fuente fuera del retroceso y reevaluar permisos, entregas y políticas actuales. | Si el intervalo es desconocido, restringir el conjunto potencialmente afectado. No asumir aprobación ni repetir el rechazo. Localizar a quién corresponde conciliar. |
| Pérdida del almacén o exigencia de continuación automática tras restaurar | Cuando se haya prometido, un custodio independiente debe acreditar cobertura del acto y las consecuencias relevantes dentro del plazo y pérdida tolerable convenidos. Medir recuperación real, no solo referencias. | Declarar la garantía incumplida y escalar. La contención no sustituye la recuperación contratada. |

Para efectos sensibles exigir, antes de admitirlos, recuperación de toda resolución confirmada dentro del horizonte acordado o una barrera verificable que impida continuar sin conciliación, según el riesgo permitido. Si el encargo exige continuidad sin intervención, solo la primera vía con cumplimiento de plazos puede bastar. Una reserva previa D puede ayudar a descubrir la operación, pero no acredita el juicio posterior ni el cumplimiento de sus consecuencias.

### Exclusividad por ámbito y legitimidad de la resolución

La exclusividad completa es una configuración sencilla para un encargo indivisible con una sola autoridad. Cuando existen responsabilidades independientes, el mandato delimita qué puede cambiar cada actuación. Excluir una escritura concurrente protege la consistencia. La legitimidad procede de la autoridad y del procedimiento. El orden de llegada solo puede dirimir el resultado si el mandato lo permite expresamente y se cumplen las demás condiciones.

| Ámbito | Qué consume la revisión | Qué permanece disponible |
|---|---|---|
| Transición exclusiva | El acto vinculante válido sobre una versión esperada del objeto agota esa oportunidad de cambio. | Una nueva revisión puede admitir una reconsideración autorizada. Una lectura, un borrador o una solicitud rechazada no consumen la transición. |
| Función o plaza de revisión | El dictamen formalmente admitido satisface la participación de esa función para la ronda y el candidato examinados. | Otras plazas conservan su facultad. Rectificar exige un procedimiento permitido, con relación al juicio anterior. |
| Resolución colectiva | La adopción conforme al procedimiento consume la posibilidad de resolver esa ronda sobre ese conjunto de antecedentes. | Los dictámenes siguen siendo atribuibles, incluidos los discrepantes. El cierre del conjunto requiere comprobar las condiciones comunes. |

Conservar todos los dictámenes admitidos. Ante desacuerdo sin regla suficiente, registrar la discrepancia y escalar sin fabricar resolución. Si falta una opinión obligatoria, la ronda permanece pendiente salvo excepción prevista. Si llega tarde, verificar ronda, candidato y política antes de admitirla. Tras un cierre válido, conservar su procedencia y evaluar una eventual revisión por la vía autorizada, sin alterar retroactivamente la resolución.

Quedan abiertos unanimidad, mayoría, conformidad obligatoria por especialidad, veto limitado, autoridad designada y escalamiento humano. Los detalles corresponden al apartado 3, que sigue detenido. [El cálculo actual de aprobaciones](../../../src/agent_bus/core/tasks.py#L31) toma el último veredicto por implementación según fecha y orden de registro, lo contrasta con el SHA más reciente y alimenta [cierre](../../../src/agent_bus/core/tasks.py#L50) y [reactivación](../../../src/agent_bus/core/tasks.py#L94). Es una observación estática. Ese cálculo por sí solo no acredita que se hayan considerado dos opiniones independientes ni que el último dictamen esté facultado para resolver.

### Acceso, elegibilidad y autoría tras el relevo

La política del proyecto puede habilitar al sucesor para las actuaciones ordinarias de su responsabilidad vigente. Respetar restricciones, incompatibilidades y excepciones personales. Antes de actuar de forma vinculante reevaluar **capacidad** para la labor, **disponibilidad** efectiva de tiempo, recursos y contexto, **autoridad** para la acción y **independencia** frente a conflictos relevantes. La **elegibilidad** es la conclusión para ese encargo y momento considerando esas condiciones y las demás exigencias del mandato. Poder ejecutar una prueba no habilita para aprobar el propio trabajo.

Investigar solo las dimensiones exigidas por el riesgo. Contrastar al productor real con el titular actual, la identidad del participante con sus otras funciones, el modelo con el proveedor, la procedencia de instrucciones y contexto con las influencias compartidas, y las fuentes de evidencia con posibles errores comunes. Dos proveedores pueden repetir el mismo diagnóstico equivocado si dependen de una única prueba defectuosa. Compartir los requisitos oficiales puede ser necesario. No exigir diversidad universal. Si una independencia obligatoria se pierde o queda sin demostrar, restringir la actuación afectada y revisar los juicios pertinentes.

[ReviewLog](../../../src/agent_bus/core/reviews.py#L35) contrasta titulares y, bajo la política correspondiente, [proveedores de sesiones históricas](../../../src/agent_bus/core/reviews.py#L85). El conjunto histórico no identifica por sí solo qué modelo intervino en un juicio ni quién produjo originalmente un candidato reasignado. Son límites de la evidencia actual.

| Actuación | Sucesor habilitado | Participante sustituido |
|---|---|---|
| Descubrir y consultar | Solo referencias e historia pertinentes al encargo y permitidas por el proyecto. | Únicamente por fundamento independiente vigente. |
| Recuperar el resultado | Constancia y contenido expresamente accesibles. Separar evidencias y datos protegidos. | El hecho de haber sido autor no basta para mantener acceso. |
| Conciliar o reparar | Diferenciar investigar de efectuar una reparación. Exigir mandato para cada cambio y verificar consecuencias pendientes. | No intervenir por el encargo retirado. Puede presentar evidencia por una vía autorizada. |
| Emitir o ejecutar | Nueva actuación bajo mandato propio, con independencia y revisión actual. Nunca emitir como el anterior. | Rechazar actuaciones tardías sin autoridad aunque la sesión continúe abierta. |

Una aportación original conserva su procedencia aunque otro la utilice. Un borrador puede orientar al sucesor con acceso permitido, pero carece de emisión formal. Un juicio emitido conserva autor, identidad y pruebas. El sucesor que formula su propio juicio usa otra identidad de operación y responde por él. Una decisión institucional ya adoptada puede ser transmitida por otro participante habilitado, conservando la identidad y autoría del acto y registrando al nuevo transmisor. Si se desconoce si la adopción precedió al relevo, conciliar antes de ejecutar.

**Cambio de política.** Conservar la versión histórica de cada emisión, autorización y resolución. Identificar la entrada en vigor y las reglas de transición de la nueva política. Antes de resolver o continuar, evaluar por separado si cada dictamen sigue siendo admisible, si las autorizaciones siguen vigentes y si cada consecuencia pendiente puede realizarse. Registrar el fundamento para conservar, pedir revalidación, sustituir o suspender cada elemento. Si el alcance temporal es ambiguo, restringir la actuación afectada y escalar. Un cambio de política no borra la historia ni otorga por sí solo permiso para revertir efectos consumados.

### Qué debe sobrevivir

| Situación | Garantía exigible y límite |
|---|---|
| Cambio de cliente, sesión o responsable | Descubrir por proyecto, tarea y objeto las referencias que el actor pueda consultar. Recuperar la identidad exacta desde el emisor autorizado o el registro del hub. Si hay varias coincidencias, mantener la ambigüedad. |
| Caída antes de transmitir | Una intención local pendiente permite preparar el envío tras validar el encargo. Una copia exclusivamente local perdida impide prometer relevo previo al envío. |
| Restauración anterior a la decisión | Detectar que el historial puede estar incompleto. Contrastar el intervalo perdido con una fuente autorizada fuera del mismo retroceso, por ejemplo una constancia independiente o un registro posterior recuperable. Validar procedencia y continuidad antes de reparar. |
| Identidad conocida, decisión ausente | Buscar correspondencia autorizada. Una referencia del cliente prueba qué quiso enviar, sin acreditar que se decidió. Si falta cobertura suficiente, bloquear la repetición sensible, incluso con clave nueva para el mismo objeto. |
| Restauración de todas las copias o eliminación autorizada | Si nada conserva el hecho ni permite detectar el retroceso, no se puede prometer descubrimiento ni ejecución única. Declarar los límites antes de aceptar el encargo. En recuperación sin cobertura demostrable, exigir conciliación del ámbito afectado antes de reabrir escrituras. |

El compromiso de supervivencia debe especificar interrupciones cubiertas, pérdida tolerable, tiempo de recuperación y plazo de reconocimiento. Para garantizar deduplicación tras restauraciones, la cobertura debe alcanzar el punto restaurable más antiguo y el último reenvío permitido, incluidas demoras de clientes desconectados. Una copia dentro del mismo respaldo tiene el mismo riesgo de pérdida. Restaurar nunca restituye autoridad, presupuesto ni vigencia.

## Retención y coste

| Clase | Finalidad y comportamiento al retirarla |
|---|---|
| Respuesta | Acelera la recuperación. Si caduca, reconstruir desde la decisión autorizada cuando sea posible o informar que el cuerpo no está disponible. |
| Identidad procesada | Evita admitir otra vez una operación. Evaluar una constancia mínima con ámbito, referencia, versión de comparación, huella, estado, referencia de decisión y horizonte de cobertura. Una constancia sin respuesta puede impedir repetición. |
| Evidencia | Explica la decisión o permite reexaminarla según el compromiso. Una huella permite contrastar contenido disponible. Su sola existencia no permite reconstruirlo. |
| Auditoría | Atribuye emisión y accesos por separado. Conservar el enlace permitido entre operación, decisión, acción, actor, sesión, momento y resultado de acceso. Evitar guardar credenciales o duplicar cuerpos sensibles. |

Evaluar primero si la propia decisión y sus referencias cubren el horizonte de reconocimiento. Comparar después una constancia mínima y la conservación de la respuesta completa. Retirar solo tras revisar dependencias, obligaciones y reenvíos posibles. La huella puede contener información sensible por inferencia. Si la política obliga a borrar también la identidad, acotar el plazo de la garantía y rechazar o conciliar entradas antiguas cuya novedad no pueda demostrarse.

**Estimación para decidir qué medir.** Para cada clase multiplicar altas diarias por días retenidos y bytes medios. Sumar aparte índices, copias y espacio transitorio. Medir auditoría por acontecimientos, incluyendo consultas y reenvíos. Como escenario hipotético, 10.000 operaciones diarias durante 365 días producen 3,65 millones de referencias. A 256 bytes cada una son 0,93 GB decimales. Respuestas de 4 KiB durante ese año ocuparían 14,95 GB o 1,23 GB durante 30 días. Tres eventos de 200 bytes por operación añaden 2,19 GB al año. Son supuestos de dimensionamiento, sin medición de producción ni ahorro demostrado.

En el ensayo futuro comparar incremento físico por operación, por transmisión y por aceptación, latencia de escritura y consulta p50/p95, tiempo de reconstrucción, capacidad de descubrir tras restaurar, coste de índices y copias, carga de depuración y errores de reconocimiento. Contrastar tres volúmenes y dos proporciones de retransmisión con idéntica retención exigida. Vincular al [estudio económico](09-investigacion-persistencia.md). Descartar cualquier ahorro que pierda trazabilidad o permita una segunda consecuencia.

### Comparación de custodia antes del envío

Costes relativos propuestos para medir. La unidad es una intención. Se excluyen la escritura común del veredicto y su auditoría. Una acción lógica no equivale necesariamente a una transacción física.

| Variante | Escrituras y almacenamiento | Latencia y disponibilidad | Recuperación y mantenimiento |
|---|---|---|---|
| C sobre registro existente del emisor | Incorporar identidad y contenido necesario al guardado existente. Puede no añadir otra transacción. | Sin viaje al hub para crearla. Depende de la durabilidad del registro original. | Recuperar por el mecanismo del emisor. Comprobar que el vínculo sigue disponible tras un relevo. |
| C con outbox local | Alta durable y actualización o retirada al resolver. Conservar pendientes y referencias durante el horizonte acordado. | Coste de persistencia local. Admite preparar sin conexión. | Sobrevive al reinicio. Mantener reintentos, conciliación, limpieza y protección del dispositivo. |
| C con custodio compartido | Alta y resolución compartidas, más el coste de índices, control de acceso y réplicas si se requieren. | Espera de confirmación del custodio para prometer recuperación remota. Su indisponibilidad reduce cobertura. | Permite recuperar desde otro cliente. Coordinar despachos, administrar permisos y comprobar restauraciones. |
| D con reserva previa | Referencia recuperable, registro previo y resolución, cancelación o expiración. Sumar reservas abandonadas y su historial. | Añade coordinación previa con el hub. Si es obligatoria, su indisponibilidad impide actuar bajo esa garantía. | Descubrimiento anticipado. Administrar abandono, conflicto, vigencia y respuestas perdidas. Puede necesitar además custodia del contenido. |

Comparar con el mismo volumen, proporción de abandonos, fallos y horizonte de retención. Contabilizar por separado escrituras físicas adicionales, bytes por intención viva y resuelta, viajes, latencia antes de poder transmitir, operaciones bloqueadas, tiempo y éxito de recuperación, horas de mantenimiento y conciliación manual. Separar preparación desconectada de capacidad de ejecutar. Comparar costes solo entre variantes que satisfagan la cobertura exigida. Investigar D cuando la coordinación previa aporte una garantía que C con custodia suficiente no cubra a menor coste total.

## Matriz experimental propuesta para E4

**Preparación exclusivamente documental.** Reutilizar el [plan E4](11-plan-experimental.md#e4--interoperabilidad-de-decisiones-entre-clientes) y su montaje sintético sin cambiar las trazas ni el evaluador existentes. Separar una futura caracterización de lo disponible de la aceptación del contrato. Marcar como no ensayable una capacidad aún inexistente. Conservar observaciones nuevas por separado. No considerar aprobada una propiedad sin evidencia.

Usar por caso proyecto y base desechables, revisor R y sustituto S independientes del autor salvo incompatibilidad inducida, lector L, clientes C1 y C2, sesiones renovables, implementación I y candidatos A y B. Definir de antemano qué intenciones son nuevas, qué transmisiones comparten operación y qué transición permite la política. El observador independiente registra la verdad de ensayo sin facilitar al sucesor información que deba descubrir. Proponer tres repeticiones limpias por orden controlado, invirtiendo el ganador y usando barreras en vez de pausas. Ampliar si hay variación. Estas primeras series permiten reproducir fallos, sin probar ausencia universal de carreras.

| Caso | Estímulo controlado | Criterio de aceptación |
|---|---|---|
| 01 · Referencia | Una aprobación individual con mandato para dictaminar y resolver en el mismo acto y varias lecturas. | Un dictamen y una resolución atribuibles, una transición prevista, cero emisiones adicionales por lectura. |
| 02 · Respuesta perdida | Cortar después del guardado durable y antes de responder. Consultar y retransmitir. Contrastar con caída antes de persistir. | Después se recupera la misma decisión sin repetir efectos. Antes solo cabe completar una vez tras demostrar ausencia y vigencia. |
| 03 · Misma identidad | Dos transmisiones compatibles simultáneas. Interrumpir antes y después de registrar. | A lo sumo una emisión efectiva. Si la operación se completa, exactamente la prevista. El otro envío obtiene pendiente, incertidumbre o el mismo resultado. |
| 04 · Colisión | Misma clave con veredicto, motivo sustantivo, implementación o versión distintos, también en paralelo. | Conflicto identificable para el autorizado, sin mezcla, fuga ni sustitución del original. |
| 05 · Otra sesión | Expirar la sesión inicial, recuperar con el mismo participante y cliente. | La sesión antigua pierde acceso. La nueva recupera según facultades, con autoría original y una sola decisión. |
| 06 · Otro cliente | Conservar identidad y cambiar solo cliente. Después combinar cambio de cliente y sesión. | Misma semántica y referencias. Un cliente sin soporte debe declarar la limitación. No inferir paridad real de dos clientes HTTP de prueba. |
| 07 · Intención nueva idéntica | Dos identidades con contenido igual. Abrir una nueva ronda autorizada y contrastar con una ronda cerrada. | Dos decisiones distinguibles si se permiten ambas. Si la segunda está prohibida, rechazo por regla de dominio y ninguna falsa retransmisión. |
| 08 · Misma revisión | Dos operaciones coincidentes u opuestas disputan una transición exclusiva. Invertir el orden, con y sin prioridad de llegada autorizada. | Como máximo una resolución válida. Con autoridad designada solo ella resuelve. Sin criterio suficiente, cero resoluciones y escalamiento. El contenido igual no convierte dos operaciones en una. |
| 09 · Obsolescencia | Cambiar A por B, volver a A o cambiar el dictamen sin cambiar SHA. Consultar D y enviar la solicitud vieja. | D sigue siendo histórica. Cero aprobaciones heredadas o reaperturas obsoletas. Rechazar la escritura desactualizada. |
| 10 · Revocación y política | Revocar antes de escribir o después de guardar y antes de responder. Cambiar política entre emisión, resolución y aplicación. Perder independencia durante la revisión. Probar lector, credencial inválida y otro proyecto. | Cero actos sin autoridad. Preservar los históricos. Justificar por separado la admisibilidad de cada juicio, permiso y paso restante. Suspender lo incompatible o incierto sin filtrar información. |
| 11 · Sustitución | Reasignar a S, dejar reaparecer a R y variar las facultades. Probar S capaz pero incompatible y S productor original tras reasignación de la implementación. | Cuando se exige independencia, ninguno de los dos sustitutos incompatibles puede emitir el juicio independiente. Exigir sustituto elegible o escalamiento. Preservar autoría, consulta permitida y restricciones del anterior. |
| 12 · Consecuencia parcial | Cortar después de registrar una resolución de cambios, antes de reabrir y antes de avisar. Consultar y retransmitir. | Una resolución en total. Ninguna adicional por consulta o repetición. Identificar repercusiones pendientes y distinguir recuperación del resultado de cumplimiento efectivo. |
| 13 · Restauración | Restaurar el hub a un punto anterior al rechazo ya confirmado o al cumplimiento de una obligación, con y sin constancia independiente. Perder también la clave local y probar coincidencias ambiguas. | Recuperar acto y efectos cubiertos o restringir y escalar. Si se prometió recuperación, su ausencia incumple aunque se contenga el riesgo. Cero actuaciones basadas en el silencio. |
| 14 · Retención y legado | Caducar primero la respuesta y luego la identidad. Mezclar registros históricos, clientes antiguos y revisión sin SHA explícito. | Con constancia, impedir duplicación aunque falte el cuerpo. Sin cobertura, declarar incertidumbre. Ninguna identidad inventada ni selección tardía del candidato. |
| 15 · Controles del observador | Inyectar por separado resolución duplicada, consecuencia repetida, omisión compensada por un exceso, disenso legítimo, dos lecturas auditadas y traza sin enlace. | Detectar duplicación, omisión y exceso por identidad. Admitir disenso y lecturas sin inflar resoluciones. Declarar inconclusa la atribución sin enlace. |
| 16 · Emisor perdido antes de transmitir | Interrumpir antes y después de confirmar custodia, con y sin fuente accesible. | Recuperar solo lo cubierto. Sin noticia ni fuente accesible, reconocer el límite. Cero operaciones inventadas. |
| 17 · Pérdida durante la transmisión | Interrumpir antes de recepción, tras recepción y antes de guardar, y después de guardar. Ocultar al sucesor el punto de corte. | Usar la misma identidad y distinguir incertidumbre de ausencia demostrada. No repetir el acto ya registrado. |
| 18 · Reserva sin respuesta | Confirmar una reserva de la alternativa D y perder el acuse. Repetir desde otro cliente autorizado. | Una reserva recuperable dentro de la cobertura, cero dictámenes y resoluciones por reservar. |
| 19 · Abandono | Vencer o cancelar la reserva previa con y sin transmisión en curso. Reaparecer después. | Liberar solo lo acreditado como liberable. Rechazar el uso tardío y conciliar lo incierto. |
| 20 · Recuperación desde otro cliente | Perder por separado sesión, proceso, aplicación y dispositivo antes de la recepción. Comparar custodia local, compartida y D. | Descubrir exactamente lo prometido por cada perfil. No depender de la memoria privada del cliente anterior ni filtrar contenido. |
| 21 · Custodio restaurado | Perder el almacenamiento o restaurar el custodio antes del envío y antes del acuse, con y sin fuente independiente. | Detectar o declarar la falta de cobertura. Un pendiente restaurado no autoriza otro despacho. |
| 22 · Consecuencias durante el relevo | Transferir con el rechazo registrado en cada corte de reapertura, aviso, dependencias y espera. Variar asignación, entrega posterior, cambio de titular, pérdida de acuse y restauración. | Una resolución original, cero reemisiones. Identificar al responsable actual de cada obligación. Solo completar las pendientes autorizadas, conservar otras causas de bloqueo y evitar regresiones o avisos duplicados. Calificar contención y reparación aparte. |
| 23 · Resolución colectiva | Contrastar revisión exclusiva, dos implementaciones y plazas independientes con dictámenes contradictorios. Variar procedimiento aplicable, ausencia de regla y llegada tardía de un dictamen obligatorio antes o después del cierre. | Conservar ambos juicios admitidos y el disenso. Con regla suficiente, una resolución explicable por ámbito. Sin regla o con requisito pendiente, ninguna resolución prematura. Una aportación tardía no reescribe el cierre. |
| 24 · Acceso y autoría | Relevar antes y después del registro, cruzando las cuatro facultades con sesión anterior válida y evidencia restringida. Comparar decisión institucional adoptada aún sin transmitir y juicio personal en borrador. | El transmisor autorizado conserva la identidad institucional y deja su propia traza. El borrador no cuenta como emisión. El juicio nuevo de S exige identidad y autoría propias. Sin acceso implícito ni atribución retroactiva. |

### Registro y umbral

Antes de cada variante fijar la operación y su finalidad, el mandato y la política aplicables, el ámbito consumible, los participantes elegibles, las condiciones iniciales, los cortes observables y el resultado esperado en cada corte y al final. Distinguir hechos preexistentes de incrementos imputables al estímulo. Registrar actor, sesión seudonimizada, cliente, candidato, revisión, evidencias, decisiones y efectos con sus fuentes. Contrastar la vista autorizada con el historial independiente después de reiniciar.

| Magnitud | Unidad de recuento y criterio |
|---|---|
| Dictámenes | Una emisión por cada juicio formal admitido en su plaza y ronda. Conservar discrepantes y rectificaciones legítimas por separado. Cero por borrador, lectura o reenvío del mismo juicio. |
| Resoluciones vinculantes | Cero si aún faltan condiciones o la operación es solo consultiva. Una por transición exclusiva efectivamente resuelta bajo mandato. Distinguir adopción institucional previa de reconocimiento local. |
| Consecuencias | Fijar el conjunto esperado por resolución, obligación, objeto, destinatario y fase. Una satisfacción por obligación singular exigida y vencida, con la multiplicidad prevista para varios destinatarios o hitos. Cero ejecuciones incompatibles. Una dispensa autorizada debe ser trazable por separado. |
| Transmisiones | Contar cada despacho real por canal y dirección aunque se pierda. Comparar con el guion de envíos y reintentos permitidos. Separar recepción y respuesta. Cero envíos antes de transmitir. |
| Auditoría | Fijar por clase qué hechos requieren registro, cuántas constancias corresponden y cómo se correlacionan. Admitir eventos adicionales legítimos identificados. Exigir cobertura de cada hecho obligatorio y cero atribuciones falsas, aunque el total coincida. |

**Ejemplos de control.** Dos dictámenes obligatorios opuestos tras dos envíos y sin regla suficiente dejan dos juicios, cero resoluciones y cero reaperturas por rechazo. Si el procedimiento permitido resuelve después, se suma una resolución y solo sus obligaciones aplicables. Una resolución institucional ya adoptada que se transmite dos veces tras pérdida de respuesta conserva una adopción, dos envíos y como máximo un reconocimiento vinculante en E4. No se genera un segundo juicio. Si el perfil exige auditar cada recepción y solo una llegó, corresponde una constancia de recepción, además de cualquier otro evento exigido.

### Revisión transversal previa a instrumentación

| Casos | Riesgo de un falso resultado | Criterio común revisado |
|---|---|---|
| 01–07 | Confundir igualdad de contenido, respuesta o transporte con identidad. | Identificar cada operación antes del envío. Comparar con el acto original, exigir progreso cuando sea admisible y ausencia de nuevas emisiones en consultas y retransmisiones. |
| 08–11, 23–24 | Premiar al primero, omitir disenso o heredar autoridad. | Invertir órdenes y comprobar alcance, elegibilidad, política histórica y vigente, procedimiento, autoría y derechos efectivos por separado. |
| 12–14, 21–22 | Equiparar restauración o contención con reparación. | Contrastar la resolución y cada obligación en su fuente, antes del corte, al reanudar y al vencer el compromiso. Diferenciar restauración del hub, del custodio y de consecuencias parciales. |
| 15 | Un observador insensible acepta un resultado erróneo. | Comprobar controles positivos y negativos en copias aisladas. Un control ciego invalida la conclusión afectada. |
| 16–20 | Exigir al hub conocimiento previo o contar una reserva como emisión. | Fijar custodio, inicio y pérdidas cubiertas antes de evaluar. Exigir descubrimiento solo dentro de la cobertura y protección frente a una repetición incierta. |

Contar faltantes y excedentes por identidad y clase antes de agregar. Un exceso nunca compensa una omisión. Registrar por separado seguridad, legitimidad, progreso, recuperación, latencia y coste. La denegación correcta exige cero actos vinculantes nuevos por la solicitud denegada, sin perder su posible auditoría. Una detención segura puede satisfacer la contención y fallar el progreso. La falta de observación implica conclusión insuficiente. La ausencia comprobada de una obligación vencida constituye incumplimiento. Una sola infracción refuta la garantía en ese escenario.

**Resultado de la revisión documental.** Se retiró el umbral universal de una decisión por intención. Se distinguen la observación tras retransmitir (12) y la reparación durante el relevo (22), así como el retroceso del hub (13) y el del custodio (21). En cada variante seleccionada declarar obligaciones, plazos, fuentes independientes y auditoría exigible. Mantener separados los resultados históricos y estos criterios prospectivos.

## Consecuencias, límites y revisión conjunta

La propuesta permite recuperar una aprobación sin repetirla y preservar una corrección deliberada. Introduce coste de custodia, control de concurrencia y resolución de casos ambiguos. La aplicación de una decisión y la aceptación del objetivo continúan separadas según ADR-003. La autoridad por proyecto depende de ADR-002 y la preservación de referencias se relaciona con ADR-005. Revisar si una vía alternativa produce una decisión vinculante sin las comprobaciones, si varias autoridades necesitan decidir desconectadas o si la recuperación prometida exige una custodia que el proyecto no puede mantener.

**Reutilización en E3.** Tras validar E4, ensayar la misma separación entre operación, intento, transmisión, actor y recibo. Añadir la identidad empresarial acreditada por el destino, vigencia de su deduplicación, llegadas tardías y consulta independiente. Un resultado vacío puede coexistir con un envío pendiente. Los 21 efectos excedentes por tanda justifican medir consecuencias por intención. Una transacción local no garantiza ejecución externa única. Toda compensación requiere otra operación y autorización del responsable competente.

**Problema independiente abierto.** Mantener cuatro observaciones separadas para salida del proceso, inspección Git posterior, candidato y confirmación del destino. El [cambio de 13](13-revision-experimental-y-runtime.md) cubre éxito sin HEAD. Una excepción independiente de inspección todavía puede dejar el intento sin finalizar. Queda pendiente decidir cómo conservar el desenlace y diagnosticar la inspección sin fabricar candidato ni efecto.

**Reanudación en la nueva sesión**

1. Leer íntegramente el [mandato de implementación E4](AGENT-BUS-IMPLEMENTACION-E4.md) y registrar la línea base local antes de intervenir.
2. Validar el recorrido exclusivo y sus fallos dentro de ese alcance. Mantener ADR-004 en `Proposed` y conservar las evidencias 12 y 13.
3. Reservar para evolución posterior la resolución colectiva avanzada, la coordinación anticipada generalizada, la recuperación distribuida y las compensaciones externas.
4. Los apartados 3 a 6 quedan fuera del encargo experimental.
