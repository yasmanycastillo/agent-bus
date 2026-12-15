# Agent Bus · Decisiones para la revisión arquitectónica

**Control 5 · 15 de diciembre de 2026 · Aprobación conceptual parcial.** El operador acordó [1.1, coordinación híbrida](05-arquitectura.md#11-coordinación-híbrida-bajo-autoridad-humana), [1.2, tres unidades de trabajo y 16 invariantes](05-arquitectura.md#12-unidades-de-trabajo-y-continuidad-del-objetivo) y las nueve subdecisiones de [1.3, memoria operativa y continuidad](05-arquitectura.md#13-reemplazabilidad-de-los-participantes). También aprobó [2.1, control del trabajo con ejecución opcional](05-arquitectura.md#responsabilidades-y-dependencias). Queda acordada [2.2, coordinación contextual y autoridad híbrida](05-arquitectura.md#22-agente-coordinador-y-autoridad-delegada). También se acordó [2.3, interoperabilidad semántica](05-arquitectura.md#23-agente-harness-y-runtime). En [2.4.1](05-arquitectura.md#241-naturaleza-del-workspace) se acordó el workspace opcional con aislamiento, integridad, preservación y recuperación según el encargo. Queda acordada [2.4.2, identidad y relaciones del workspace](05-arquitectura.md#242-identidad-pertenencia-y-relaciones-del-workspace). Se acordó [2.4.3, aislamiento proporcional al ámbito de interferencia](05-arquitectura.md#243-aislamiento-compartición-y-concurrencia). En [2.4.4](05-arquitectura.md#244-preservación-material-y-coherencia-con-la-memoria-operativa) se acordó evaluar la suficiencia de la recuperación por actuación. Se consolidó [2.4.5, equivalencia por propósito](05-arquitectura.md#245-transferencia-portabilidad-y-equivalencia-por-propósito) por aplicación de estos principios. Se aprobó [2.4.6, evidencia por afirmación y comprobación del conjunto](05-arquitectura.md#246-resultados-candidatos-versiones-y-evidencia). Se aprobó [2.4.7, retención por compromisos y reutilización autorizada](05-arquitectura.md#247-economía-del-almacenamiento-ciclo-de-vida-y-retención). Con [2.4.8, prevención y conciliación de efectos externos](05-arquitectura.md#248-efectos-externos-restauración-y-compensación) queda cerrada conceptualmente la frontera 2.4. Se aprobó [2.5, custodia proporcional y autonomía editorial](05-arquitectura.md#25-persistencia-memoria-operativa-y-conocimiento-externo). Queda acordada [2.6, imposición cercana al efecto](05-arquitectura.md#26-verificación-aplicación-y-destinos-externos). Se aprobó definitivamente [2.7, reconocimiento de decisiones externas](05-arquitectura.md#27-urdivo-clientes-y-ecosistemas-de-dominio). Queda cerrado el punto 2. Los [hallazgos y asuntos para ADR](08-decisiones.md#alcance-de-la-aprobación-del-operador) separan las observaciones del código de las garantías por demostrar. Los cuatro ADR propuestos siguen pendientes. La autorización posterior cubrió solo los experimentos de caracterización y aceptación.

**Para qué existe.** Un operador debería poder encargar un resultado, cambiar de ejecutor y seguir sabiendo quién puede actuar, qué se hizo y con qué evidencia puede aceptarlo. La prueba decisiva llega cuando el primer agente desaparece o su entrega es rechazada.

**Conclusión.** Conservar el hub por proyecto. Antes de añadir otro servicio, resolver si una corrección produjo trabajo nuevo y si el resultado que se va a aplicar es precisamente el autorizado. La oportunidad está en poder confiar en el relevo entre participantes distintos. El beneficio en tiempo y coste todavía necesita medición.

## El hallazgo que cambia la prioridad

En dos pruebas aisladas del flujo `feature-development`, el revisor pidió cambios y la implementación volvió a la cola libre. Se configuró el siguiente comando para fallar. Al avanzar, la tarea volvió a `done` con **un solo intento, el anterior**, y el mismo SHA registrado. En una instancia nueva el comando falló como se esperaba. [Pasos, alcance y control negativo](01-estado.md#reproducción-del-primer-caso--15-de-diciembre-de-2026).

Esto demuestra que el flujo con comando externo puede dar por terminada una corrección sin una ejecución nueva. No se intentó publicar. La conclusión sobre la integración Git requiere comprobar sus propios controles. La [prueba de revisión](../../../tests/integration/test_review_verdict.py#L63) prepara el intento inicial con una clave abreviada y [el candidato posterior](../../../tests/integration/test_review_verdict.py#L128) mediante SQL. Por ello no reproduce la colisión de claves del flujo completo, aunque comprueba la reapertura y el despacho.

La pregunta de diseño es sencilla. **Si se perdió la respuesta, ¿cómo recupero el resultado sin repetir la acción? Si el revisor exige un cambio, ¿cómo demuestro que hubo otra ejecución?** Conservar la tarea sirve en ambos casos. La operación y el intento deben permitir distinguirlos.

## Decisiones que se someten al operador

| Decisión | Recomendación | Qué permitiría rechazarla o revisarla |
|---|---|---|
| ADR-002 · Autoridad | Un registro operativo por proyecto. Planificador, MCP, consola, Urdivo y proveedores pueden cambiar. El destino confirma sus efectos. | Evidencia de que el trabajo desconectado exige escrituras concurrentes en dos autoridades o que el hub no se puede recuperar a tiempo. |
| ADR-003 · Aceptación | Separar cierre, revisión, prueba, política, autorización y efecto. Empezar por el permiso de aplicar una versión concreta a una rama compartida protegida. Mantener sencillo el trabajo de bajo riesgo. | Que el control añada esperas sin impedir una aplicación indebida o que el destino ofrezca una vía sin protección equivalente. |
| ADR-004 · Continuidad | Reutilizar el intento ante una retransmisión, exigir otro ante una corrección y conciliar antes de repetir una escritura incierta. **Primera prioridad técnica propuesta.** | Un destino sin forma de identificar el efecto obliga a limitar la automatización y escalar al operador. |
| ADR-005 · Conocimiento | Preservar evidencia y referencias con versión. Dejar edición, promoción y retirada al responsable de la fuente. Mantener Ops Brain como referencia externa. | Casos repetidos de pérdida de contexto entre máquinas que una referencia autorizada no resuelva. |

Las cuatro decisiones figuran como **Proposed** en [las fichas completas](08-decisiones.md). Queda por decidir qué acciones admitirían delegación anticipada, cuáles exigirían confirmación humana expresa y quién podría autorizar una excepción. Para el primer ensayo proponemos que solo el operador autorice aplicar al destino protegido de laboratorio. Rechazar o aplazar una decisión no obliga a aceptar las demás.

### Qué haríamos con el producto

| Acción | Fundamento |
|---|---|
| **Conservar** | Tarea y responsable, bandeja durable, sesiones por proyecto, reservas, intentos, artefactos y revisión por versión. Ya permiten reconstruir parte sustancial del trabajo. |
| **Corregir** | La reutilización tras rechazo está reproducida. Revisar también las diferencias de elegibilidad entre asignación y reclamación y la visibilidad de una publicación pendiente de conciliación. Estas últimas requieren pruebas específicas. |
| **Incorporar** | Criterios explícitos de relevo, comprobación de autoridad al actuar y atribución de evidencia y consumo por intento. Empezar con un destino protegido. |
| **Eliminar o simplificar** | Retirar ambigüedades entre entregar y transferir, avisar y autorizar, cerrar y verificar. Consolidar las guías que aún describen en futuro funciones presentes. Evitar nuevos estados globales para cada combinación. |
| **Posponer** | Sincronización con Ops Brain, coordinación distribuida con varios servidores, motor general de permisos, memoria semántica central y optimización de proveedores por coste. Falta una necesidad medida que justifique su mantenimiento. |
| **Investigar** | Probar qué sucede tras pérdida de respuesta o de autoridad, medir independencia del verificador y validar un relevo sin Git. Establecer en qué casos un solo agente sigue siendo preferible. |

## Cómo tomar la siguiente decisión

**Revisar los [resultados de la primera tanda](12-resultados-experimentales.md) con el operador.** El [plan aprobado](11-plan-experimental.md) produjo [111 trazas](12-evidencia.json) en 37 condiciones. Las brechas se evaluaron sin cambiar el producto. Las correcciones y los apartados 3 a 6 siguen pendientes de decisión.

Fuera de esta primera tanda quedan [publicación y cierre](07-validacion.md#publicación-condicionada-y-cierre-administrativo), la [reproducción del fallo de preparación del integrador](08-decisiones.md#prioridad-de-verificación-en-el-integrador), los [cinco casos de revalidación](07-validacion.md#verificación-de-candidatos-compuestos) y el [estudio de coste por aceptación](09-investigacion-persistencia.md#coste-de-conservar-una-aceptación). Reservar la discusión para diferencias sustanciales de garantías, autoridad o coste. Para el punto 3 queda el [contraste con Mandato](08-decisiones.md#mandato-y-gobernanza-del-trabajo).

El [experimento de contexto](07-validacion.md#experimento-de-continuidad-contextual) cruza tres estrategias, dos identidades y dos interrupciones. Son 12 combinaciones por bloque, con series de caché separadas y repeticiones por calibrar. Mantiene las [cinco prioridades de continuidad](08-decisiones.md#prioridades-de-continuidad). Es independiente del piloto de equipos. No se ha ejecutado.

El [piloto propuesto](07-validacion.md#piloto-mínimo-emparejado) compara un agente sin bus, un equipo sin bus y el mismo equipo con bus. Son seis bloques y 18 ejecuciones previstas. La medida principal es tiempo humano por resultado comparable, con calidad, permisos y recuperación como condiciones. Un fallo temprano no se contabiliza como ahorro. El escenario fiscal de Odoo se especifica por separado con datos sintéticos. **No se ejecutaron el piloto ni intervenciones en un cliente.**

La [investigación futura de persistencia y recuperación económica](09-investigacion-persistencia.md) parte de la infraestructura disponible. Registra hipótesis y criterios para justificar o descartar una capa propia. No selecciona tecnologías.

## Guía de lectura por punto de control

| Control | Documentos y evidencia |
|---|---|
| 1 · Comprensión | [01 · Estado actual](01-estado.md). Diagrama del sistema, tres recorridos, 35 capacidades, estados de verificación, reproducción local y tres hipótesis abiertas. |
| 2 · Comparación | [02 · Ops Brain](02-ops-brain.md), [03 · Manuscrito](03-manuscrito.md) y [04 · Contraste](04-contraste.md). Nueve pilares, observaciones críticas, memoria, aprendizaje, cachés y economía. |
| 3 · Arquitectura | [05 · Propuesta](05-arquitectura.md), [06 · Garantías](06-garantias.md), [08 · Decisiones](08-decisiones.md) y [10 · Convergencia con Urdivo](10-urdivo.md). Dos diagramas de diseño, 30 conceptos, 16 invariantes de trabajo, 14 fichas de garantías y cuatro ADR propuestos. |
| 4 · Evolución | [07 · Validación](07-validacion.md) y [08 · Orden de trabajo](08-decisiones.md). Once escenarios, 16 métricas generales, experimento de contexto, uso interno, recuperación manual, fases 0 a 6, cambios documentales y 28 respuestas. |
| 5 · Revisión humana | [11 · Plan aprobado](11-plan-experimental.md) y [12 · Resultados](12-resultados-experimentales.md). Pendiente la decisión sobre prioridades. |

## Inventario y alcance de las afirmaciones

| Fuente | Versión examinada y alcance | Límite |
|---|---|---|
| [Agent Bus](https://github.com/yasmanycastillo/agent-bus/tree/12f3316d394232157569de862d05413b34393045) | `main` en `12f3316d394232157569de862d05413b34393045`, 16 de octubre de 2026. Coincidía con la referencia local `origin/main`. Paquete `agent-bus-coord` 0.3.1, MIT, `v0.3.1-42-g12f3316`. 272 archivos versionados, 106 en fuentes, 123 en pruebas y 19 en documentación bajo `docs`. | La etiqueta publicada no representa todos los cambios analizados. Al inicio no había diferencias versionadas ni cambios preparados. Solo el mandato estaba sin seguimiento. Los borradores se mantienen separados. |
| [Urdivo](10-urdivo.md) | Copia local `13e4f60`, rama `codex/docker-runtime-readiness`. Inspección de código, documentos y pruebas existentes. | Dos cambios documentales previos en el árbol local. Sin ejecución ni integración entre productos. |
| [Ops Brain](https://github.com/TheK3nsai/ops-brain/tree/1a976591dadac354e7402fca17f845440fb400c6) | Copia local limpia en `1a976591dadac354e7402fca17f845440fb400c6`, `v8.3.1-4-g1a97659`, MIT o Apache-2.0. 148 archivos versionados. | La etiqueta 8.3.1 precede a cambios de seguridad y deduplicación. Se analizó la copia facilitada. No se incorporó código ni se instaló el servicio. |
| Manuscrito de Jesús Rafael Sánchez | `manuscript-es-v1.2.pdf`, 27 de noviembre de 2026. 38 páginas, 12 figuras, 18 tablas y 76 entradas bibliográficas. SHA-256 `69333af3a6ca53631c79529c7c234e89d2b68395322b8d5c1f7178e1128164cd`. | Lectura completa y contraste selectivo de fuentes primarias. El PDF termina en la bibliografía. No se dispuso de los datos crudos para reproducir toda la auditoría. No se deduce ahorro causal. |
| Mandato y dos capturas del operador | `AGENT-BUS-PROMPT-MAESTRO.md`, 1.199 líneas, SHA-256 `6443ee4ae46ecafc5fa7108d5e96693979744cfc0187f128cd9465e0e93171c6`. La primera imagen propone actores y límites. La segunda enumera nueve pilares. | Se tratan como intención y preguntas de diseño. Las garantías actuales se contrastaron por mecanismo. No se copiaron referencias de terceros al repositorio. |

**Método.** Inventario, grafo de símbolos y llamadas, comprobación de cobertura por ruta, lectura de código y pruebas, esquemas y documentación, historial y reproducción dirigida. La primera comprobación completa de Agent Bus abarcó los 272 archivos y el mandato. Diez rutas requerían atención por cobertura o frescura. En la página estática el índice señaló las líneas 1–2065. Se contrastaron directamente sus afirmaciones y la configuración pertinente. Los archivos de React y HTM de terceros quedaron fuera de la auditoría interna. En Ops Brain se revisaron directamente los componentes omitidos por el índice según [el alcance documentado](02-ops-brain.md). Una búsqueda sin incidencias en el índice no prueba exhaustividad.

**Pruebas ejecutadas.** En Linux y Python 3.12.7 pasaron 1.555 pruebas de Agent Bus, con una omitida por falta de configuración de inferencia real y ocho advertencias de obsolescencia. La reproducción autenticada del rechazo usó bases efímeras y comandos locales, aparte de esa cifra. En Ops Brain pasaron 154 pruebas de biblioteca. Quedaron pendientes las integraciones con PostgreSQL y pgvector. La instalación local de PostgreSQL 16 carecía de la extensión y Docker no estaba disponible. No se verificaron facturación real, ejecución con proveedores comerciales, aislamiento entre máquinas ni rendimiento en producción.

### Decisiones anteriores que explican el sistema actual

La consulta de GitHub devolvió 29 solicitudes de incorporación y ningún resultado independiente para `is:issue` en el repositorio consultado. El resultado depende de la visibilidad de la cuenta. Se contrastaron los cambios pertinentes con el historial de la rama local. Una descripción de PR expresa la motivación del cambio y requiere contraste con el código vigente.

| Hito | Lectura para esta revisión |
|---|---|
| [#1](https://github.com/yasmanycastillo/agent-bus/pull/1) `40d4606` y [ADR-001](../../adr/001-pluggable-planning-and-runtime.md) | Separar planificación, ejecución y espacio de trabajo ya era una decisión explícita. Algunas secciones describen una fase anterior al compilador actual. |
| [#3](https://github.com/yasmanycastillo/agent-bus/pull/3) `8caf1dc`, [#4](https://github.com/yasmanycastillo/agent-bus/pull/4) `4ab4eec` y [#8](https://github.com/yasmanycastillo/agent-bus/pull/8) `a2cb2c3` | Asignación por coordinador, coherencia de revisión y endurecimiento de transacciones, autenticación e integración. Conviene revisar el alcance por ruta. |
| [#21](https://github.com/yasmanycastillo/agent-bus/pull/21) `63ee8c7`, [#23](https://github.com/yasmanycastillo/agent-bus/pull/23) `004414c` y [#24](https://github.com/yasmanycastillo/agent-bus/pull/24) `5a80e4d` | Se abordaron esperas y abandono, captura de consumo, protección de pruebas y diversidad opcional del revisor. El último recupera el trabajo de [#22](https://github.com/yasmanycastillo/agent-bus/pull/22). |
| [#25](https://github.com/yasmanycastillo/agent-bus/pull/25) `5221768` y [#26](https://github.com/yasmanycastillo/agent-bus/pull/26) `860263b` | La integración considera reservas ajenas. Los mensajes se presentan como datos no confiables. El detector de estancamiento informa sin demostrar que el proceso detenido carezca de efectos pendientes. |
| [#27](https://github.com/yasmanycastillo/agent-bus/pull/27) `09d8aa7`, [#28](https://github.com/yasmanycastillo/agent-bus/pull/28) `e69277f` y [#29](https://github.com/yasmanycastillo/agent-bus/pull/29) `12f3316` | Se retiraron módulos sin uso, se mejoró la recuperación de credenciales y se añadieron orientaciones de rol. Una instrucción de rol sigue requiriendo controles técnicos para tener fuerza ejecutiva. |

**Estado de la entrega.** Solo documentación de investigación. No se han modificado implementación, esquemas, contratos públicos ni instrucciones canónicas. Las conclusiones dependen de las versiones indicadas. Si cambia el código, repetir primero la reproducción y las comprobaciones que sustentan la decisión afectada.
