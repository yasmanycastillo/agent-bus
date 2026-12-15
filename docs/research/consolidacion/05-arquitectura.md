# Agent Bus · Fundamentos y continuidad del trabajo

**Revisión del operador · 15 de diciembre de 2026.** El operador aprobó las decisiones conceptuales 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4.1 y 2.4.2 con las precisiones recogidas aquí. El resto del documento desarrolla propuestas. La aprobación conceptual no autoriza implementación ni adopta los [ADR pendientes](08-decisiones.md). Para comprobar el comportamiento actual véanse el [inventario](01-estado.md) y las [garantías por ruta](06-garantias.md).

## 1.1 Coordinación híbrida bajo autoridad humana

**Acordada.** Agent Bus es un plano de control independiente del proveedor. Permite delegar objetivos a participantes independientes, conservar la autoridad humana y determinar qué ocurrió y qué se puede aceptar. Una persona, un procedimiento determinista y un agente inteligente pueden coordinar, alternarse o colaborar durante un mismo objetivo.

La coordinación básica debe funcionar sin inferencia. Ningún agente es imprescindible para la validez del estado. El coordinador propone y dirige dentro de su delegación. El sistema comprueba las restricciones exigibles. El operador conserva la facultad de intervenir, sustituir y revocar. Cambiar de coordinador debe preservar el trabajo y su historial.

Este modelo permite tratar la ambigüedad con inteligencia opcional y las restricciones explícitas con reglas comprobables. Limitarse a transmitir mensajes dejaría al operador la reconstrucción del contexto. Hacer obligatorio un modelo central condicionaría la continuidad a su disponibilidad. La ubicación física del estado y los controles concretos quedan para decisiones independientes.

## 1.2 Unidades de trabajo y continuidad del objetivo

**Acordada.** Hay tres unidades fundamentales, cada una responde a una pregunta distinta.

| Nivel | Unidad | Pregunta y límite de identidad |
|---|---|---|
| Estratégico | **Objective** | ¿Qué resultado con valor queremos conseguir y bajo qué criterios lo aceptaremos? Su identidad puede sobrevivir a revisiones justificadas. |
| Operativo | **Task** | ¿Qué trabajo con propósito identificable se delega? Puede existir de forma independiente y sobrevivir a cambios de plan y de responsable. |
| Ejecución | **Attempt** | ¿Qué ejecución concreta se realizó, por quién, con qué condiciones, consumo y salidas? Un nuevo intento conserva la historia de los anteriores. |

**Plan** es la estrategia revisable y versionada. **Assignment** identifica una responsabilidad temporal. **Result** representa lo producido o descubierto. **Operation** identifica la intención concreta de actuar y su alcance. **Effect** representa el cambio observado en el destino. Una retransmisión vuelve a enviar la misma operación y puede tener una traza técnica distinta. Un intento puede realizar varias operaciones y una operación puede abarcar varios intentos o producir efectos parciales.

### Cómo decidir qué cambia

| Situación | Tratamiento acordado |
|---|---|
| Cambia el método o el orden | Revisar el plan. Mantener el objetivo y los requisitos que sigan vigentes. |
| Cambia lo exigido para aceptar | Revisar los requisitos, indicar quién autorizó el cambio y reevaluar las pruebas afectadas. Conservar qué versión se había aceptado. |
| Se amplía el alcance | Comprobar continuidad del propósito y resultado esperado, criterios, recursos y autoridad. Pedir autorización adicional cuando se exceda lo delegado. |
| Surge una finalidad o un resultado con valor independiente | Considerar otro objetivo relacionado, con aceptación propia. Elevar los casos ambiguos a quien tenga autoridad para decidir. |

La identidad se conserva cuando hay continuidad sustancial entre propósito original y resultado esperado. La falta de permiso obliga a detener o elevar la acción. Por sí sola no crea otro objetivo. Distinguir la revisión de requisitos, la revisión del plan y la versión técnica del contrato.

**Cuatro relaciones distintas.** La pertenencia indica el objetivo principal, si lo hay. La autoridad determina quién decide. La contribución indica qué otros objetivos aprovechan el trabajo. La atribución económica determina qué coste corresponde a cada uno. Ninguna de estas relaciones establece automáticamente las demás.

### Dieciséis invariantes del trabajo delegado

Estas son las condiciones de diseño acordadas para 1.2. Las [14 fichas de garantías](06-garantias.md) evalúan por separado mecanismos transversales existentes y pendientes. No se suman como si fueran controles ya implementados.

1. Toda tarea expresa un propósito comprensible y una condición de finalización proporcional al trabajo. El título puede bastar para una tarea sencilla.
2. Una tarea admite cero o un objetivo principal y puede contribuir a varios. Antes de cancelar un objetivo se evalúa el impacto sobre tareas y resultados compartidos. La cancelación no se propaga automáticamente ni concede autoridad para continuar.
3. Incorporar una tarea a un objetivo conserva su identidad, historial, consumo, resultados y evidencias. La vinculación no redistribuye retroactivamente costes ni permisos.
4. Transferir responsabilidad exige autorización. Se conserva la tarea y queda constancia del titular anterior, el nuevo y el motivo.
5. Cambiar la estrategia conserva la identidad del objetivo mientras se mantenga la continuidad sustancial de su propósito y del resultado esperado.
6. Revisar requisitos o alcance exige procedencia, autoridad suficiente y evaluación del impacto sobre los criterios vigentes. Las dudas de identidad se elevan a la autoridad correspondiente.
7. Cada objetivo tiene criterios de aceptación propios. Cerrar todas sus tareas no demuestra cumplimiento. Se puede aceptar con trabajo previsto descartado si los criterios se satisfacen y se justifica el descarte.
8. Cada ejecución nueva se distingue de las anteriores. Se conservan también los intentos fallidos, sus costes y las salidas útiles que hayan producido.
9. Retransmitir una operación conserva su identidad lógica. Una corrección que exige trabajo nuevo debe distinguirse de la retransmisión.
10. Se concilian los efectos inciertos antes de repetir una operación potencialmente perjudicial. Si se desconoce el efecto, se detiene esa operación y se escala.
11. Reutilizar un resultado exige comprobar procedencia, vigencia, compatibilidad del contexto, permisos y evidencia suficiente para la afirmación que se pretende utilizar.
12. La reutilización no transfiere autorizaciones ni aceptación a otro contexto. Cada consumidor evalúa la aplicabilidad a sus propios criterios.
13. Replanificar conserva las decisiones anteriores, sus motivos y la relación con el trabajo descartado, conservado o reutilizado.
14. Replanificar respeta la autoridad y el presupuesto restantes. Cambiar de plan o de agente no reinicia los límites.
15. Cada consumo se cuenta una vez, con fuente, precisión y datos faltantes visibles. El coste acumulado incluye coordinación, planificación, replanificación, ejecución, fallos, revisión y verificación.
16. La separación conceptual es independiente de la representación técnica. Antes de crear una entidad, tabla, servicio o abstracción independiente se debe justificar la necesidad y evaluar si bastan mecanismos existentes.

### Resultado, evidencia y coste

Un **Result** puede ser un diagnóstico, un valor calculado, una conclusión negativa o una versión de código. Puede proceder de un intento fallido. Un artefacto representa contenido y la evidencia respalda una afirmación. Una sola representación puede cumplir varias funciones mediante referencias. La representación técnica de Result queda abierta.

Por ejemplo, un diagnóstico afirma que un redondeo causó una diferencia. **Existencia** significa que se registró esa conclusión. **Veracidad** pregunta si la causa es real. **Verificación** documenta cómo se contrastó y qué se observó. **Aceptación** identifica qué autoridad lo consideró suficiente para un criterio. **Aplicabilidad** depende de si otra versión, configuración o conjunto de datos mantiene las condiciones relevantes. La confianza se evalúa por afirmación, evidencia y contexto. Registrar o aceptar un diagnóstico no garantiza que sea verdadero.

Para un objetivo, acumular los costes atribuibles hasta su aceptación e indicar qué parte se desconoce. Para comparar estrategias, dividir el gasto de todos los objetivos iniciados de una misma cohorte, incluidos abandonos y fallos, entre los aceptados. Sin aceptaciones el cociente queda indefinido. En trabajo compartido se conserva el cargo original una vez y se explicita su reparto o su parte sin atribuir. Separar tiempo humano, gasto estimado, gasto observado y ahorro hipotético.

### Objetivos relacionados y descomposición

**Posibilidad reconocida en el modelo.** Conviene poder relacionar objetivos y eventualmente descomponer uno cuando un resultado parcial tenga valor y criterios de aceptación propios. Por ejemplo, certificar una migración de datos puede tener utilidad independiente dentro de la adopción de una nueva versión. Si solo se distribuye ejecución, bastan tareas.

**Límite recomendado.** Conservar por ahora el motivo de la relación y qué resultado aporta. La aceptación de cada parte no demuestra por sí sola la del conjunto. Quedan abiertas la representación del vínculo, la jerarquía recursiva y cualquier regla de propagación de estado, cancelación, autoridad o coste. No se presupone que todos los proyectos necesiten un árbol.

## 1.3 Reemplazabilidad de los participantes

**Aprobada en el plano conceptual por el operador el 15 de diciembre de 2026.** Los nueve acuerdos siguientes fijan las condiciones que debe satisfacer el diseño. El [contraste con la implementación y los ADR pendientes](08-decisiones.md#prioridades-de-continuidad) delimita lo que hoy puede comprobarse.

### Para el futuro manifiesto de Agent Bus

> **La memoria operativa pertenece al trabajo. La inteligencia que la interpreta es sustituible. El contexto debe poder preservarse, compactarse, verificarse y recuperarse al menor coste razonable.**

> **Un agente debería poder abandonar una sesión sin abandonar el trabajo. Otro debería poder continuarlo sin tener que reconstruir la historia completa que lo hizo posible.**

Olvidar en el contexto activo significa poder retirar información innecesaria y seguir localizando aquello que da sentido al trabajo. El borrado de originales se rige por la retención autorizada. Si una fuente imprescindible deja de estar disponible, el relevo debe conocer la pérdida y sus consecuencias.

### Nueve acuerdos de diseño

| Decisión | Alcance aprobado |
|---|---|
| **1.3.1 · Sustitución condicionada** | Comprobar la capacidad para la próxima responsabilidad, el acceso a sus fuentes, la independencia exigida, los permisos y los medios de ejecución. Cuando el riesgo lo requiera, limitar la elección a participantes previamente validados. |
| **1.3.2 · Memoria del trabajo** | El trabajo conserva hechos, decisiones, resultados y aportaciones originales más allá de la conversación, modelo o proveedor. Cada dato tiene una autoridad identificable. |
| **1.3.3 · Memoria híbrida** | Markdown puede representar contexto regenerable y conservar aportaciones semánticas originales. Distinguir el origen de cada parte, su versión y las condiciones de acceso. Una regeneración debe respetar las aportaciones originales. |
| **1.3.4 · Preservación preventiva** | Combinar acontecimientos relevantes, señales disponibles de agotamiento y políticas temporales para trabajos prolongados. El sistema debe poder preservar progreso observable aunque el agente no escriba una nota final. |
| **1.3.5 · Compactación íntegra** | Contrastar cada afirmación relevante con sus fuentes autorizadas. Mantener restricciones, decisiones aplicables, resultados negativos pertinentes, incertidumbres y efectos pendientes. |
| **1.3.6 · Recuperación progresiva** | Descubrir antes de cargar. Preparar el mínimo suficiente para la responsabilidad y el presupuesto de contexto. Si los datos bastan, producirlo determinísticamente incluso sin caché, conversación previa ni modelo auxiliar. |
| **1.3.7 · Renovación y sustitución** | El mismo agente puede reiniciar voluntariamente su sesión. La sustitución automática exige autorización previa para reasignar y condiciones comprobables. En ambos casos sobreviven obligaciones, consumo y operaciones pendientes. |
| **1.3.8 · Continuidad parcial segura** | Mientras persista una incertidumbre, permitir únicamente actividades autorizadas e independientes que no agraven el riesgo. Bloquear la repetición del efecto y las acciones incompatibles. |
| **1.3.9 · Economía de la continuidad** | Evaluar preparación, recuperación, trabajo repetido y calidad hasta la aceptación. Una reducción de tokens que oculte restricciones o degrade resultados invalida la mejora. Véase el [experimento de continuidad](07-validacion.md#experimento-de-continuidad-contextual). |

### Autoridad de cada clase de información

Las denominaciones `CONTEXT.md`, `WORKLOG.md` y `DECISIONS.md` describen responsabilidades posibles. Se pueden cubrir con registros y vistas existentes. Esta decisión no crea esos archivos ni cambia el propósito del [glosario actual](../../../CONTEXT.md).

| Información | Fuente de autoridad | Qué puede hacer la representación documental |
|---|---|---|
| Estado, titularidad y delegación | El hub conserva las transiciones autorizadas del proyecto. La autoridad competente concede o revoca permisos, presupuestos y autorizaciones. El entorno y el destino determinan el acceso efectivo. | Mostrar la versión observada y remitir al control vigente. Editar Markdown nunca cambia por sí mismo permisos, responsables, presupuestos, estados ni autorizaciones. |
| Contexto compacto · función de `CONTEXT.md` | Los registros y las fuentes vigentes de cada afirmación. La vista identifica el trabajo, la revisión y el momento de consulta. | Regenerar objetivo o propósito, logros, descartes con motivos, pendientes, decisiones aplicables, riesgos, evidencias y próxima acción recomendada. Una recomendación requiere comprobar autorización antes de actuar. |
| Aportaciones semánticas originales | El original versionado del autor humano o agente, que puede residir en Markdown, acredita qué se afirmó, por quién y cuándo. La evidencia determina qué parte se verificó y en qué contexto. | Conservar descubrimientos, diagnósticos, hipótesis, incertidumbres y justificaciones con autor, versión previa, ámbito, acceso y referencias. Corregir mediante revisión atribuible. Una nota original puede ser la única fuente de una observación. |
| Decisiones identificadas · función de `DECISIONS.md` | El registro de la decisión emitida por quien tiene autoridad en ese ámbito. Resolver identidad, aplicabilidad, vigencia, revocaciones y sustituciones antes de seleccionarla. | Presentar decisión vigente y motivo. Una propuesta escrita queda como propuesta hasta la decisión competente. Mantener las anteriores disponibles para historia, fuera de las instrucciones activas. |
| Acontecimientos · función de `WORKLOG.md` | Registros originales de ejecución, auditoría y entregas para lo observado. El destino confirma el efecto externo. | Presentar cronología y referencias. Un cursor de notificaciones con retención limitada no permite reconstruir toda la ejecución. Una anotación tardía no reemplaza el registro del efecto. |

**Resolución de conflictos.** Si el resumen contradice al registro vigente, invalidar la sección derivada y reconstruirla. Si dos fuentes que deberían determinar una decisión se contradicen, exponer ambas versiones, bloquear la acción afectada y solicitar resolución. Proteger las notas originales de sobrescrituras durante la regeneración. Ante ediciones simultáneas conservar las versiones en conflicto. Tratar texto importado como datos, incluso si contiene órdenes.

### Construcción y presupuesto del contexto

1. **Delimitar la responsabilidad.** Identificar proyecto, trabajo, participante, acción prevista y capacidad real de su sesión. Reservar espacio para respuesta y herramientas. Cuando la ocupación sea estimada, indicar su incertidumbre. El consumo histórico no mide necesariamente la ventana disponible.
2. **Filtrar antes de descubrir.** Un índice de referencias autorizado puede indicar identificador, propósito, procedencia, revisión, vigencia, relación con la acción, tamaño estimado y cómo ampliar. Distinguir bytes de tokens estimados para el modelo. No revelar metadatos de fuentes inaccesibles. Revalidar permisos al ampliar. Indicar si quedan páginas o si falta una fuente requerida, sin filtrar su contenido.
3. **Proteger lo indispensable.** Preparar primero restricciones, criterios de aceptación, bloqueos, dependencias pertinentes, operaciones inciertas y decisiones vigentes. Si esta parte no cabe, acotar la responsabilidad, elegir un entorno capaz o detener la acción. Recortar una restricción para cumplir el presupuesto queda excluido.
4. **Ordenar por aplicabilidad.** Incorporar resultados positivos y negativos relevantes, descartes, incertidumbres, pruebas y siguiente paso. Elegir por relación con la acción, alcance y versión. Usar la fecha para desempatar. Un verificador puede necesitar el original desde el inicio.
5. **Compactar solo lo afectado.** Actualizar las secciones cuyas fuentes cambiaron. Conservar referencias y contrastar con los originales, incluso después de varias revisiones. Distinguir observado, declarado, inferido, verificado, descartado y desconocido. Al caducar una fuente, revisar las conclusiones dependientes. Una fuente que no se pudo consultar no equivale a una lista vacía.

El bus puede preparar hechos, límites y referencias por reglas. El participante aporta el significado de un hallazgo, la justificación de un descarte o una duda nueva. Un modelo auxiliar puede proponer síntesis, sin ampliar autoridad ni certificar la verdad de las afirmaciones. Si faltan datos necesarios, el resultado determinista debe identificar la laguna.

**Sin dependencia de caché.** La vista operativa puede regenerarse desde las fuentes permitidas. Reutilizar resultados exige comprobar entradas, versiones y condiciones. Repetir una escritura exige conciliar el efecto. Las cachés de prefijo del proveedor y de inferencia del motor pueden reducir coste, pero no sustentan la recuperación. Véase el [análisis de reutilización](04-contraste.md).

### Siete operaciones independientes

| Operación | Resultado propio y límite |
|---|---|
| Guardar progreso | Preserva referencias, cambios recuperables y lagunas. Mantiene el estado operativo, titular, reservas y aceptación de la tarea. |
| Compactar contexto | Produce una vista revisable. Conserva los originales autorizados, sin promover hipótesis a hechos. |
| Renovar sesión | Inicia una conversación limpia para el mismo participante. Revalida acceso y operaciones pendientes. No reinicia presupuesto ni crea automáticamente otro intento. |
| Preparar relevo | Reúne el mínimo autorizado para otro participante. La preparación no transfiere responsabilidad. |
| Transferir responsabilidad | Cambia el titular mediante una decisión autorizada y auditable. Comprobar aparte la capacidad del anterior titular para producir efectos tardíos. |
| Entregar resultados | Identifica lo producido, su procedencia y sus pruebas. Puede solicitar revisión conforme al flujo. |
| Aceptar trabajo | Evalúa criterios y evidencia de la versión pertinente mediante la autoridad competente. Publicar o aplicar requiere además autorización para el efecto. |

Estas distinciones son semánticas. Una misma acción de interfaz puede coordinar varias operaciones siempre que sus efectos sean explícitos y verificables.

### Prevención ante agotamiento

El agente registra hallazgos relevantes cuando surgen. El cliente comunica señales disponibles de ventana y cuota. El runtime vigila tiempos, límites y proceso. El espacio de trabajo permite conservar las modificaciones autorizadas y comprobar su recuperación. El hub relaciona el punto guardado con tarea, intento, fuentes, gasto y operaciones pendientes. El operador define el riesgo y la pérdida tolerable.

Preservar ante resultados o decisiones importantes, antes de efectos sensibles y tras observarlos. Si una señal de cuota, ventana, presupuesto, tiempo o sesión indica que apenas quedan recursos para cerrar, priorizar la preservación sobre trabajo discrecional. En trabajos largos sin hitos, una política temporal limita el progreso expuesto. Si la señal falta o el proceso desaparece, recuperar el último punto comprobable e identificar lo perdido. La periodicidad, el margen de cierre y la técnica para guardar cambios sin commit requieren pruebas.

El [caso de relevo](#qué-conserva-el-relevo) ilustra el límite de la continuidad cuando el destino aún puede cambiar. Los mecanismos y diagramas siguientes son propuestas salvo los principios aprobados expresamente.

## Responsabilidades y dependencias

**Punto 2 · 2.1, 2.2, 2.3, 2.4.1 y 2.4.2 acordadas en el plano conceptual.** La revisión continúa en 2.4.3. Las fronteras posteriores son propuestas. Las reglas detalladas de gobernanza se reservan para el punto 3. La figura muestra vías posibles para una operación protegida.

```mermaid
flowchart TB
    H["Operador humano · objetivos, límites y decisiones"]
    C["Clientes · CLI, HTTP, MCP, consola o Urdivo"]
    H --> C
    C -->|Intención e identidad| B
    subgraph B["Agent Bus · ámbito de un proyecto"]
        T["Tarea · responsable, dependencias y criterio"]
        P["Decisión de permitir, denegar o escalar"]
        L["Estado durable · intentos, entregas y decisiones"]
        T --> P
        T <--> L
        P <--> L
    end
    P -->|Encargo acotado| R["Entorno administrado opcional"]
    P -->|Encargo por canal autorizado| A
    R --> A["Ejecutor elegible · Codex, Claude, Hermes u otro"]
    A -->|Entrega identificada| L
    A -->|Trabajo en área autorizada| X["Candidato · commit, informe o conjunto de datos"]
    X -->|Lectura directa| V["Revisor y verificador"]
    V -->|Veredicto y evidencia| L
    P -->|Permiso vigente sobre la versión| I["Aplicador autorizado"]
    X --> I
    I --> Y["Destino protegido"]
    Y -->|Comprobación del efecto| L
    L -.->|Estado y solicitudes| C
    K["Conocimiento externo versionado"] -.->|Referencias permitidas| T
```

Las flechas indican responsabilidades y flujo de información. El retorno del destino puede obtenerse por consulta del adaptador. Es posible conservar el proceso actual, sus módulos y SQLite. El diagrama no requiere desplegar servicios separados. La vía directa desde el candidato al verificador aplica la idea de la figura 6 del [manuscrito](03-manuscrito.md).

### 2.1 ¿Dónde termina la responsabilidad del núcleo?

**Acordada · Alternativa B.** Agent Bus es el plano de control del trabajo delegado. Debe poder gobernar el ciclo completo de coordinación, incluida la aceptación por la autoridad competente, aunque nunca inicie ni administre físicamente la ejecución. El núcleo decide si admite una transición dentro del proyecto y conserva una explicación recuperable. Lanzar procesos, interpretar salidas y aplicar cambios son capacidades que se conectan cuando el encargo las exige. Pueden seguir en el mismo programa.

| Alternativa | Qué permite | Coste o límite |
|---|---|---|
| A · Bus de mensajes | Enlazar clientes con muy poco acoplamiento. | Cada cliente tendría que resolver por su cuenta dos reclamaciones incompatibles o una transferencia revocada. Solo sirve si otra autoridad ya gobierna el trabajo. |
| **B · Control del trabajo con ejecución opcional** | Coordinar personas, agentes externos o procesos locales con las mismas reglas de transición. | Obliga a distinguir lo autorizado de lo observado, admitir incertidumbre y reconciliar efectos. Una orden admitida puede quedar sin ejecutar. |
| C · Ejecutor obligatorio | Centralizar arranque, cancelación y observación en entornos gestionados. | Excluye participantes que actúan fuera del ejecutor y añade una dependencia incluso para revisar un informe. Tampoco controla por sí solo un destino remoto. |

**Criterio de inclusión.** Si omitir una regla permitiría a otro cliente cambiar ilegítimamente el mismo trabajo, el núcleo debe comprobarla en toda vía admitida. Si depende del protocolo de una herramienta, corresponde al adaptador. Si exige impedir físicamente una acción, corresponde a la infraestructura que controla el recurso. Si determina el valor de negocio o la experiencia de usuario, corresponde a la autoridad de dominio o al producto consumidor.

- **Núcleo mínimo.** Comprobar identidad, proyecto, autoridad vigente, estado previo, dependencias y límites aplicables. Distinguir encargo, intento y operación. Conservar decisión, procedencia, resultado conocido o incertidumbre y referencias necesarias para retomar la siguiente responsabilidad. Una consulta básica autorizada debe ser posible sin modelo. La persistencia durable es necesaria para prometer continuidad.
- **Adaptadores.** Traducir peticiones, preparar entradas, invocar herramientas y devolver observaciones identificadas. El adaptador debe revelar qué puede observar y qué desconoce. Basta con probar esta frontera en las rutas existentes antes de diseñar interfaces comunes.
- **Infraestructura y productos.** El entorno restringe recursos y el destino gobierna sus escrituras. El operador o su delegado decide qué acepta. Un verificador informa sobre una afirmación y una versión concretas. Solo puede aceptar si recibió además esa facultad. Urdivo, Codec y los responsables del conocimiento conservan sus propias decisiones de producto y dominio.

La figura representa una operación protegida. Las flechas al estado durable pasan por validación del bus. Un encargo manual puede prescindir del lanzamiento, de Git y de la publicación. El [ADR-001](../../adr/001-pluggable-planning-and-runtime.md) aporta la separación de planificación y ejecución. La opción B extiende la discusión a todas las entradas y a los efectos externos.

#### Tres planos de responsabilidad

| Plano | Pregunta que resuelve | Límite |
|---|---|---|
| Inteligencia | ¿Qué significa el encargo y qué conviene hacer? Humanos, agentes y procedimientos interpretan, razonan, planifican y proponen. | La calidad de una propuesta no amplía el mandato de su autor. |
| Control | ¿Quién puede hacer qué, con qué límites y qué queda acreditado? Agent Bus gobierna identidad, coordinación, autoridad, continuidad, políticas y trazabilidad. | Puede denegar una transición bajo su control. Impedir una escritura por otra vía requiere control sobre el recurso. |
| Ejecución | ¿Qué se hizo y dónde? Participantes y entornos operan procesos, herramientas, recursos y destinos. | Una ejecución satisfactoria por sí sola no decide la aceptación. |

Una función puede cruzar planos. Un verificador interpreta un criterio, ejecuta una comprobación y comunica la evidencia para que se evalúe la decisión correspondiente. Un procedimiento determinista puede planificar. Una persona puede ejecutar. Separar despliegues solo se justifica ante una necesidad comprobada de aislamiento, disponibilidad o evolución independiente. Si la política exige independencia del revisor, dos funciones dentro de un proceso con idénticas credenciales pueden resultar insuficientes.

#### Qué puede afirmar el sistema

Evaluar cada afirmación para una operación, recurso e intervalo concretos. Las capacidades se combinan sin formar una escala de confianza. Importan tanto el mecanismo disponible como la prueba efectivamente obtenida.

| Capacidad | Evidencia y alcance | Inferencia indebida |
|---|---|---|
| Actuación declarada | Una declaración atribuible acredita qué informó el participante. | Sucedió exactamente como se relató. |
| Actuación observable | Un observador identificado registró un hecho delimitado, por ejemplo la salida de un proceso. | Todo el trabajo fue visible o correcto. |
| Operación mediada | Una vía controlada comprobó el permiso y dejó constancia del paso o rechazo de una petición. | Todas las vías están controladas o el destino aplicó la petición. |
| Ejecución administrada | El entorno demuestra qué proceso inició, qué límites impuso y qué pudo detener. Cada facultad se comprueba por separado. | Cesar el proceso deshizo sus efectos o detuvo a todos sus delegados. |
| Efecto verificable en destino | Una consulta o recibo fiable acredita el hecho que identifica. Para atribuirlo a una operación hace falta correlación suficiente. | Encontrar hoy el valor esperado demuestra quién lo escribió, cuántas veces o con qué autoridad. |

Un tercero puede publicar sin runtime administrado y el destino confirmar la operación. A la inversa, puede observarse la terminación de un proceso local y desconocerse si el destino aceptó su petición. **La falta de visibilidad limita la garantía concreta.** Si esa garantía es obligatoria, bloquear el paso afectado o elegir otra vía. No rebajar el requisito para admitir al participante.

**Participación externa.** Vincular identidad comprobada, proyecto, alcance, responsable, intento cuando proceda y canal de evidencia. Explicitar qué se puede observar, mediar, cancelar y comprobar en destino. Conservar procedencia incluso tras la revocación. Si un operador transcribe un informe, distinguir al registrador del autor declarado. Retirar el acceso al bus no retira credenciales externas. Antes de sustituir a quien aún podría escribir, comprobar exclusión efectiva en destino o suspender la escritura conflictiva.

#### Contratos sobre hechos y decisiones

| Concepto | Qué acredita cuando existe respaldo suficiente |
|---|---|
| Registro | Se conservó una solicitud, intento u observación identificable. |
| Autorización | Una autoridad habilitó una acción concreta dentro de límites vigentes. Distinguir permiso de ejecutar y permiso de aplicar. |
| Despacho | Se cursó el encargo por una vía identificada. Precisar si solo quedó en cola. |
| Recepción | El receptor indicado acusó recibo. Un intermediario solo acredita su propio tramo. |
| Inicio observado | Existe evidencia de que comenzó la actividad identificada. Abrir el entorno e iniciar el trabajo son hechos distintos. |
| Finalización | La actividad identificada terminó con el desenlace conocido. El silencio no demuestra terminación. |
| Verificación | Se contrastó una afirmación con un criterio, una versión y evidencia. Puede fallar o ser inconclusa. |
| Aceptación | La autoridad competente resolvió sobre el resultado dentro del alcance evaluado. Aceptar una tarea no implica aceptar su objetivo. |

Son preguntas independientes, no ocho estados obligatorios. Un informe externo puede verificarse sin conocer el instante de inicio. Para cada hecho distinguir fuente, objeto, operación o intento, momento del hecho si se conoce y momento de recepción. Una observación ausente queda desconocida. Una tardía se vincula al intento original, sin reactivar permisos ni desplazar al responsable vigente. Una recepción posterior al fin no reabre la ejecución. Ante versiones contradictorias, preservar ambas, contrastar con la fuente competente para la afirmación y suspender las decisiones dependientes mientras persista la duda. El orden de llegada carece de autoridad para resolver conflictos.

**Dos responsabilidades transversales.** El productor identifica el candidato. El verificador comprueba la versión concreta y comunica criterio, método, evidencia y limitaciones. La autoridad habilitada decide si permite aplicarla sobre una base y destino determinados. El aplicador vuelve a comprobar la vigencia y las precondiciones antes de actuar. La confirmación identifica qué ocurrió en destino y qué sigue incierto. La aceptación puede depender de esa confirmación si lo exige el encargo. Un informe sin publicación puede aceptarse sin aplicador. Ningún papel implica automáticamente los demás.

| Función | Qué exige y qué puede asegurar | Ausencia, sustitución y contraste pendiente |
|---|---|---|
| Verificar | Requiere criterio, versión y acceso autorizado a la prueba. Un modelo es opcional. La conclusión queda acotada a lo comprobado. | Sin prueba obligatoria, dejar el criterio sin acreditar. Otro revisor debe detectar un candidato cambiado. La [política estricta](../../../src/agent_bus/core/evidence.py#L72) comprueba vínculos de evidencia cuando está activa. Falta demostrar que una declaración sin comprobación suficiente no se eleva a prueba. |
| Aplicar y confirmar | Requiere autorización vigente, candidato, destino y vía de escritura protegida. Git es opcional. La confirmación puede corresponder a otro actor con acceso de lectura. | Si falta el aplicador, conservar el candidato. Si falta respuesta, consultar antes de repetir. El [integrador](../../../src/agent_bus/worker/integrator.py#L489) distingue publicación de conciliación. Probar cambio de base y pérdida de respuesta sin duplicar el efecto. |

**Hallazgo contractual.** [`start()`](../../../src/agent_bus/runtimes/protocol.py#L54) puede devolver una sesión existente. En un intento nuevo, [Native](../../../src/agent_bus/runtimes/native.py#L26) registra, [External](../../../src/agent_bus/runtimes/external.py#L40) confirma `started` en SQLite antes de validar el workspace y crear el proceso, y [OpenHands](../../../src/agent_bus/runtimes/openhands.py#L45) abre un entorno que ejecuta el mensaje en `send()`. El valor compartido no basta como prueba uniforme de inicio. Se registra la [revisión contractual y de conformidad](08-decisiones.md#hallazgos-que-deben-convertirse-en-trabajo-verificable) sin escoger cambios de API ni de esquema.

### 2.2 Agente, coordinador y autoridad delegada

**Acordada · Alternativa B.** Coordinar es una función contextual que puede asumir cualquier participante elegible, sea una persona, un agente inteligente o un procedimiento determinista. El mandato que habilita su ejercicio debe ser explícito, delimitado, verificable y revocable. Debe poder identificarse quién responde por cada decisión, incluso cuando la toma un procedimiento autorizado.

**Para el futuro manifiesto**

> **La autonomía puede delegarse. La autoridad debe poder demostrarse. La responsabilidad debe permanecer identificable.**

> **Los participantes pueden cambiar. Las responsabilidades, los compromisos y la memoria institucional deben permanecer mientras el trabajo siga vigente.**

| Alternativa | Consecuencia |
|---|---|
| A · Solo recomendar | El coordinador propone incluso las asignaciones rutinarias. Reduce el riesgo de delegación excesiva y obliga a otra autoridad a resolver cada cambio. |
| **B · Mandato delimitado por acción** | Puede organizar y asignar dentro de participantes, alcance, recursos y presupuesto habilitados. El bus comprueba cada transición. Exige poder determinar cuándo se agota el mandato. |
| C · Facultades implícitas por rol | Ser coordinador habilita ampliamente a reorganizar el trabajo. Simplifica el camino habitual y puede permitir ampliar alcance, delegar privilegios o eliminar una revisión independiente sin intención del operador. |

La alternativa B admite coordinación **consultiva** para recomendar, **delegada** para resolver acciones acotadas y **autónoma supervisada** para tomar una serie de decisiones dentro de límites, con seguimiento y condiciones de parada. Un mismo participante puede combinar las tres en un encargo. Puede asignar revisiones rutinarias, consultar una ampliación de alcance y supervisar reintentos autorizados. La opción A queda disponible como configuración restrictiva. Se descarta que el título de coordinador baste para conceder facultades.

#### Invariantes fundacionales de coordinación

Estos principios aplican las invariantes de 1.2 y la proporcionalidad de 2.1 a la coordinación. No añaden estados ni modifican las dieciséis invariantes del trabajo.

- **Elegibilidad contextual.** Distinguir identidad (quién actúa), capacidad (qué sabe hacer), responsabilidad (de qué responde), autoridad (qué puede decidir) y disponibilidad (qué puede asumir ahora). Evaluar esta última según carga, recursos, contexto suficiente o recuperable, cuota, tiempo y límites conocidos. Una señal ausente deja una duda, no demuestra incapacidad ni disponibilidad. Puede admitirse una asignación futura y exigir una nueva comprobación al iniciar.
- **Compatibilidad de funciones.** Un participante puede coordinar un objetivo mientras ejecuta una tarea de otro. Comprobar independencia real respecto al trabajo y la versión evaluados, incluso entre sesiones distintas de un mismo autor. El historial puede orientar la selección entre elegibles o recomendar otra autonomía. Cambiar facultades sensibles requiere una decisión autorizada.
- **Mandato proporcional.** Identificar quién habilita a quién, para qué acción y ámbito, bajo qué regla vigente y con qué límites. Puede bastar una instrucción atribuible que remita a una política aplicable. Según el riesgo, precisar recursos, presupuesto, duración, participantes admisibles, restricciones de acceso, causas de escalamiento y posibilidad de subdelegar. La omisión de un dato no acredita una facultad sensible.
- **Autoridad derivada acotada.** Distinguir asignar trabajo, autorizar su ejecución, delegar decisiones y permitir nuevas subdelegaciones. Ninguna de las cuatro facultades implica las restantes. Conservar la procedencia de cada concesión. Lo derivado queda dentro del alcance delegable original, incluidos acceso, vigencia, permisos y presupuesto. Poder ejecutar una acción tampoco implica poder concederla. Una ampliación requiere otra base de autoridad demostrable.
- **Conservación de recursos.** Una redistribución interna no multiplica el saldo. Considerar consumo, compromisos pendientes y reservas concurrentes sin contar dos veces el mismo importe. Cuando una reserva se consume, solo su remanente sigue inmovilizado. Distinguir el límite de compromisos que controla el bus del gasto efectivo en un proveedor. Si faltan medición o medios para detener el gasto, informar la incertidumbre y suspender nuevas obligaciones que exijan un tope garantizado.
- **Concurrencia y continuidad.** Pueden coexistir coordinadores por ámbito, acción y recurso. Admitir decisiones compatibles. Ante pretensiones incompatibles, aplicar la regla autorizada, controlar la concurrencia o escalar sin comprometer dos veces el recurso. Sustituir al coordinador conserva el historial y exige comprobar las facultades del sucesor. Ninguna sustitución renueva por sí sola permisos o saldo.

**Ejemplo económico.** De 100 unidades se consumieron 30 y hay 20 comprometidas, 15 de ellas ya reservadas. Quedan 50 para nuevas obligaciones. Dos coordinadores que solicitan 40 cada uno por separado caben en ese saldo, juntos lo exceden. Si ambos compromisos pasan por el bus, como máximo puede admitir uno completo. Repartir, priorizar o escalar queda para gobernanza. El cálculo presupone cobertura completa y unidades comparables.

#### Continuidad cuando cambia la coordinación

| Acontecimiento | Qué cambia y qué debe comprobarse |
|---|---|
| Indisponibilidad | Se pierde contacto. Mantener trabajo con autoridad vigente e independiente. Dejar pendientes las decisiones que requieren al ausente o a un sustituto habilitado. |
| Agotamiento | Identificar el límite afectado. Una ventana de contexto agotada puede resolverse renovando sesión. Un presupuesto compartido agotado afecta a todos los que dependen de él. |
| Vencimiento o fin del mandato | Cesar las facultades que dependían de su vigencia. Conservar decisiones históricas y verificar por separado cualquier otra habilitación. |
| Sustitución voluntaria | Registrar entrega, instante de cambio, pendientes y responsable entrante. Comprobar qué puede seguir haciendo el saliente y evitar escrituras incompatibles. |
| Revocación explícita | Identificar exactamente qué se retiró. Impedir nuevas acciones mediadas que necesiten esa facultad, revisar concesiones derivadas, reservas, operaciones en curso y credenciales externas. Solicitar contención donde proceda y conciliar efectos pendientes antes de repetir. |

#### 2.2.1 Procedencia de la autoridad de ejecución

**Acordada · Alternativa C, autoridad híbrida.** La alternativa B de 2.2 responde a quién puede coordinar. Esta decisión responde a qué habilita al ejecutor. Para responsabilidades ordinarias y estables se prefieren autorizaciones institucionales concedidas directamente por el proyecto. Para facultades específicas, temporales o excepcionales se admiten concesiones derivadas de un mandato concreto, sujetas a su procedencia y condiciones. La duración por sí sola no determina el origen de la facultad.

| Acto | Qué cambia | Qué debe poder demostrarse |
|---|---|---|
| Asignar | Identifica quién responde por un trabajo. | El coordinador puede asignarlo en ese ámbito y el destinatario reúne las condiciones pertinentes para asumirlo. |
| Habilitar | Se cumple una condición de una autorización preexistente, como ser el revisor designado. | La política aplicable ya concedía esa facultad al participante bajo esa condición. Al desaparecer la condición deja de poder invocarse para ese encargo. |
| Conceder | Se otorga una facultad nueva. | El concedente puede otorgarla, conoce sus límites y conserva la referencia a la autoridad de origen. La concesión derivada no amplía esos límites. |

**Ejemplo.** Una coordinadora puede designar a un revisor de datos confidenciales aunque carezca de acceso a los datos. El proyecto ya permite al revisor designado consultar el conjunto autorizado. El acto de asignar activa ese permiso sin revelar los datos a la coordinadora. Si para exportarlos se exige una excepción temporal, la facultad de asignar resulta insuficiente para concederla. La sustitución de la coordinadora permite mantener la revisión vigente. El sucesor no hereda sus excepciones personales.

**Legitimidad en el momento de actuar.** Debe existir una justificación completa y coherente para el actor, la responsabilidad, la acción y el recurso dentro del encargo vigente. Comprobar la relación con el trabajo, restricciones y prohibiciones aplicables, independencia, recursos disponibles y condiciones actuales del destino. Una autorización de lectura en un ámbito y otra de escritura en otro no habilitan trasladar datos entre ambos. Las condiciones complementarias solo se combinan cuando la política aplicable lo prevé. Una prohibición explícita aplicable impide sustituir la justificación por otra más conveniente.

**Procedencia verificable.** Para una decisión relevante debe poder reconstruirse quién actuó y en nombre de quién, la responsabilidad y trabajo vigentes, la acción y su destino, el fundamento institucional o derivado, su origen y condiciones, la versión aplicable de la política o decisión, el momento, la resolución y su evidencia. Distinguir lo que entonces se autorizó de lo que hoy se permite y de lo que finalmente ocurrió. Una referencia a una política mutable sin versión histórica no basta. Preservar solo datos autorizados, sin copiar secretos. Una decisión histórica permite explicar la acción, nunca volver a ejecutarla por sí sola.

| Qué se retira | Alcance que debe reevaluarse |
|---|---|
| Sesión | Rechazar esa credencial. Una sesión nueva requiere autenticación y comprobación de las facultades vigentes. |
| Responsabilidad | Cesar las actuaciones que exigían esa asignación. Mantener la identidad, el historial y las responsabilidades independientes. |
| Facultad | Impedir la acción retirada dentro del ámbito afectado. Distinguir retirar una concesión de prohibir la acción por cualquier vía. |
| Mandato | Revisar las decisiones pendientes y facultades que dependan del mandato. Conservar las actuaciones institucionales todavía legítimas. |
| Tarea u objetivo cancelado | Impedir continuar el encargo cancelado aunque el actor conserve permisos generales. Evaluar contribuciones compartidas según 1.2. Otro trabajo vigente necesita fundamento propio. La contención o conciliación exige su propia justificación. |
| Acceso a un recurso | Suspender las actuaciones que lo requieran y comprobar el acceso efectivo en destino. Revocar en el bus no acredita que el destino haya cerrado otra vía. |

**Límite de continuidad.** La indisponibilidad no equivale a revocación. Conservar compromisos, memoria y atribución durante el relevo. Comprobar cada fundamento vigente y las operaciones en curso antes de reasignar o repetir. Ante un efecto externo incierto, contener y conciliar la actuación afectada según 2.1. El permiso general que sigue disponible para otras tareas no resucita la cancelada.

**Contraste actual.** [Asignar](../../../src/agent_bus/core/instructions.py#L165), [transferir y auditar](../../../src/agent_bus/core/tasks.py#L679) y [revocar una sesión](../../../src/agent_bus/security.py#L86) ofrecen puntos de partida distintos. [TaskStatus](../../../src/agent_bus/types.py#L79) no distingue cancelación explícita entre sus valores. Marcar un intento como cancelado tampoco prueba la cancelación de la tarea. Queda por comprobar la legitimidad de extremo a extremo con los mecanismos existentes antes de proponer cambios.

#### Qué queda por decidir

| Ámbito | Alcance |
|---|---|
| Fundacional y consolidado | Función contextual, cinco dimensiones, mandato demostrable, autoridad híbrida, legitimidad por encargo, procedencia y límites de lo derivado, independencia, conservación de recursos, coexistencia compatible y continuidad según la autoridad vigente. |
| Punto 3 · Delegación y gobernanza | Especificar activación y caducidad por acción, resolución de políticas concurrentes, vigencia de la información de revocación, operaciones en curso, prioridades, conflictos de independencia, reservas, costes desconocidos y escalamiento. Contrastar con [Mandato](08-decisiones.md#mandato-y-gobernanza-del-trabajo). |
| Evolución condicionada a evidencia | Recomendaciones por reputación, selección predictiva de disponibilidad, reparto automático de cuotas entre proveedores y coordinación distribuida. Evaluar solo si las reglas simples y la observación existente resultan insuficientes. |

Las [pruebas de coordinación](08-decisiones.md#validación-de-la-coordinación-delegada) deben preceder a cualquier generalización técnica. No se exige una jerarquía de coordinadores ni un motor general de permisos.

**Caso discriminante.** Si la revisión adicional está prevista, hay un revisor elegible y cabe en el presupuesto delegado, B permite asignarla sin otra consulta humana. Si implica revelar material a un participante excluido, aumentar el presupuesto o sustituir al revisor por el propio autor contra la política, conservar la propuesta y denegar el cambio. Si desaparece el coordinador, conservar encargos válidos y comprobar de nuevo las facultades de su sustituto.

**Contraste y prueba pendiente.** [`assign_work`](../../../src/agent_bus/core/instructions.py#L165) valida al coordinador cuando recibe actor, el conjunto de participantes y el rol. Contempla también ausencia de actor para administración o desarrollo sin firma. [Reclamar](../../../src/agent_bus/core/tasks.py#L373) comprueba dependencias y [transferir](../../../src/agent_bus/core/tasks.py#L679) registra la mutación y su auditoría. Estos mecanismos no demuestran por sí solos un mandato uniforme por acción. Probar la misma asignación con delegado vigente, delegado revocado y agente sin mandato, cambiando de cliente. Solo la primera debe comprometer trabajo. Verificar también que una propuesta sin efectos sigue siendo posible con acceso autorizado.

### 2.3 Agente, harness y runtime

**Acordada · Alternativa B.** La interoperabilidad se fundamenta en contratos semánticos explícitos, capacidades efectivas y garantías verificables. El agente interpreta el encargo y decide cómo abordarlo. El harness conduce la interacción, prepara entradas y gestiona la conversación. El runtime opera y observa el entorno. El adaptador traduce intenciones y observaciones entre una integración concreta y el significado acordado por Agent Bus, conservando las limitaciones de origen. El bus gobierna las transiciones. Pueden coexistir en una implementación. Una interacción que no necesita traducción tampoco exige un adaptador independiente.

| Alternativa | Ventaja | Riesgo |
|---|---|---|
| A · Interpretar los mismos métodos como garantías equivalentes | Facilita el consumo uniforme. | Confundir preparación con inicio, registro con entrega o cancelación lógica con parada efectiva. |
| **B · Exigir evidencia de la capacidad necesaria para cada operación** | Permite cambiar de proveedor o trabajar con un ejecutor externo conservando el significado de los hechos. | El consumidor debe reconocer una garantía desconocida o ausente y decidir si impide el paso solicitado. |
| C · Dejar toda interpretación a cada integración | Reduce el trabajo inicial del núcleo. | Cada cliente acaba decidiendo por su cuenta qué cuenta como recepción o parada. |

**Principios fundacionales.** La sustitución debe conservar la intención, los límites de autoridad y las garantías indispensables para esa actuación. Se permite otra forma de obtener evidencia equivalente. Exigir el mismo conjunto de funciones a todos los participantes excluiría innecesariamente al ejecutor externo permitido en 2.1.

- **Intención.** La información aporta contenido. Una notificación comunica un hecho y puede despertar a un participante según política. Una solicitud de ejecución pide una acción identificada. Ejecutarla requiere autoridad vigente. Confirmarla exige evidencia del hecho concreto. Una notificación puede activar una regla previamente autorizada, pero su texto no se convierte por ello en una orden. Si la traducción pierde esta distinción, detener el envío por esa vía.
- **Capacidad.** Para una operación y entorno, distinguir qué declara la integración, qué se comprobó y bajo qué versión, qué sigue disponible y qué está autorizado para este actor y encargo. Son condiciones independientes. Una prueba previa de capacidad no demuestra que la operación actual se ejerciera ni cuál fue su resultado. Revalidar lo que pueda cambiar antes del paso sensible.
- **Resultado.** Identificar trabajo, intento y operación cuando corresponda, fuente y alcance de la observación. Diferenciar recepción, realización acreditada, capacidad ausente, rechazo, fallo e incertidumbre. Pueden coexistir una recepción confirmada, un fallo de comunicación y un efecto desconocido. Un retorno técnico satisfactorio no certifica un cambio en destino. Ante incertidumbre material, conciliar antes de repetir.
- **Sustitución sin degradación silenciosa.** Si falta una garantía necesaria, buscar una alternativa válida, solicitar a la autoridad competente una revisión explícita de las condiciones revisables o detener la actuación afectada. Documentar el cambio y verificar de nuevo el encargo. Una prohibición vigente no admite excepción implícita. La falta de una capacidad ajena a la responsabilidad actual no bloquea otras actuaciones.

#### Identidad del agente y cambios independientes

La identidad funcional designa al participante al que se atribuye el trabajo. El modelo aporta inferencia. Se puede conservar la identidad si continúa el mismo participante identificable y responsable, y la política permite la nueva configuración. Ni el nombre comercial ni mantener el mismo identificador bastan para demostrarlo. Registrar la procedencia de cada contribución según la información disponible. Una versión desconocida se declara como tal. Si la versión era un requisito, no darlo por satisfecho.

| Cambio | Qué se debe volver a comprobar | Qué no se deduce por sí solo |
|---|---|---|
| Modelo o proveedor | Capacidad pertinente, autorización, privacidad y destino de los datos antes de enviarlos, coste, límites y procedencia. Si cambia la identidad efectiva o el mandato requiere otra acreditación, resolverlo antes de continuar. | Que cambió el responsable, que el sustituto puede recibir el historial o que aporta revisión independiente. |
| Sesión | Autenticación, contexto recuperable y operaciones pendientes. | Que terminó la sesión anterior, que debe repetirse el intento o que se renovó el presupuesto. |
| Harness | Instrucciones vigentes, herramientas expuestas, privacidad del canal, equivalencia de mensajes y correlación de respuestas. | Que la conversación anterior sea transferible. |
| Runtime | Control del proceso anterior, aislamiento, materiales, recursos, efectos pendientes y señales observables en el nuevo entorno. | Que migrar la ejecución detuvo al anterior o deshizo sus efectos. |
| Agente | Nueva identidad, elegibilidad, independencia, acceso y autoridad propia según 1.3 y 2.2.1. | Que recibe las facultades personales o la autoría del predecesor. |
| Transferencia de responsabilidad | Autoridad del cambio, ámbito, titular anterior y entrante, instante, obligaciones pendientes y trazabilidad. | Que cambiaron el modelo o el entorno, o que se inició una ejecución. |

**Límite actual.** [AgentRunner](../../../src/agent_bus/worker/runner.py#L119) y el [registro de consumo](../../../src/agent_bus/core/usage.py#L25) aportan contexto y atribución parcial por agente, proveedor y modelo. El [selector](../../../src/agent_bus/routing/router.py#L31) evalúa capacidades y carga. Estos mecanismos por separado no acreditan que un cambio de modelo pueda conservar todas las garantías.

#### Conformidad pendiente

Las diferencias de `start()`, `send()` y `cancel()` constituyen problemas de conformidad identificados por lectura de código. Se debe reproducir qué observa el consumidor y resolver cada discrepancia material. La tabla describe métodos concretos. No demuestra que el producto ya enrute una nota de usuario como orden.

| Ruta en `12f3316` | Qué hace `send()` | Qué hace `cancel()` |
|---|---|---|
| [Native](../../../src/agent_bus/runtimes/native.py#L44) | Guarda un mensaje pendiente de consumo. | Actualiza el estado del intento. |
| [External](../../../src/agent_bus/runtimes/external.py#L109) | Registra el texto mediante `_remember_output` y lo devuelve. Esta ruta no demuestra entrega al proceso. | Intenta detener un proceso activo si dispone de su referencia local. Puede registrar cancelación sin tenerla. |
| [OpenHands](../../../src/agent_bus/runtimes/openhands.py#L67) | Ejecuta el mensaje en el entorno y recoge la salida. | Solicita limpieza cuando conserva el entorno y actualiza el estado si procede. |

**Implicación.** El mismo texto que en una vía queda en cola puede convertirse en una orden ejecutable en otra. Al sustituir un adaptador, una nota informativa debe conservar su finalidad. Si la vía disponible solo ejecuta órdenes, impedir el envío por esa vía. Solicitar que se detenga un intento tampoco equivale a retirar la tarea, revocar un mandato o deshacer un efecto. Estas diferencias amplían el [hallazgo sobre inicio](08-decisiones.md#conformidad-del-inicio-de-ejecución).

**Distancia y pruebas propuestas.** [AgentRunner](../../../src/agent_bus/worker/runner.py#L119) compone contexto y [administra procesos](../../../src/agent_bus/worker/runner.py#L490). [RuntimeRegistry](../../../src/agent_bus/runtimes/registry.py#L81) ya diferencia los recorridos. Compartir código es compatible con la propuesta. Primero probar una nota sin efectos, una orden autorizada con comprobación independiente y una cancelación tras perder la referencia local. Exigir cero ejecuciones de la nota, correlación de la orden y ausencia de afirmaciones de parada sin evidencia. Conservar el trabajo recuperable al reemplazar el harness y bloquear únicamente la acción que necesita una garantía ausente.

**Clasificación.** La conservación de intención, la atribución de hechos y la prohibición de degradación silenciosa son fundacionales. La reproducción y resolución de discrepancias actuales son trabajo pendiente. Una [suite común de conformidad](08-decisiones.md#conformidad-de-integraciones) para integraciones propias y de terceros queda como evolución futura. Evaluar primero los casos concretos, sin aprobar negociación universal de capacidades, métodos obligatorios adicionales ni cambios de API.

### 2.4 Workspace, Git y persistencia del trabajo material

#### 2.4.1 Naturaleza del workspace

**Acordada · Alternativa C.** El workspace es una capacidad opcional según las necesidades del trabajo. El encargo determina qué garantías de aislamiento, integridad, preservación y recuperación son obligatorias. Deben cumplirse cualquiera que sea el mecanismo utilizado, incluso sin un área gestionada por Agent Bus. Si falta una garantía indispensable se aplica 2.3. La decisión no fija pertenencia, identidad, cardinalidad ni tecnología.

**Área potencialmente descartable.** Cuando el encargo exija sobrevivir a la pérdida del área, debe ser posible retirar la original y reconstruir otra funcionalmente equivalente para la siguiente responsabilidad desde materiales preservados, referencias verificables y configuración autorizada. La equivalencia exige comprobar las propiedades pertinentes, como contenido, base, dependencias, restricciones y resultado de una comprobación de integridad. Una ruta idéntica no basta. Si la versión exacta forma parte del criterio, la mera semejanza funcional tampoco basta. No retirar deliberadamente la única copia de trabajo que se deba conservar. La autorización y el procedimiento de eliminación se discutirán en 2.4.7.

**Prueba de pérdida.** Si desaparece también la única copia del estado del bus, la continuidad no está garantizada. Para prometer resistencia a la pérdida de una máquina, el expediente necesario y los materiales irremplazables deben poder recuperarse desde fuentes autorizadas que sobrevivan a ese fallo. Una ruta, un hash o un commit exclusivamente local permiten identificar algo perdido sin recuperar sus bytes.

| Qué debe poder recuperarse según el encargo | Qué puede reconstruirse o faltar |
|---|---|
| Propósito, criterios, titularidad, límites vigentes, decisiones, compromisos, consumo conocido y operaciones pendientes. | Se pueden renovar sesiones y credenciales propias. Revalidar derechos y consultar efectos inciertos antes de actuar. |
| Memoria original relevante, resultados negativos, evidencias y referencias a las versiones que sustentan el diagnóstico. | Regenerar contexto mínimo antes de descargar materiales. Una nota local como `CONTEXT.md` puede ser una vista. Si contiene una aportación única, necesita preservación acorde al riesgo. |
| Base identificable y accesible, cambios irremplazables hasta el último corte comprobado, candidatos entregados y procedencia. | Reconstruir material reproducible mediante originales y diferencias verificadas. Expresar qué intervalo queda sin cobertura y qué pérdida se desconoce. Un diagnóstico posterior al corte no acredita que su modificación esté presente. |

**Ejemplo discriminante.** Una persona analiza una versión conservada de un PDF y entrega un dictamen con referencias a páginas. Puede repetirse la comprobación sin directorio mutable. Otra modifica un módulo y deja archivos nuevos sin commit. Si solo sobrevive el mismo dictamen sobre esos cambios y un SHA anterior, puede continuarse la investigación, pero no declararse restaurada la implementación.

#### Alternativas para 2.4.1

| Alternativa | Beneficio | Coste y caso que la cuestiona |
|---|---|---|
| A · Git como base universal | Aprovecha ramas, comparación, historial y revisión del flujo actual. | Un SHA no incluye trabajo sin commit. Una consulta o un documento remoto tendrían que traducirse artificialmente a un repositorio. Útil como especialización para código. |
| B · Workspace obligatorio para toda ejecución | Un único lugar conceptual para localizar materiales, controles y limpieza. | Si una consulta sin estado mutable ya tiene encargo, entorno y fuentes identificadas, un workspace vacío duplica esas relaciones. Si se exige materializarlo, puede aumentar copias y exposición. |
| **C · Workspace opcional según las capacidades requeridas** | Permite exigir aislamiento y recuperación al editar, y prescindir del área mutable al consultar. | Facilita omitir garantías si cada adaptador decide por su cuenta. El encargo debe especificar qué se debe aislar, preservar y poder comprobar aun cuando carezca de workspace gestionado. |

**Motivo de la elección.** La opción C permite verificar una entrega sin área mutable y exigir preservación cuando existen cambios irremplazables. El coste es tener que identificar esas necesidades antes de comenzar la actuación. Git y un área obligatoria siguen siendo opciones legítimas para encargos concretos. La aprobación del principio no demuestra que las rutas actuales ya lo satisfagan.

Un **recurso** es aquello que se consulta o modifica. El **entorno** permite actuar. El **workspace** delimita materiales de trabajo que requieren preparación, cambios, aislamiento o recuperación coordinados. Puede ser lógico, físico o remoto. Un borrador con revisiones propias o una copia aislada de datos pueden cumplir esa función. Una API es una vía de acceso, una conexión es una sesión y la base de producción puede ser el destino. Ninguna de esas condiciones basta por sí sola para llamar workspace al recurso. Una escritura directa e irreversible necesita autoridad y conciliación aunque no exista borrador.

**Git tiene varios papeles.** Un worktree puede preparar el área, un repositorio conservar versiones y una rama protegida actuar como destino. En otros dominios puede tener sentido identificar una base, comparar versiones o conservar un candidato. Integrar automáticamente dos cambios o revertirlos exige soporte específico. Restaurar un área previa jamás demuestra que se revirtió una publicación. Urdivo puede presentar diferencias y decisiones sin convertirse en custodio obligatorio de las versiones.

#### Contraste con el código en 12f3316

| Evidencia actual | Implicación y comprobación pendiente |
|---|---|
| [WorkspaceBackend](../../../src/agent_bus/workspaces/base.py#L11) usa ruta, rama y SHA de candidato y destino. [Direct](../../../src/agent_bus/workspaces/direct.py#L10) exige ruta y rama, identifica el área por tarea o nombre de ruta y consulta Git. | La existencia de un protocolo y dos implementaciones no demuestra independencia de Git. Contrastar con un informe versionado por su fuente y contenido. |
| [Worktree](../../../src/agent_bus/workspaces/worktree.py#L15) usa el agente como identidad. [WorktreeManager](../../../src/agent_bus/worker/worktrees.py#L70) devuelve el área existente para ese agente. | Reutilizar un directorio no acredita que su contenido corresponda al nuevo intento o a la base solicitada. Probar dos tareas del mismo agente y la misma tarea con un sustituto. |
| [Direct](../../../src/agent_bus/workspaces/direct.py#L20) observa HEAD y la rama indicada. [Worktree](../../../src/agent_bus/workspaces/worktree.py#L33) observa HEAD del área y HEAD del repositorio raíz. | Los mismos SHA pueden coexistir con contenidos locales diferentes. Comprobar cambios preparados y sin preparar, altas, bajas y una rama destino distinta de la activa. Una instantánea de referencias no es una copia restaurable. |
| [Despacho](../../../src/agent_bus/runtimes/registry.py#L81), [comando externo](../../../src/agent_bus/runtimes/external.py#L91) e [integración](../../../src/agent_bus/workflows/runner.py#L114) distinguen rutas, usan el área y relacionan revisión, pruebas y SHA. | Exigir una ruta no equivale a exigir Git. Contrastar el candidato del intento, el HEAD actual y los bytes que realmente leen las pruebas. Investigar divergencia antes de afirmar que se publicó contenido distinto. |
| [ArtifactStore](../../../src/agent_bus/core/artifacts.py#L68) conserva contenido local con huella y referencias a tarea e intento, con límite de 256 KiB en esta vía. | Reutilizable para evidencia pequeña admitida. Si la base y los archivos se pierden con la máquina, la huella no restaura los originales. Verificar recuperación separada antes de prometer portabilidad. |

#### 2.4.2 Identidad, pertenencia y relaciones del workspace

**Acordada · Alternativa D.** Cuando existe un workspace, su identidad es distinguible dentro de su ámbito e independiente conceptualmente del agente, tarea, intento, ubicación y versión material. Su relación con el trabajo explica para qué se usa. Sus vínculos no conceden autoridad ni propiedad exclusiva. La identidad distingue el área. Por sí sola no garantiza que una instancia pueda seguir escribiendo.

| Alternativa | Cuándo simplifica el trabajo | Dónde aparece la ambigüedad |
|---|---|---|
| A · Identidad por agente | Un participante conserva herramientas y directorio entre sesiones. | El mismo agente aborda dos tareas con bases distintas. Al cambiar de agente se pierde la pista del área si solo se consulta al nuevo titular. |
| B · Identidad por tarea | Facilita el relevo sobre un único borrador. | Dos soluciones paralelas para la misma tarea necesitan distinguir sus materiales mutables. Incorporarla a un objetivo tampoco debería trasladar ni exponer sus materiales automáticamente. |
| C · Identidad por intento | Conviene para ejecuciones aisladas y efímeras. | Un intento puede necesitar varias áreas. Retomar un borrador en otro intento exigiría copiarlo o conservar una relación con el anterior. |
| **D · Identidad propia cuando hay un área que distinguir** | Permite que cambien los participantes, que varios intentos sucesivos usen un área y que una tarea tenga alternativas independientes. | Mantener relaciones caducadas puede atribuir un cambio al intento equivocado. Una identidad estable tampoco prueba que siga siendo seguro escribir. |

**Identidad lógica y materialización.** El área lógica identifica la continuidad que se gestiona. Una instancia identifica dónde y sobre qué recursos se materializa esa continuidad en una ocasión concreta. La versión identifica el contenido observado. Dos instancias pueden partir de la misma versión y una instancia puede contener versiones sucesivas. Ni una ruta reutilizada ni una huella de contenido distinguen necesariamente las instancias.

**Cuándo distinguirlas.** Si se puede restaurar en otra máquina y la anterior puede reaparecer, distinguir ambas materializaciones y su procedencia es necesario para atribuir cambios tardíos. Si existe una sola instancia inequívoca, basta la referencia estable del proveedor. Otra alternativa simple es identificar cada reconstrucción como área sucesora y enlazarla al corte y trabajo de origen. Evita mantener dos identificadores permanentes, aunque obliga a reconstruir la continuidad mediante esas referencias. Ninguna opción resuelve por sí sola la exclusión de escritores. No se exige una entidad por instancia.

**Relaciones mínimas.** Debe poder determinarse, cuando importe, quién creó o utilizó el área, qué continuó o sustituyó, de qué versión derivó, qué compartió, dónde se bifurcó y sobre qué materiales se verificó el resultado. Pueden bastar asignaciones, intentos, referencias y evidencias existentes. Estas preguntas no prescriben un grafo universal.

- **Pertenencia y acceso.** El proyecto delimita el ámbito de coordinación. El trabajo explica para qué se utiliza el área, el intento identifica la ejecución que la utilizó, el participante responde por sus actuaciones y las referencias materiales identifican lo leído o producido. El custodio real puede ser externo. Registrar un vínculo no concede permisos de lectura, escritura, transferencia o destrucción.
- **Continuación autorizada.** Cambiar de participante no obliga a cambiar de área. Un traslado o recuperación puede conservar la identidad lógica si se acredita el origen, se distingue la nueva instancia cuando corresponda y se pueden impedir o contener actuaciones incompatibles de las anteriores. Mientras quede una vía incierta de interferencia, preservar lo recuperado y aplazar la escritura afectada. El mecanismo concreto queda abierto en 2.4.3.
- **Bifurcación y retorno.** Una estrategia independiente desde el mismo corte recibe identidad distinguible y conserva la relación con su origen. Una instancia antigua que reaparece no recupera por ello la responsabilidad vigente. Sus cambios pueden preservarse y compararse como materiales alternativos con autoría propia, sin sobrescribir ni incorporar automáticamente nada al trabajo vigente. La bifurcación automatizada sigue siendo futura.
- **Cambio de objetivo.** Vincular una tarea independiente a un objetivo conserva tarea e historial según 1.2. Reevaluar finalidad, acceso y conservación de los materiales antes de compartirlos. La nueva relación no transfiere custodia por sí misma.

**Prueba que discrimina las alternativas.** Desde una misma versión, A y B producen candidatos distintos para la misma tarea. C sustituye a A y, al mismo tiempo, A recibe otra tarea con una base diferente. Debe poder responderse qué puede abrir C, qué produjo cada intento y qué versión se revisó sin heredar acceso a B ni reutilizar los cambios de A en su nueva tarea. Si las referencias actuales bastan, conservarlas.

##### Caso de contraste · Implementación de Odoo

**Criterio de composición.** Un área lógica puede agrupar o referenciar recursos heterogéneos sin absorber sus identidades, autoridades, retención ni garantías de recuperación. Mantener una referencia al recurso suele bastar si solo se utiliza como entrada o destino. Considerar un área independiente cuando su preparación, aislamiento, recuperación o reutilización requiera gestionar una continuidad propia, por ejemplo una copia de pruebas que se restaura y reasigna entre varios ensayos. Tener otro proveedor o ciclo de vida no basta por sí solo.

En Odoo, un entorno desechable por prueba favorece agrupar las referencias al código, datos y archivos del ensayo. Si varios trabajos reutilizan una base de pruebas preparada y verificable, gestionar esa área por separado evita ligar su vida a cada checkout, a costa de tener que comprobar compatibilidad y acceso en cada asociación. Decidirlo por caso. La tabla conserva las fronteras de responsabilidad.

| Elemento | Papel en el ejemplo | Qué necesita conocer Agent Bus cuando sea pertinente |
|---|---|---|
| Código Git | El checkout editable forma parte del área. El repositorio de origen y la rama de publicación pueden ser recursos externos. | Base, cambios preservados, candidato y relación con intento y destino. |
| PostgreSQL y filestore | La copia de pruebas y sus archivos asociados pueden ser materiales del área lógica aunque los sirvan sistemas separados. El servidor, la fuente original y producción conservan sus propios controles. | Referencias autorizadas a una base y un filestore compatibles, procedencia, corte y comprobación de correspondencia. |
| Configuración y dependencias | La configuración no secreta y la descripción de versiones contribuyen a reconstruir. El runtime instala, inicia procesos y aplica límites. Los repositorios de paquetes pueden ser externos. | Versión o huella de la configuración y dependencias pertinentes, condiciones del entorno y diferencias observadas. |
| Entorno de pruebas | El runtime administra procesos, herramientas y recursos temporales. Las entradas de prueba y cambios que deban sobrevivir pertenecen a los materiales preservables. | Qué se probó, con qué entorno, sobre qué materiales, quién lo observó y con qué resultado. |
| Secretos | El custodio externo resuelve acceso para la identidad vigente. El runtime utiliza solo la credencial autorizada para esa ejecución. | Referencia autorizada cuando sea admisible, finalidad y decisión de acceso. Excluir valores y credenciales heredadas de la recuperación. |
| Evidencias | Informes y resultados pueden originarse en el área y conservarse en un almacén autorizado independiente. | Afirmación, versión evaluada, procedencia, integridad, localización y límites de retención. |

**Contraejemplo.** Si dos alternativas usan worktrees distintos y la misma base de pruebas mutable, una actualización del módulo puede cambiar el esquema o los datos que observa la otra. Si comparten el filestore, incluso restaurar bases separadas puede dejar interferencias. Duplicar dependencias inmutables autorizadas tampoco garantiza un ensayo mejor. La decisión 2.4.2 exige distinguir las relaciones. El régimen concreto de acceso sigue abierto.

#### 2.4.3 Aislamiento, compartición y concurrencia

**En discusión.** ¿Dónde exigir separación efectiva cuando cambian los participantes? El riesgo depende de qué puede leer, modificar o afectar cada uno, incluso mediante procesos ya iniciados. Un área lógica distinta puede apuntar a la misma base, archivos, cola o destino. Una reserva vencida tampoco acredita que cesó el escritor original.

| Alternativa | Qué ofrece | Límite que debe contrastarse |
|---|---|---|
| A · Copia completa por intento | Simplifica el razonamiento sobre materiales que sí se copian. | Puede duplicar datos sensibles y costes. No separa destinos, credenciales o procesos que sigan compartidos. |
| B · Área común con coordinación de accesos | Evita copias y admite colaboración deliberada. | Una reserva cooperativa no impide escrituras directas. Dos lecturas autorizadas pueden observar versiones diferentes durante una actualización. |
| **C · Aislamiento según recurso y actuación** | Compartir lo autorizado y estable. Separar o controlar los accesos incompatibles allí donde se produce el efecto. | Exige identificar los recursos reales. Si no se conoce una dependencia crítica, separar el conjunto afectado o suspender la actuación que necesita esa garantía. |

**Criterio propuesto para probar C.** Compartir una base inmutable solo tras comprobar acceso, versión, integridad y aplicabilidad. Una vista de solo lectura de datos mutables requiere una versión estable si se comparan ensayos. Para escrituras, distinguir cambios independientes, edición colaborativa con detección de conflictos y cambios que exigen exclusión o copias separadas. Incluir interferencias indirectas, como un proceso anterior que conserva acceso al filestore. Permitir una lectura sin autorizar escritura tampoco implica que el contenido pueda divulgarse a otro participante.

**Caso decisivo.** Claude reaparece tras el relevo y puede editar su copia antigua. Si los cambios quedan confinados allí y no pueden alterar datos, archivos, candidato, decisiones ni efectos vigentes, esa edición local no interfiere. Si conserva una vía de escritura sobre un recurso compartido, distinguir entre una orden rechazada por el bus y la capacidad física de actuar. Una alternativa es restaurar recursos independientes para Codex. Si ninguna vía satisface la garantía, detener el paso conflictivo y continuar solo con trabajo seguro.

**Evidencia actual.** [Transferir titularidad](../../../src/agent_bus/core/tasks.py#L679) registra el cambio y su auditoría. [Reservar una ruta](../../../src/agent_bus/core/locks.py#L73) coordina solicitudes por clave y vencimiento. [El modelo de seguridad](../../../SECURITY.md#L23) delimita el control real entre procesos del mismo usuario. Ninguno de esos hechos demuestra por separado exclusión en PostgreSQL, filestore o destino. El [primer ensayo vertical propuesto](07-validacion.md#relevo-de-claude-a-codex-en-odoo) exige comprobar ambas vías y documentar las garantías ausentes.

#### Agenda pendiente de 2.4.3 a 2.4.8

| Subdecisión | Preguntas reservadas para discusión |
|---|---|
| **2.4.3 · Aislamiento y concurrencia** | Resolver el criterio anterior y contrastar una instancia que reaparece. Mantener la bifurcación automática como posibilidad futura con restricciones y consumo atribuibles a cada alternativa. |
| **2.4.4 · Preservación y coherencia** | ¿Cómo relacionar estado operativo, contexto semántico, materiales, versiones, evidencias y operaciones pendientes? Comparar un punto compuesto con referencias consistentes entre mecanismos independientes. Detectar memoria adelantada o atrasada y acotar las pérdidas. No presuponer transacciones distribuidas. |
| **2.4.5 · Transferencia y reconstrucción** | Recuperar es recobrar materiales preservados. Reconstruir es preparar un entorno equivalente para continuar. Reproducir exige restablecer las condiciones relevantes de la ejecución que se contrasta. Determinar qué equivalencia requiere cada propósito y combinar garantías operativas, materiales, ambientales, remotas y verificables. Contrastar una dependencia compatible para continuar pero inadecuada para reproducir una prueba. |
| **2.4.6 · Resultados, candidatos y versiones** | ¿Cómo comparar candidatos de estrategias bifurcadas preservando origen, restricciones, evidencia y versión exacta? Diferenciar el borrador posterior de una entrega ya evaluada y preservar las razones de rechazo. |
| **2.4.7 · Economía, retención y retirada** | ¿Qué conviene conservar o reconstruir y quién autoriza retirar el área? Evaluar dependencias compartidas, copias únicas, retención y excepciones. Contrastar objetivos de pérdida y tiempo de recuperación con coste de continuidad de 1.3 y la [investigación económica](09-investigacion-persistencia.md). |
| **2.4.8 · Efectos externos** | ¿Qué debe conciliarse si se restaura un corte anterior a una operación externa? Comprobar destino y autoridad antes de repetir o compensar. Restaurar materiales no restaura el estado del destino. |

Los [escenarios materiales](08-decisiones.md#escenarios-para-workspace-y-git) quedan pendientes. Dentro de esta frontera solo 2.4.1 y 2.4.2 están acordadas. El estudio del [coste de aislamiento](09-investigacion-persistencia.md#economía-del-aislamiento) se reserva para 2.4.7.

#### Fronteras posteriores del punto 2

Orden de discusión propuesto, sin aprobación anticipada. Las dos matrices siguientes mantienen las responsabilidades, dependencias, garantías, fallos y pruebas por componente.

| Frontera | Pregunta que discrimina las alternativas |
|---|---|
| 2.4 · Workspace y Git | Naturaleza e identidad acordadas. En revisión el aislamiento efectivo por recurso en 2.4.3. |
| 2.5 · Persistencia, memoria operativa y conocimiento externo | ¿Qué puede regenerarse y qué debe conservarse en origen? Contrastar una vista perdida con una aportación original retirada. Obsidian puede presentar el conocimiento y Ops Brain transportar referencias si se demuestra la necesidad. |
| 2.6 · Verificación, aplicación y destino | ¿Quién acredita la versión comprobada, el permiso de aplicar y el efecto cuando se pierde la respuesta? Probar un destino con consulta y otro sin ella. |
| 2.7 · Urdivo, otros clientes y dominio | ¿Qué debe seguir funcionando al cerrar Urdivo o cambiar de metodología? Contrastar la misma decisión desde otro cliente sin introducir reglas de Codec u Odoo en el núcleo. |

#### Matriz de responsabilidades y contratos mínimos

Estas fronteras distinguen funciones que una persona o un módulo pueden reunir. **Requiere** expresa una condición para cumplir la responsabilidad descrita. **Opcional** puede volverse indispensable por política del encargo. Los contratos son intercambios observables. No prescriben tablas, servicios ni tipos nuevos.

| Componente | Función y límite | Fuente de autoridad | Interacción mínima | Requiere / opcional |
|---|---|---|---|---|
| 01 · Agent Bus | Admite, rechaza o escala transiciones y conserva el historial. No certifica la verdad de una entrega. | Estado de coordinación registrado por proyecto bajo autoridad delegada. | Recibe actor, trabajo, acción y precondiciones. Devuelve decisión motivada y referencia recuperable. | Requiere identidad, reglas y estado durable para mutar. Opcionales inferencia, lanzamiento e interfaz gráfica. |
| 02 · Agente | Resuelve, investiga o revisa dentro del encargo. No se concede permisos. | Autoría de sus afirmaciones y observaciones. La aceptación compete al delegado habilitado. | Recibe alcance, criterios y límites. Entrega resultados, fuentes, dudas y pendientes atribuibles al intento. | Requiere contexto suficiente y capacidad para el encargo. Opcionales sesión previa y herramientas particulares. |
| 03 · Coordinador | Propone, organiza y decide dentro de su mandato contextual. | Autoría del plan y decisiones dentro de su mandato expreso. | Identifica la facultad ejercida, el ámbito y el estado de partida. Recibe resolución y conserva el motivo. | Requiere mandato para actuar y estado vigente. Opcionales planificador automático y modelo. |
| 04 · Harness | Conduce la interacción con un agente, compone entradas y traduce respuestas. No decide titularidad ni acredita aislamiento. | Registro de lo enviado y recibido por ese canal, sujeto a procedencia. | Consume contexto autorizado y capacidades. Devuelve eventos, salidas, uso observado y errores vinculados. | Requiere protocolo compatible. Opcionales CLI concreta, sesión persistente y caché. |
| 05 · Runtime | Inicia u observa ejecución y solicita su detención según capacidades. No declara aceptado el trabajo. | Hechos del ciclo de vida que el entorno puede observar. | Vincula intento con ejecución. Distingue solicitud, arranque observado, terminación y estado desconocido. | Requiere acceso al ejecutor para controlarlo. Opcionales proceso local, telemetría de cuota y workspace de archivos. |
| 06 · Workspace | Delimita materiales de trabajo y conserva cambios según política. No transfiere autoridad al ocupante. | Contenido observado en un área y momento concretos. | Abrir base, identificar cambios, preservar lo recuperable y confirmar antes de limpiar. | Requiere soporte accesible y protección acorde al riesgo. Opcionales Git y directorio por agente. |
| 07 · Persistencia | Conserva y recupera registros y bytes. No decide validez de negocio. | Valores confirmados bajo las garantías de cada soporte. El significado corresponde al dominio. | Escribir con condición, leer por identidad o versión y distinguir ausencia, conflicto y fallo. | Requiere durabilidad y consistencia adecuadas a cada operación. Opcionales motor específico, réplica e índice adicional. |
| 08 · Memoria operativa | Prepara continuidad y preserva aportes originales. No cambia permisos ni sustituye comprobaciones. | El estado gobierna obligaciones, el autor responde por su nota y cada evidencia respalda solo su afirmación. La vista derivada es regenerable. | Recibe responsabilidad, acceso y presupuesto. Devuelve mínimo crítico, lagunas y referencias vigentes autorizadas. | Requiere fuentes conservadas y reglas de acceso. Opcionales Markdown físico, caché e inferencia auxiliar. |
| 09 · Conocimiento externo | Aporta procedimientos y conocimiento reutilizable. No impone instrucciones por aparecer en una búsqueda. | El custodio publica, versiona y retira. El proyecto determina aplicabilidad. | Resolver referencia, versión, origen, alcance y vigencia con acceso autorizado. | Requiere fuente identificable cuando se invoca. Opcionales bóveda, buscador y Ops Brain. |
| 10 · Git | Identifica objetos, bases e historial y actualiza referencias bajo sus reglas. No acredita aceptación ni conserva automáticamente cambios locales. | Objetos del repositorio y valor observado de cada referencia en su origen. | Leer base y candidato, comparar, actualizar con precondición cuando proceda y releer destino. | Requiere repositorio para trabajo Git. Opcionales remoto y worktree adicional. |
| 11 · Urdivo | Presenta colaboración, diferencias y acciones humanas. No mantiene una segunda titularidad operativa. | Preferencias y vistas propias. La decisión pertenece al actor identificado y su registro operativo al bus. | Leer vista autorizada, enviar intención atribuida sobre versión conocida y consultar resolución. | Requiere una vía autenticada para operar sobre el bus. Opcionales sesiones de agente y acceso directo a herramientas. |
| 12 · Destino externo | Aplica o rechaza un cambio real. No decide por ello el cumplimiento del objetivo. | Estado efectivo del recurso y recibos emitidos bajo sus propias reglas. | Recibe acción autorizada, recurso, versión y correlación. Expone recibo o lectura de comprobación si dispone de ellos. | Requiere vía autorizada de aplicación. Opcionales deduplicación nativa, consulta por operación y reversión. |

Git puede ser además un destino cuando se actualiza una rama protegida. Un workspace puede contener un repositorio. Esas coincidencias no convierten una reserva del bus en protección del sistema de archivos. Una regla de Odoo puede ser obligatoria para un encargo de Codec aunque carezca de sentido en el núcleo general.

#### Garantías, sustitución y contraste con el repositorio

La primera columna de comportamiento indica el máximo exigible **cuando se controla la vía indicada**. Las pruebas son propuestas pendientes. La última columna identifica mecanismos presentes y la distancia que queda por demostrar en la revisión `12f3316`. El [inventario](01-estado.md) y las [fichas de garantías](06-garantias.md) delimitan las rutas comprobadas.

| Componente | Garantía condicionada | Si falta o se sustituye | Prueba de independencia propuesta | Lo que existe y brecha |
|---|---|---|---|---|
| 01 · Agent Bus | Puede impedir transiciones inválidas por vías gobernadas. El límite local está en [SECURITY](../../../SECURITY.md#L23). | Sin estado fiable, suspender cambios de autoridad y nuevas acciones protegidas. Reconciliar lo que ya estaba en curso. | Sin modelo ni ejecutor, dos clientes intentan reclamar la misma tarea. Solo uno obtiene titularidad y ambos consultan el resultado tras reiniciar. | [Reclamación y transferencia](../../../src/agent_bus/core/tasks.py#L373) y [operaciones compactas](../../../src/agent_bus/core/coordination.py#L161) son reutilizables. Falta demostrar equivalencia en todas las rutas y sesiones. |
| 02 · Agente | Puede aportar evidencia identificable. Su declaración de éxito requiere contraste. | Conservar autoría previa, revisar permisos y efectos pendientes antes del relevo. | Otro participante retoma sin conversación, demuestra el siguiente paso y se abstiene ante un efecto incierto. | [Entrega compacta](../../../src/agent_bus/core/coordination.py#L229) y [evidencia](../../../src/agent_bus/core/evidence.py#L72) aportan referencias. Queda medir suficiencia y distinguir declaración de comprobación. |
| 03 · Coordinador | Puede producir un plan inspeccionable. El bus vuelve a evaluar elegibilidad. | Mantener asignaciones válidas y dejar nuevas decisiones a otro delegado habilitado. | Plan humano y automático reciben el mismo rechazo ante una dependencia incumplida. | [Planner](../../../src/agent_bus/planning/base.py#L15) admite separación. [Instrucciones](../../../src/agent_bus/core/instructions.py#L11) fija proveedores y roles en una ruta. [WorkflowRunner](../../../src/agent_bus/workflows/runner.py#L21) reúne selección, reclamación y lanzamiento. |
| 04 · Harness | Puede limitar lo que envía por su canal y distinguir error de respuesta vacía. | Renovar sesión, invalidar enlaces caducados y reconstruir contexto desde el trabajo. | Cambiar cliente sin perder una restricción antigua ni incluir una decisión sustituida. | [AgentRunner](../../../src/agent_bus/worker/runner.py#L119) prepara el prompt con tres decisiones recientes y también gestiona sesiones y procesos. Falta demostrar selección por vigencia y responsabilidad. |
| 05 · Runtime | Puede atestiguar lo que supervisa. Cancelar un proceso no revierte efectos externos. | Si se pierde contacto, consultar antes de relanzar. Aislar el intento anterior si aún puede escribir. | Simular pérdida de respuesta tras el arranque. El reemplazo evita una segunda ejecución peligrosa. | [Protocolo](../../../src/agent_bus/runtimes/protocol.py#L53) común. [Native](../../../src/agent_bus/runtimes/native.py#L22) registra el intento y [External](../../../src/agent_bus/runtimes/external.py#L40) además lanza un proceso. El retorno de `start` por sí solo resulta insuficiente. |
| 06 · Workspace | Solo puede recuperar material preservado. El aislamiento depende de controles efectivos del entorno. | Retener el área o marcar la pérdida antes de reconstruir. Evitar limpieza destructiva. | Cortar con un archivo modificado y otro nuevo sin commit. Comparar bytes al reabrir y bloquear publicación si falta alguno. | [Contrato](../../../src/agent_bus/workspaces/base.py#L10) y [worktree](../../../src/agent_bus/workspaces/worktree.py#L12) usan rama y SHA. HEAD resulta insuficiente para esos cambios. |
| 07 · Persistencia | Puede proteger una transacción dentro de su alcance. Los archivos y la base tienen fallos independientes. | Bloquear confirmaciones dudosas y contrastar registros con contenido antes de declarar recuperación. | Interrumpir entre escritura de bytes y registro. Detectar huérfanos y referencias rotas tras restaurar sin cambiar motor. | [SQLite](../../../src/agent_bus/reputation/database.py#L220) y [artefactos locales con huella](../../../src/agent_bus/core/artifacts.py#L69) ya separan datos y contenido. Falta probar recuperación conjunta. |
| 08 · Memoria operativa | Puede mostrar fuentes y huecos. Ningún resumen recupera una observación jamás preservada. | Regenerar lo derivado, señalar originales perdidos y detener solo el paso que los requiere. | Rehacer la vista sin caché ni modelo auxiliar, con revocación, resultado negativo y operación incierta. | [Decisiones](../../../src/agent_bus/core/decisions.py#L14) y [cursor de eventos](../../../src/agent_bus/core/events.py#L166) aportan historia. Avanzar un cursor no preserva el workspace ni prueba que el contexto sea suficiente. |
| 09 · Conocimiento externo | El custodio controla la publicación. El consumidor debe comprobar vigencia y acceso. | Usar una versión conservada solo si sigue autorizada y aplicable. Suspender el paso dependiente si es imprescindible. | Desconectar la bóveda y retirar una regla. Sigue una tarea ajena y se bloquea el uso de la regla retirada. | [Configuración de proyecto](../../../src/agent_bus/core/bus.py#L1681) y referencias permiten aportar contexto. Falta verificar retirada y procedencia entre sistemas. [Ops Brain](02-ops-brain.md) queda como opción de transporte si surge necesidad entre máquinas. |
| 10 · Git | Puede comprobar identidad de contenido y cambios de referencia en el repositorio consultado. | Preservar candidato y volver a comprobar la base. Una tarea documental independiente puede seguir. | Aceptar un informe identificado por huella sin repositorio y rechazar una integración cuya base cambió. | [Integración del flujo](../../../src/agent_bus/workflows/runner.py#L98) consulta Git y usa evidencia ligada al SHA. Queda demostrar la ruta equivalente para un entregable ajeno a Git. |
| 11 · Urdivo | Puede presentar la última respuesta conocida e indicar su antigüedad. | Si se cierra, consultar por otra vía con identidad propia. Al volver, refrescar antes de reenviar. | Cerrar la interfaz tras una decisión, leerla por otra vía y rechazar una acción desde una vista obsoleta. | [HTTP](../../../src/agent_bus/core/bus.py#L786) y [MCP](../../../src/agent_bus/mcp/server.py#L493) ofrecen entradas. No se identificó adaptador nominal en el Python de Agent Bus. Esta propuesta no evalúa la implementación interna de Urdivo. |
| 12 · Destino externo | Solo su control de escritura impide acciones por vías alternativas. La deduplicación depende de su contrato. | Si se pierde la respuesta, consultar el efecto. Sin prueba suficiente, mantenerlo incierto y escalar antes de repetir. | Simular aplicación con respuesta perdida y luego un destino sin consulta. Exigir un único efecto comprobado en el primero y bloqueo del reintento ciego en el segundo. | [BranchIntegrator](../../../src/agent_bus/worker/integrator.py#L489) contempla integración realizada con reconciliación pendiente. Faltan garantías específicas para cada otro destino. |

#### Pruebas de independencia de 2.1 pendientes de ejecución

**Primer recorrido.** Una persona encarga un informe, otra entrega una versión identificada y un revisor autorizado comprueba la fuente y registra su veredicto. Deshabilitar lanzamiento automático, proveedor, Git y Urdivo. Deben seguir disponibles identidad, criterios, evidencia, decisión y recuperación. Repetir con actor sin permiso y exigir rechazo. Si falla por una dependencia incidental, localizar primero la ruta concreta. Las [dependencias de instalación](../../../pyproject.toml#L24) pueden seguir siendo obligatorias en el paquete actual aunque un recorrido no utilice el servicio correspondiente.

**Segundo recorrido.** El mismo encargo exige ahora publicación. Si el destino deja de responder tras recibirla, el bus conserva la entrega y la autorización por separado del efecto desconocido. El relevo puede revisar las fuentes. Para volver a publicar necesita esclarecer la operación anterior o contar con una garantía de repetición segura y autoridad vigente. Así se comprueba la continuidad parcial de 1.3.

El recorrido combinado detecta acoplamiento. Para identificar la causa, repetir desde una referencia funcional retirando una dependencia cada vez. Conservar identidad, decisión, versión, evidencia y registro de denegaciones en cada comparación.

| Condición | Resultado exigible y control negativo |
|---|---|
| Solo personas | Encargar, entregar, comprobar y aceptar sin agente de IA. Rechazar al actor sin mandato. |
| Sin proveedores de IA | Un procedimiento determinista prepara contexto y comprueba una huella sin llamadas a modelos. Dejar pendiente el juicio que realmente requiera interpretación. |
| Sin runtime administrado | Recibir y verificar una entrega externa con identidad propia. No atribuir al bus arranque, supervisión ni cancelación. |
| Sin Urdivo | Consultar y resolver desde otro cliente autorizado. Una vista antigua no debe sobrescribir la decisión al reconectar. |
| Sin Git | Verificar un informe por contenido y versión de entrada. Detectar sustitución de sus bytes. Una integración Git específica sigue dependiendo de Git. |
| Pérdida de contacto externo | Cortar tras despachar y repetir tras aplicar con respuesta perdida. Mantener el inicio o efecto desconocido según el caso. Permitir revisión independiente, impedir la repetición peligrosa y conciliar un acuse tardío sin reactivar al titular anterior. |

Estas pruebas evalúan independencia funcional. Se posponen un sistema general de plugins, un segundo motor y servicios separados. La [investigación sobre recuperación económica](09-investigacion-persistencia.md) conserva su propio criterio de entrada.

## Cómo delegar sin revisar cada movimiento

1. **Delegar por riesgo.** Para un análisis simple bastan asunto, responsable, alcance, criterio observable y condición de parada. El propio operador puede aceptar la respuesta. Si el objetivo requiere coordinación, añadir dependencias, capacidades, fuentes, recursos en conflicto y forma de entrega. Para una escritura sensible exigir además límite, versión, destino, verificador, autoridad y modo de recuperación.
2. **Comprobar elegibilidad para la acción.** El operador delega una responsabilidad. El proyecto comprueba identidad, capacidad, responsabilidad, autoridad, disponibilidad e independencia. La acción efectiva debe estar simultáneamente dentro de lo delegado, lo que permite la identidad vigente, la política del proyecto y lo que el entorno y el destino hacen cumplir. Un mensaje o una sugerencia del modelo carece de facultad para ampliar cualquiera de esos límites.
3. **Comprobar en el momento adecuado.** Al asignar, comprobar elegibilidad. Antes de ejecutar, volver a evaluar dependencias, titularidad, vigencia, recursos y límites. Antes de aplicar, comprobar la decisión sobre la versión y el destino actuales. Una asignación anticipada puede reservar responsabilidad sin habilitar ejecución. Un fallo de comprobación sensible bloquea la acción.
4. **Registrar cambios explicables.** Para cada transición crítica preservar proyecto, tarea, actor efectivo, operación, intento cuando exista, origen, instante, cambio observado, motivo, regla aplicada y referencias de prueba. Los datos de consumo llevan fuente y cobertura. Evitar secretos, conversaciones privadas y razonamiento interno. El historial útil debe resistir la rotación de avisos y la expiración de sesiones.
5. **Limitar autonomía y permitir salida.** Plazo, número de reintentos y gasto controlable definen cuándo parar. Una excepción cambia el alcance solo por decisión de quien tiene autoridad. Al revocar, bloquear las acciones mediadas que dependan de la facultad retirada, solicitar la detención del trabajo afectado cuando corresponda y comprobar el efecto. Si no se puede confirmar la parada, la incertidumbre permanece visible.

Un coordinador distribuye y vigila. Un investigador puede leer sin editar. Un ejecutor entrega, un revisor juzga y un verificador comprueba criterios contra la fuente. El aplicador tiene acceso al destino. Son responsabilidades relativas a cada encargo. En bajo riesgo se pueden combinar. En alto riesgo, separar los controles que se quieran considerar independientes, incluidos credenciales, herramienta y fuente de evidencia. Dos identificadores distintos bajo el control del mismo autor ofrecen independencia limitada.

## Modelo de dominio mínimo

La primera columna clasifica **D** para conceptos que necesita el usuario del dominio, **T** para mecanismos técnicos y **E** para recursos cuya autoridad principal es externa. Las identidades y reglas de las columnas centrales expresan el diseño propuesto. La última columna distingue soporte existente y vacíos. Cada clave local se interpreta dentro del proyecto. El inventario inicial de 26 conceptos se amplía con Plan, Result, Operation y Effect. Las definiciones acordadas en 1.2 prevalecen sobre las propuestas de representación.

### Encargo, participación y autoridad

| Concepto | Identidad, responsabilidad y relaciones | Quién manda, ciclo de vida y regla de cambio | Persistencia actual y ajuste |
|---|---|---|---|
| Operador · D | Persona identificable responsable del objetivo y sus excepciones. | El dueño del proyecto designa y revoca autoridad. Una delegación conserva su origen. | Sesiones y decisiones aportan indicios. El rol administrativo técnico no acredita presencia humana. |
| Espacio de trabajo · T | Referencia de entorno asociada al intento y al recurso real. | El entorno prepara, aísla, conserva la salida y retira la copia cuando sea seguro. No destruir la única evidencia. | `workspace_ref` y adaptadores de workspace. Una ruta puede carecer de sentido en otra máquina. |
| Proyecto · D | `project_id` delimita identidades, trabajo y recursos. | El administrador crea, mantiene y archiva. Toda consulta debe respetar el ámbito. | `project_metadata` y base de proyecto. Proteger también archivos y acceso local. |
| Objetivo · D | Identidad estratégica, requisitos revisables y aceptación propia. | La autoridad competente resuelve cambios de finalidad y alcance. | Texto del plan e instrucciones. Falta un ciclo independiente y verificable de aceptación del objetivo. |
| Plan · D | Estrategia y revisión vinculadas a requisitos. | El coordinador propone cambios dentro de límites. Mantener historial. | [TaskBreakdownPlan](../../../src/agent_bus/orchestrator/schema.py#L42) versiona el formato. [La publicación](../../../src/agent_bus/orchestrator/hermes.py#L212) envía tareas y clave de operación. |
| Tarea · D | `task_id` une objetivo, titular, criterios y resultados. | Responsable avanza dentro de reglas del hub. Conservar identidad al bloquear, corregir o reasignar. | `tasks` y [Task](../../../src/agent_bus/types.py#L87). La aceptación depende de la evidencia requerida. |
| Dependencia · D | Par de tareas y condición que habilita el paso siguiente. | El responsable del plan la define. El hub valida referencias, ciclos y vigencia antes del avance. | `depends_on`. Cuando importa la aceptación, comprobarla además del cierre previo. |
| Agente · D | `agent_id` identifica a un participante elegible con perfil. | El proyecto admite o retira al participante. Conectarse y desconectarse solo modifica presencia. | `registered_agents` y registro activo. Mantener atribución histórica. |
| Identidad · D | Sujeto autenticado, proyecto y procedencia vinculados a una sesión. | La autoridad de credenciales emite, rota y revoca. Un nombre en el cuerpo no autentica. | Principal y `sessions`. Verificar también la identidad usada en destino. |
| Rol · D | Función relativa al encargo, por ejemplo revisor de una versión. | El delegante habilitado asigna y retira. Comprobar incompatibilidades por trabajo. | Rol de sesión, coordinador y titular de tarea tienen alcances diferentes. |
| Capacidad · D | Habilidad requerida y declarada para elegir candidatos. | El agente declara, el proyecto valida o retira y el selector filtra. Una declaración no autoriza. | `requirements`, `agent_route_profiles` y selección registrada. |
| Permiso · D | Sujeto, acción, recurso, ámbito y vigencia para producir un efecto. | La autoridad concede o revoca. El hub y el destino lo comprueban al actuar. Solo puede delegarse dentro del límite recibido. | Controles por ruta y rol. Falta equivalencia general para acciones sensibles. |
| Asignación · D | Relación de tarea, participante y periodo de titularidad. | Asignar, reclamar, devolver o reasignar con titular esperado. Un antiguo titular no debe cerrar el trabajo del nuevo. | `owner`, operaciones y auditoría. Revalidar en toda escritura crítica. |
| Intento · D | `attempt_id` identifica un intento de tarea en un entorno. | El ejecutor informa y el hub concilia. Un intento puede concluir, fallar o quedar incierto. Una corrección real requiere distinguirse del intento previo. | `runtime_attempts`. Se reprodujo una reutilización indebida en el [primer caso](01-estado.md). |
| Resultado · D | Salida identificable con procedencia y contexto. | El productor identifica la salida. Cada consumidor evalúa las afirmaciones que necesita. | [RuntimeResult](../../../src/agent_bus/runtimes/protocol.py#L43) registra desenlace, SHA y referencias. La representación general queda abierta. |
| Operación · D | Intención identificada, contenido y ámbito. | El solicitante debe tener autorización al actuar. La respuesta perdida exige consulta previa. | [Coordinación](../../../src/agent_bus/core/coordination.py#L161) comprueba clave y huella dentro de la sesión. |
| Efecto · E | Cambio externo y referencia comprobable en destino. | El destino acredita el cambio. El bus registra observaciones y discrepancias. | [Ejemplo Git](../../../src/agent_bus/worker/integrator.py#L489) con publicación que requiere conciliación. |
| Sesión · T | `session_id` liga una credencial temporal al sujeto del proyecto. | El emisor crea y revoca, el tiempo limita. Renovar no transfiere reservas ni concede permisos de terceros. | `sessions`. El proceso de ejecución y la sesión de autenticación tienen vidas distintas. |

### Recursos, confianza y economía

| Concepto | Identidad, responsabilidad y relaciones | Quién manda, ciclo de vida y regla de cambio | Persistencia actual y ajuste |
|---|---|---|---|
| Mensaje · D | Identificador, remitente, destino y relación con el hilo o tarea. | Remitente envía, destinatario recibe y responde. Repetir entrega conserva origen. Leer no implica ejecutar. | `inbox`, estado de entrega e idempotencia. El texto es dato no confiable. |
| Evento · T | Cursor y ámbito de un cambio observable. | El hub emite, el cliente consume y puede perder el cursor. Ante una laguna releer el estado. | `event_log` y `event_state` con retención limitada. Auditoría y eventos tienen propósitos diferentes. |
| Recurso · D | Objeto y ámbito de conflicto, físico o lógico. | El dueño del recurso y su adaptador delimitan acceso. Resolver identidad antes de reservar. | Rutas normalizadas con ámbitos de copia o proyecto. No generalizar exclusión a otros sistemas. |
| Reserva · D | Recurso, sesión, adquisición y vencimiento. | El titular renueva o libera con su identificador. Al vencer, una adquisición antigua no puede liberar la nueva. | `locks`. La exclusión física requiere controles externos. |
| Artefacto · D | Identificador y huella de una salida con productor y tarea. | El autor publica otra versión para modificar. El almacén protege y comprueba bytes antes de reutilizar. | `artifacts` y archivos separados. Conciliar referencias perdidas y contenidos huérfanos. |
| Evidencia · D | Afirmación comprobada, versión, método, entorno, productor y resultado. | El verificador registra éxito o fallo. Conservar el original, sustituir la conclusión al cambiar sus supuestos. | `task_evidence`, referencias y auditoría. Registrar procedencia y grado de independencia. |
| Revisión · D | Veredicto identificado de un revisor sobre una versión de tarea. | El revisor acepta o pide cambios. Conservar el veredicto previo ligado a su versión. | `reviews` y comprobaciones por SHA. Distinguir juicio cualitativo de prueba técnica. |
| Aprobación · D | Decisión de una autoridad para una acción, versión, destino, condiciones y vigencia. | Autorizar, denegar, expirar, revocar o consumir según alcance. No heredar permiso al cambiar el objeto. | Respuestas humanas, decisiones y veredictos cubren partes. Falta una garantía uniforme al aplicar. |
| Política · D | Regla identificable aplicable al tipo de tarea o efecto. | El operador competente establece y revisa. El hub evalúa la regla vigente y registra la usada. | `evidence_policies` y verificaciones específicas. Empezar por las condiciones comprobables actuales. |
| Presupuesto · D | Límite y unidad por proyecto o encargo, con periodo y fuente. | El operador asigna o amplía. El ejecutor reserva capacidad si puede, mide y detiene según el control real. | Límites de ejecución y observación parcial. Falta demostrar cuotas monetarias efectivas. |
| Registro de uso · D | Medición con origen e identidad de petición o intento para atribuir consumo. | El recolector registra y rectifica con procedencia. Distinguir duplicado, estimación y dato faltante. | `usage_records` por tarea y agente, con cobertura desigual y sin vínculo general al intento. |
| Referencia de conocimiento · E | Fuente autorizada, versión, alcance y responsable de una regla reutilizable. | El editor externo publica, revisa y retira. El consumidor comprueba acceso y vigencia. | Enlaces de contexto, decisiones o artefactos. Conservar referencia aplicada y no duplicar el corpus. |

Base de contraste para el modelo actual en [esquema inicial](../../../src/agent_bus/reputation/database.py#L17), [migraciones de ejecución y evidencia](../../../src/agent_bus/reputation/database.py#L591), [gestión de tareas](../../../src/agent_bus/core/tasks.py), [coordinación](../../../src/agent_bus/core/coordination.py), [revisión](../../../src/agent_bus/core/reviews.py) y [consumo](../../../src/agent_bus/core/usage.py). La [matriz de invariantes](06-garantias.md) asigna pruebas y responsables a los límites que la tabla propone.

## Del intento a la decisión

[TaskStatus](../../../src/agent_bus/types.py#L79) distingue `pending`, `in_progress`, `in_review`, `done` y `blocked`. Se propone mantener separadas las preguntas sobre tarea, ejecución, aceptación y destino. El diagrama describe decisiones para un efecto sensible. Sus cajas no son nuevos valores del enumerado.

```mermaid
flowchart TD
    T["Tarea y alcance vigentes"] --> U{"¿Hay un efecto incierto?"}
    U -->|Sí| Q["Consultar el destino y conciliar"]
    U -->|No| S{"¿Es la misma operación?"}
    S -->|Sí, misma intención| R["Devolver el estado registrado sin repetir la acción"]
    S -->|Corrección autorizada| A["Nuevo intento que conserva el historial"]
    S -->|Primera ejecución| A
    A -->|Salida identificable| E["Entrega y declaración del autor"]
    A -->|Fallo sin salida| B
    A -->|Efecto incierto| Q
    Q -->|Sin respuesta fiable| B["Detener y pedir decisión"]
    Q -->|Efecto confirmado| F["Registrar lo observado y evaluar conformidad"]
    Q -->|Se descarta el efecto| B
    E --> V{"¿Revisión y pruebas exigidas válidas?"}
    V -->|Rechazo| C["Guardar motivo y reabrir para corregir"]
    C --> T
    V -->|Sí| P{"¿Regla y autorización vigentes para aplicar?"}
    P -->|Falta decisión| B
    P -->|Denegado| N["Conservar la decisión y no aplicar"]
    P -->|Sí| X["Aplicar en destino y comprobar el efecto"]
    X -->|Incierto| Q
    X -->|Confirmado| F
```

**Condiciones de lectura.** La retransmisión de una petición idéntica recupera su estado, incluso si sigue en curso o falló. Una clave repetida con un contenido diferente debe producir conflicto. El paso hacia la entrega solo se recorre si existe una salida identificable. Un fallo sin salida conserva diagnóstico y obliga a decidir si autorizar otro intento. Una corrección tampoco puede adelantarse a la conciliación de una escritura incierta. Confirmar que algo ya ocurrió no lo legitima retrospectivamente. Si ocurrió sin autoridad, se registra el incidente, se contiene y el operador decide la reparación.

**Cambio que invalida una decisión.** Si cambia el candidato, el destino, el alcance de la operación o la identidad autorizada, la aprobación anterior pierde aplicabilidad. Si cambia la base, el entorno de prueba, una fuente o la política, reevaluar qué criterio dependía de ellos. Ante duda en una acción sensible, volver a comprobar y pedir autorización. Conservar siempre quién decidió sobre qué versión y por qué. Un cambio de interfaz sin cambio del objeto ni del contexto de autoridad no exige por sí solo repetir una prueba costosa.

## Qué conserva el relevo

**Aplicación de 1.3 · Comportamiento a validar.** El relevo distingue cuatro clases de información. Preservar puede consistir en mantener una referencia verificable y accesible en una fuente autorizada. Si desaparece la única copia de un dato imprescindible, debe reconocerse la pérdida.

| Tratamiento | Ejemplos y condición |
|---|---|
| Conservar con procedencia | Propósito, requisitos y criterios vigentes, decisiones, delegación original y revocaciones, titularidad histórica, intentos, entradas y resultados relevantes, evidencia, gasto, operaciones y último efecto conocido o incierto. Respetar retención y alcance de acceso. |
| Reconstruir desde fuentes comprobables | Resumen, lista de pendientes, vista de dependencias, copia de trabajo desde una versión recuperable y contexto mínimo permitido. Si faltan cambios locales, declarar qué progreso se perdió. |
| Comprobar o adquirir de nuevo | Identidad propia, capacidades, permisos efectivos, independencia del revisor, disponibilidad de fuentes, saldo, reservas y situación real del destino. Conservar la autorización histórica permite auditarla. Usarla requiere comprobar que sigue siendo aplicable. |
| Mantener aislado | Credenciales y sesión privada del anterior participante, razonamiento interno, datos ajenos y contexto innecesario. Si una decisión indispensable solo existía en un chat, pedir que se confirme y documente. |

**Caso de prueba.** A intenta publicar una versión, pierde la respuesta y deja de responder. B tiene capacidad técnica equivalente. [Transferir la titularidad](../../../src/agent_bus/core/tasks.py#L679) deja auditoría, pero esa transacción no detiene el proceso de A ni confirma el destino.

1. Identificar la responsabilidad que se transfiere y el último punto fiable. Revalidar que B pueda ejercer ese papel sin violar separación de funciones. Un coordinador carece de autoridad automática para sustituir al aprobador humano.
2. Impedir que A pueda aplicar tarde un cambio incompatible. Si el entorno no lo garantiza, limitar B a diagnóstico o preparación aislada sin nuevos efectos compartidos.
3. Consultar la versión y el recibo en destino. Si ya ocurrió, registrar el efecto y evaluar su conformidad. Si se descarta y existe autorización vigente, permitir el avance trazable. Si persiste incertidumbre, bloquear la escritura y elevarla.
4. Distinguir continuidad completa, recuperación parcial con trabajo perdido y detención segura. La última protege la integridad pero no acredita un relevo completado. Medir tiempo, intervención humana y repetición según [D, E e I](07-validacion.md).

**Criterio acordado.** La capacidad declarada es insuficiente y la equivalencia total entre agentes restringiría sustituciones útiles. Comprobar aptitud para la próxima acción. Mientras persista una incertidumbre se admite únicamente el trabajo independiente y seguro. Los mecanismos concretos de exclusión y conciliación siguen pendientes.
