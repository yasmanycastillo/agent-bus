# Agent Bus · Fundamentos y continuidad del trabajo

**Revisión del operador · 15 de diciembre de 2026.** El operador aprobó las decisiones conceptuales 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4.1, 2.4.2, 2.4.3 y 2.4.4 con las precisiones recogidas aquí. La decisión 2.4.5 se consolida por aplicación de los principios acordados. El operador aprobó la alternativa B de 2.4.6 y la C de 2.4.7, 2.4.8, 2.5, 2.6 y 2.7. El punto 2 queda cerrado conceptualmente. El [plan experimental](11-plan-experimental.md) fue aprobado y ejecutado. Los [resultados](12-resultados-experimentales.md) esperan revisión antes de corregir o avanzar a los apartados 3 a 6. La aprobación conceptual no autoriza implementación ni adopta los [ADR pendientes](08-decisiones.md). Para comprobar el comportamiento actual véanse el [inventario](01-estado.md) y las [garantías por ruta](06-garantias.md).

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

El operador registró una [observación informal sobre el relevo de E4](07-validacion.md#observación-informal-del-relevo-de-e4). El caso ilustra la recuperación progresiva de 1.3.6. La comparación de coste y calidad de 1.3.9 sigue pendiente.

### Para el futuro manifiesto de Agent Bus

[Principio de aprendizaje continuo](../../manifiesto.md#aprendizaje-continuo)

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

**Punto 2 · Fronteras 2.1 a 2.7 aprobadas conceptualmente.** Las reglas detalladas de gobernanza quedan para el punto 3 tras el control experimental. La figura muestra vías posibles para una operación protegida.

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

**Área potencialmente descartable.** Cuando el encargo exija sobrevivir a la pérdida del área, debe ser posible retirar la original y reconstruir otra funcionalmente equivalente para la siguiente responsabilidad desde materiales preservados, referencias verificables y configuración autorizada. La equivalencia exige comprobar las propiedades pertinentes, como contenido, base, dependencias, restricciones y resultado de una comprobación de integridad. Una ruta idéntica no basta. Si la versión exacta forma parte del criterio, la mera semejanza funcional tampoco basta. No retirar deliberadamente la única copia de trabajo que se deba conservar. La retirada se rige por 2.4.7.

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

**Acordada · Alternativa C.** El aislamiento será proporcional al recurso, la actuación, el riesgo, las garantías comprometidas y el ámbito de interferencia potencial sobre otros trabajos. Considerar también dependencias indirectas, procesos ya iniciados y efectos que pueden llegar tarde. Separar workspaces o transferir la titularidad no demuestra exclusión efectiva.

**Para el futuro manifiesto**

> **La cooperación se facilita compartiendo recursos. La independencia se preserva controlando las interferencias.**

| Alternativa | Qué ofrece | Límite que debe contrastarse |
|---|---|---|
| A · Copia completa por intento | Simplifica el razonamiento sobre materiales que sí se copian. | Puede duplicar datos sensibles y costes. No separa destinos, credenciales o procesos que sigan compartidos. |
| B · Área común con coordinación de accesos | Evita copias y admite colaboración deliberada. | Una reserva cooperativa no impide escrituras directas. Dos lecturas autorizadas pueden observar versiones diferentes durante una actualización. |
| **C · Aislamiento según recurso y actuación** | Compartir lo autorizado y estable. Separar o controlar los accesos incompatibles allí donde se produce el efecto. | Exige identificar los recursos reales. Si no se conoce una dependencia crítica, separar el conjunto afectado o suspender la actuación que necesita esa garantía. |

##### Qué puede interferir y quién puede comprobarlo

Las categorías se pueden solapar. Para cada actuación sensible identificar qué otro trabajo puede verse afectado, qué condición necesita conservar y dónde se puede impedir o detectar su incumplimiento.

| Interferencia | Ejemplo | Alcance de Agent Bus | Control o verificación adicional |
|---|---|---|---|
| Material | Dos bases distintas escriben archivos en el mismo filestore. | Detectar referencias compartidas conocidas y restringir despachos incompatibles. | El entorno comprueba a qué almacenamiento apuntan realmente, protege las escrituras y permite contrastar contenido. |
| Operativa | Una automatización antigua consume la cola, cuota o capacidad del relevo. | Regular asignaciones y compromisos visibles, señalar actividad tardía y solicitar contención. | El runtime o servicio limita procesos y consumo y confirma qué sigue activo. |
| Funcional | Dos cambios en archivos distintos aplican dos veces el mismo descuento. | Exigir evidencia conjunta y suspender aceptación si falta. | Un verificador de Odoo comprueba la regla de negocio sobre la combinación exacta. El aislamiento físico por sí solo no detecta el error. |
| Externa | Dos operaciones diferentes intentan publicar el mismo efecto. | Correlacionar operaciones conocidas, comprobar autoridad y restringir reintentos. | El destino controla las vías de aplicación y aporta evidencia del efecto o de su rechazo. |

**Modalidades de uso.** La lectura compartida requiere acceso autorizado y aplicabilidad. La lectura estable añade una versión coherente durante la comprobación. La escritura exclusiva exige impedir escritores incompatibles. La escritura concurrente controlada requiere reglas de conflicto y evidencia de resolución. La modificación aislada permite divergir sin alterar la base o el trabajo ajeno. La aplicación condicionada exige comprobar permiso y precondiciones en la vía que efectúa el cambio. Estas modalidades describen necesidades combinables, sin imponer enumeraciones ni bloqueos universales.

**Estrategias abiertas.** Un objetivo puede reservar de antemano un recurso disputado (estrategia pesimista), comprobar al aplicar que la base sigue vigente (optimista), usar materializaciones independientes para ensayos y aprovechar mecanismos de concurrencia del destino. Compartir entradas inmutables autorizadas tras comprobar integridad y pertinencia. Una lectura sobre datos que cambian puede requerir una versión estable aunque el lector carezca de permiso para escribir. Si una dependencia sensible sigue sin identificar o aislar, ampliar el aislamiento, restringir la operación o suspender el paso afectado. El núcleo no puede deducir todas las dependencias ocultas de un programa.

**Autoridad obsoleta.** Antes de permitir trabajo incompatible, demostrar que las instancias anteriores ya no pueden interferir o que sus efectos quedan confinados. Si persiste incertidumbre, restringir las actuaciones expuestas y permitir las independientes. Conservar entregas tardías identificadas para evaluación separada, sin reasignar, sobrescribir ni aceptar automáticamente. La [investigación sobre exclusión efectiva](08-decisiones.md#exclusión-de-actuaciones-tardías) mantiene abiertos los mecanismos.

**Caso decisivo.** Claude reaparece tras el relevo y puede editar su copia antigua. Si los cambios quedan confinados allí y no pueden alterar datos, archivos, candidato, decisiones ni efectos vigentes, esa edición local no interfiere. Si conserva una vía de escritura sobre un recurso compartido, distinguir entre una orden rechazada por el bus y la capacidad física de actuar. Una alternativa es restaurar recursos independientes para Codex. Si ninguna vía satisface la garantía, detener el paso conflictivo y continuar solo con trabajo seguro.

**Evidencia actual.** [Transferir titularidad](../../../src/agent_bus/core/tasks.py#L679) registra el cambio y su auditoría. [Reservar una ruta](../../../src/agent_bus/core/locks.py#L73) coordina solicitudes por clave y vencimiento. [El modelo de seguridad](../../../SECURITY.md#L23) delimita el control real entre procesos del mismo usuario. Ninguno de esos hechos demuestra por separado exclusión en PostgreSQL, filestore o destino. El [primer ensayo vertical propuesto](07-validacion.md#relevo-de-claude-a-codex-en-odoo) exige comprobar ambas vías y documentar las garantías ausentes.

#### 2.4.4 Preservación material y coherencia con la memoria operativa

**Acordada · Alternativa C.** Un punto de recuperación puede combinar referencias verificables y mecanismos independientes de preservación. Aprovechar capturas conjuntas cuando estén disponibles y sean apropiadas. La suficiencia se evalúa para la siguiente actuación, con la identidad y las condiciones vigentes. Poder investigar no implica poder publicar.

**Invariante de recuperación.** Restaurar una versión anterior de los materiales no retrocede el estado completo del sistema. Conservar la historia posterior al corte. La restauración no reactiva permisos revocados, no devuelve presupuesto consumido, no repone titulares anteriores ni requisitos sustituidos y no deshace efectos externos. Una restauración es una actuación posterior atribuible. Si también se perdió el historial posterior, declarar el intervalo incierto y contrastarlo con las fuentes competentes antes de habilitar pasos que dependan de él.

**Caso de contraste.** Claude deja una nota que afirma haber corregido el cálculo y ejecutado la prueba. El último material recuperable contiene la corrección sin el archivo de prueba nuevo. El informe disponible corresponde a la base anterior. ¿Qué puede continuar Codex y qué debe volver a comprobar?

| Alternativa | Beneficio | Coste o límite |
|---|---|---|
| A · Recuperar lo último de cada fuente | Bajo coste de preparación. | Puede reunir versiones que nunca coexistieron. Solo sirve como exploración si se declara la incertidumbre. |
| B · Captura conjunta obligatoria | Facilita restaurar un conjunto controlado por un solo entorno. | Puede resultar costosa o imposible con fuentes externas. Tampoco revierte efectos ya producidos. |
| **C · Referencias verificables para la siguiente actuación** | Permite combinar cortes compatibles y aprovechar capturas conjuntas donde simplifiquen el trabajo. | Exige demostrar correspondencia y reconocer explícitamente qué falta. Un conjunto de referencias sin originales accesibles es insuficiente. |

##### Tres estados que deben contrastarse

| Dimensión | Pregunta | Límite |
|---|---|---|
| Histórico | ¿Qué existía o se declaró al producir el corte y qué se comprobó entonces? | Distinguir lo observado de lo afirmado. Identificar la versión y el instante de cada fuente si no hubo captura simultánea. |
| Recuperado | ¿Qué contenido pudo obtener y comprobar el participante ahora? | Identificar faltantes, modificaciones posteriores, procedencia y comprobaciones pendientes. Distinguir una reconstrucción de los originales preservados. |
| Vigente | ¿Qué trabajo sigue autorizado, con qué criterios, titular, recursos y condiciones del destino? | Consultar cambios posteriores y operaciones en curso. Ante fuentes actuales inaccesibles, mantener la incertidumbre sin sustituirlas por el corte histórico. |

Una discrepancia histórica puede reflejar un cambio legítimo. Si cambió el requisito, conservar el informe anterior con su alcance original y volver a evaluar solo las conclusiones afectadas. Si se inició una operación después del corte, consultar su estado antes de emitir otra. Revalidar cerca del efecto sensible, pues un diagnóstico previo puede quedar obsoleto.

##### Manifiesto de recuperación como vista conceptual

El equivalente a un *Recovery Manifest* debe responder qué se pretende hacer, qué versiones y pruebas lo sustentan, qué cambió desde el corte, qué falta y qué actuación se puede justificar. Puede componerse bajo demanda a partir de referencias autorizadas. Conservar la procedencia histórica necesaria para contrastar el diagnóstico. Consultar únicamente los valores actuales no permite reconstruir una versión anterior que se sobrescribió.

| Fuentes actuales reutilizables | Qué permiten contrastar | Qué aún no acreditan por sí solas |
|---|---|---|
| [Tarea y transferencia](../../../src/agent_bus/core/tasks.py#L679), [decisiones](../../../src/agent_bus/core/decisions.py#L14) y contexto | Responsabilidad registrada, motivos y relaciones de sustitución disponibles. | Versión exacta de cada aportación semántica y aplicabilidad de todas las instrucciones al corte. |
| [Sesión](../../../src/agent_bus/security.py#L73) y [consumo](../../../src/agent_bus/core/usage.py#L77) | Autenticación actual, estimaciones registradas y cargos de coste desconocido. | Autoridad completa sobre el destino, saldo garantizado o ausencia de gastos posteriores sin registrar. |
| [Referencias Git](../../../src/agent_bus/workspaces/worktree.py#L33), [artefactos](../../../src/agent_bus/core/artifacts.py#L126) y [evidencia estricta](../../../src/agent_bus/core/evidence.py#L72) | Referencias de candidato y destino, identificación, lectura y huella de artefactos, vínculos con intento y versión cuando se aplican los controles. | Contenido sin commit, correspondencia de todos los materiales o ejecución de una prueba sobre los bytes restaurados. |
| [Eventos](../../../src/agent_bus/core/events.py#L96) y [publicación Git](../../../src/agent_bus/worker/integrator.py#L853) | Acontecimientos disponibles y observaciones específicas del destino Git. | Cobertura completa de operaciones externas, configuración efectiva, estado del filestore o vigencia de una prueba de recuperación previa. |

**Diagnóstico determinista.** Para una actuación definida y con información suficiente, reunir referencias bajo acceso vigente, contrastar hechos y versiones, señalar diferencias, condiciones incumplidas o desconocidas y explicar qué paso puede continuar sin inferencia auxiliar. Indicar alcance, fuente y momento de cada garantía. Si la compatibilidad depende de interpretar una regla de negocio, solicitar la comprobación especializada. Una vista no concede autoridad. Evaluar una representación persistente adicional solo si los ensayos demuestran que una relación necesaria se pierde, resulta ambigua o cuesta demasiado reconstruirla.

##### Propiedades y comprobación efectiva

- **Disponibilidad.** El participante autorizado puede obtener el contenido cuando lo requiere. Distinguir permiso denegado, referencia expirada y pérdida comprobada, sin exponer metadatos restringidos.
- **Integridad.** El contenido corresponde a la versión identificada según una referencia fiable.
- **Coherencia.** Las versiones y evidencias se corresponden entre sí para la actuación. No basta que cada componente sea íntegro.
- **Aplicabilidad.** El conjunto responde a los criterios, propósito y restricciones vigentes. Una evidencia histórica puede seguir siendo válida para explicar el pasado.

**Odoo.** Es posible recuperar el código correcto, una copia íntegra de PostgreSQL y un filestore intacto de otro corte. Si un adjunto referenciado por la base no corresponde a su archivo, no se ha demostrado coherencia para probar ese flujo. Contrastar además versión del módulo, dependencias pertinentes, configuración autorizada y procedencia de la evidencia. Una referencia rota puede impedir probar el adjunto sin impedir una revisión del cálculo. Las condiciones de equivalencia ambiental quedan para 2.4.5.

**Comprobaciones proporcionales.** Distinguir referencia registrada, contenido localizado, integridad comprobada, restauración efectiva y validación funcional. Comunicar la comprobación realmente realizada, su alcance, actor, momento y dependencias. Una comprobación al preservar puede perder utilidad por retirada de contenido, caducidad, revocación o cambios en el trabajo. Repetir al recuperar lo necesario según el riesgo. Considerar pruebas de restauración selectivas y ensayos funcionales ante cambios críticos. No exigir una restauración completa en cada captura. La retención y eliminación de 2.4.7 deberán hacer visible qué garantías dejan de sostenerse.

**Recuperación progresiva.** Para consultar, empezar por contexto y referencias permitidas. Para revisar, añadir la versión o diferencia pertinente y su base. Para reconstruir, recobrar los originales y cambios requeridos. Para reproducir pruebas, acreditar también las condiciones y datos que afectan el resultado. Para publicar, exigir candidato exacto, evidencia aplicable, autoridad, destino vigente y conciliación de efectos pendientes. Son necesidades por actuación, no una secuencia obligatoria de descargas. No omitir una dependencia crítica para reducir el coste.

En el ejemplo, Codex puede inspeccionar la corrección recuperada. Debe señalar la prueba ausente y conservar el informe como antecedente. Si reconstruye la prueba, atribuirla al nuevo intento. Antes de acreditar el resultado necesita verificar la versión recuperada o corregida. Si los materiales van por delante de la nota, conservar las modificaciones y comprobar su procedencia antes de atribuirles una finalidad.

**Contraste pendiente.** El [snapshot del worktree](../../../src/agent_bus/workspaces/worktree.py#L33) consulta referencias Git. El [flujo de integración](../../../src/agent_bus/workflows/runner.py#L114) recupera el candidato del intento, consulta HEAD y ejecuta pruebas en el área. [ArtifactStore](../../../src/agent_bus/core/artifacts.py#L75) puede vincular un informe a un intento y conservar su huella. Probar con HEAD constante y contenido local distinto si las referencias disponibles bastan para identificar los bytes evaluados. Un resultado favorable de una prueba anterior no demuestra esa correspondencia.

Los [ocho contrastes del ensayo](07-validacion.md#recuperación-frente-a-cambios-posteriores) quedan pendientes. No se seleccionan formato, tecnología de almacenamiento, mecanismo de captura, algoritmo de compactación ni transacciones entre fuentes.

#### 2.4.5 Transferencia, portabilidad y equivalencia por propósito

**Consolidada por aplicación de 1.3, 2.2, 2.3 y 2.4.4.** Un entorno reconstruido es suficiente para una actuación cuando se demuestran las condiciones que pueden afectar su legitimidad y su resultado, con el grado de equivalencia exigido para ese propósito. La conclusión queda limitada a esa actuación y a las condiciones comprobadas. Cambiar de máquina, sistema operativo, CPU, proveedor, agente, modelo o runtime obliga a revisar las dependencias afectadas. El cambio por sí solo no invalida ni acredita la continuación.

| Propósito | Pregunta que debe responder la evidencia | Límite |
|---|---|---|
| Continuar | ¿Se dispone de materiales, contexto, capacidades, dependencias, recursos y autorizaciones vigentes para el siguiente paso? | Un entorno compatible puede bastar para editar sin habilitar pruebas o publicación. |
| Reproducir | ¿Se recrearon las condiciones relevantes del episodio anterior y se compararon los resultados con un criterio fijado antes de observar la nueva salida? | Un procedimiento repetible puede producir una diferencia real. Distinguir esa divergencia de no haber podido realizar una comparación válida. |
| Verificar | ¿Un método válido respalda o refuta la afirmación sobre la versión indicada? | Puede usarse otra herramienta, persona o entorno. Repetir el mismo cálculo con el mismo defecto no aporta por sí solo independencia. |

**Dimensiones de equivalencia.** Material significa disponer de entradas y versiones pertinentes. Ambiental cubre plataforma, configuración, dependencias y servicios que influyen. Procedimental exige pasos, orden y controles relevantes. Funcional exige satisfacer propiedades observables bajo criterios explícitos. La exactitud es un grado de exigencia que se aplica a un objeto definido, por ejemplo los bytes del candidato o el importe en unidades monetarias mínimas. No constituye un nivel superior universal. Dos archivos idénticos pueden producir comportamientos diferentes sobre datos distintos. Dos implementaciones funcionalmente equivalentes siguen siendo candidatos distintos a efectos de procedencia y autorización.

**Autoridad y evidencia.** El responsable autorizado del criterio fija propósito, variables relevantes, tolerancias, motivos y requisitos de independencia antes de comparar, con asesoría del dominio cuando haga falta. El ejecutor declara las condiciones efectivas y sus diferencias. El verificador elegible comprueba mediante un procedimiento válido. Agent Bus exige y registra la relación entre afirmación, criterio y versión, condiciones de origen y destino, método, actores, observaciones, discrepancias y conclusión. El especialista determina la validez de la regla contable. La autoridad de aceptación resuelve si el resultado satisface el encargo. Si falta una condición decisiva, declarar la conclusión afectada inconclusa. Cambiar la tolerancia a posteriori exige otra evaluación identificada.

**Actuaciones generativas.** Conservar bajo acceso autorizado la salida original cuando su identidad importe. Distinguir evidencia de que se repitió el procedimiento, de que un resultado nuevo satisface la misma rúbrica y de que la salida es idéntica. Registrar en lo posible versiones de entradas, modelo declarado, herramientas, configuración y factores desconocidos. Si la afirmación es estadística, definir muestras y criterio de comparación previamente. Una nueva generación puede servir para comparar alternativas. Por sí sola no recupera el original ni transfiere su aprobación.

**Transferencia proporcional.** Antes de mover contenido, revalidar acceso, privacidad, permisos del destino y dependencias. Reutilizar componentes locales comprobados, reconstruir lo reproducible desde fuentes versionadas y transferir originales o diferencias imprescindibles verificando la base. Combinar las tres vías según coste total, tiempo, riesgo y garantías. Una copia completa puede convenir si validar y recomponer diferencias resulta más caro o incierto. No transferir credenciales del participante anterior ni asumir que un binario local es portable.

##### Odoo desde macOS ARM hacia Linux x86

Caso conceptual con datos sintéticos. Las condiciones son ejemplos de comprobaciones por propósito, sin afirmar que el traslado ya funcione.

| Actuación | Qué debe conservarse o comprobarse en Linux | Qué no queda demostrado |
|---|---|---|
| Editar una vista XML | Recuperar versión de la vista, cambios pendientes, referencias heredadas, versión pertinente del módulo e intención. Comprobar permiso de edición y herramientas. Puede bastar el código para editar. | Que la vista carga en Odoo o se presenta correctamente con los permisos reales. |
| Continuar una implementación fiscal | Contrastar requisitos vigentes, módulos, dependencias compatibles, compañía, reglas de cálculo y redondeo. Para ejecutar el flujo usar datos aislados, configuración y filestore coherentes si interviene. Reconstruir dependencias nativas para el destino cuando proceda. | Reproducción de una incidencia histórica o autorización para actuar en producción. |
| Reproducir una diferencia contable | Recuperar código anterior a la corrección, datos de partida, importes, moneda, precisión, impuestos, configuración, orden de operaciones y salida histórica. Igualar o justificar diferencias de motor, plataforma y librerías que puedan influir. Comparar el primer importe divergente según el criterio acordado. | Si falta la configuración histórica de redondeo, obtener el mismo total por casualidad no acredita reproducción. El desarrollo puede continuar bajo la regla vigente. |
| Verificar la solución independientemente | Usar el candidato exacto, una base de prueba limpia y un cálculo de referencia independiente con casos de frontera y control de compañía. Identificar al verificador y sus herramientas. | Que se recreó el entorno original o se resolvieron casos ajenos al criterio comprobado. |

**Alcance actual.** [RuntimeStartRequest y RuntimeResult](../../../src/agent_bus/runtimes/protocol.py#L10) identifican intento, área y referencias de salida. [RuntimeRegistry](../../../src/agent_bus/runtimes/registry.py#L81) selecciona recorridos de ejecución. [ArtifactStore](../../../src/agent_bus/core/artifacts.py#L135) comprueba bytes y [EvidenceLog](../../../src/agent_bus/core/evidence.py#L72) contrasta vínculos cuando rige la política estricta. Son piezas reutilizables. Por separado no acreditan compatibilidad entre plataformas, equivalencia de datos ni validez del procedimiento. El [ensayo propuesto](07-validacion.md#equivalencia-por-propósito) debe localizar primero la brecha concreta. Quedan sin seleccionar formatos universales, algoritmos de equivalencia y sistemas de distribución.

#### 2.4.6 Resultados, candidatos, versiones y evidencia

**Acordada · Alternativa B.** Evaluar la evidencia según la afirmación que respalda, la versión examinada y las condiciones relevantes de su obtención. La validez individual de los componentes no garantiza la de su composición. Verificar las interacciones y propiedades relevantes del conjunto sobre el candidato integrado.

**Para el futuro manifiesto**

> **Toda evidencia tiene un alcance. Toda aceptación debe poder explicar en qué evidencias se fundamentó.**

**Consecuencias de 1.2 y 2.4.4–2.4.5.** Un resultado puede ser una afirmación sin archivo. Se convierte en candidato cuando se propone una versión identificable para una decisión concreta. El borrador puede seguir cambiando sin alterar la versión entregada. Una evidencia sustenta una afirmación delimitada sobre esa versión y sus condiciones. Verificar, aceptar, autorizar la aplicación y confirmar el efecto siguen siendo actos distintos. Conservar procedencia, motivos de rechazo, aportes reutilizados y coste atribuible incluso si se descarta la estrategia. Para un informe puede bastar una revisión conservada y su huella. Para una conclusión interesa identificar la formulación y las fuentes evaluadas.

**Aplicación.** El autor entrega A sobre una base B. La integración produce I. Determinar qué afirmaciones requieren evidencia nueva sobre I. Una prueba de un archivo sin cambios podría seguir siendo pertinente. La afirmación de que dos módulos calculan juntos el total correcto depende de la combinación. Si cambia la base, reevaluar las afirmaciones afectadas. La autorización para aplicar debe corresponder siempre al objeto y destino vigentes.

| Alternativa | Qué exige | Coste o límite |
|---|---|---|
| A · Revalidación completa | Repetir todas las comprobaciones obligatorias sobre cada composición nueva. | Simplifica la decisión de cobertura. Puede repetir pruebas costosas sin aumentar información y algunas comprobaciones históricas no son repetibles. |
| **B · Revalidación por afirmación con comprobación del conjunto** | Conservar evidencias de origen y justificar por qué cada una sigue siendo aplicable. Comprobar sobre I las interacciones y criterios dependientes de la composición. | Hay que conocer las dependencias. Si se desconoce el impacto, ampliar la verificación hasta cubrirlo o suspender el criterio. |

**Aplicabilidad por afirmación.** Conservar la conclusión original y su contexto. Evaluar por separado cada uso posterior. Que un informe deje de ser aplicable a otra versión no altera lo que demostró históricamente. Si luego se descubre un defecto en la propia prueba, registrar esa objeción con su procedencia y revisar las conclusiones afectadas.

| Respecto al uso actual | Decisión |
|---|---|
| Reutilizable | Las condiciones pertinentes se conservan o su equivalencia está justificada. Referenciar el original y el motivo de reutilización. |
| Requiere revalidación | Se conoce una condición que cambió y puede alterar la conclusión. Comprobarla antes de acreditar el criterio. |
| Inaplicable | La prueba corresponde a otra afirmación, versión o contexto sin correspondencia válida. Obtener evidencia apropiada si el criterio sigue siendo obligatorio. |
| Indeterminada | Faltan datos para delimitar el impacto. Investigar, repetir con cobertura suficiente o dejar el criterio sin acreditar. |

Una huella idéntica respalda la identidad del contenido comparado. La afirmación también puede depender del esquema, configuración, herramientas, política y reglas versionadas, entradas, entorno y vigencia temporal. Por ejemplo, el mismo XML puede conservar su validez sintáctica y dejar de cumplir una regla de negocio nueva.

**Resultado de la comprobación.** Separar el resultado observado de la decisión sobre el candidato. Las siguientes distinciones son conceptuales y no prescriben un enumerado.

| Situación | Interpretación y respuesta |
|---|---|
| Satisfactoria | La prueba válida respalda el criterio dentro de su alcance. |
| Fallo funcional demostrado | Una comprobación válida contradice el criterio. Conservar entradas, versión, expectativa y observación antes de solicitar corrección. La autoría causal se determina aparte. |
| Error de infraestructura | Falló una precondición o el mecanismo de evaluación. Diagnosticar y repetir cuando sea posible. No imputar automáticamente un defecto al autor ni pedirle cambios. |
| Inconclusa | La observación no permite resolver la afirmación. Identificar la incertidumbre y la prueba adicional necesaria. |
| Pendiente | Falta realizar o concluir la comprobación. No anticipar un veredicto. |
| Cancelada | La ejecución se interrumpió por cancelación acreditada. Conservar observaciones parciales con su alcance. Una mera solicitud de cancelación no demuestra terminación. |

**Economía y autoridad.** La revalidación completa es una aplicación conservadora admisible cuando sea más simple, barata o segura. Comparar el coste total de comprobar independencia con el de repetir la verificación, sin sacrificar cobertura. Si una comprobación necesaria es irrepetible, explicitar la limitación. La reutilización no transfiere aceptación, aprobación ni permiso de publicar. Antes de aplicar, comprobar candidato integrado, base, destino, alcance y autoridad vigentes. Después, conservar el vínculo verificable entre el objeto comprobado, el autorizado y el efecto observado. Si no se puede confirmar, conciliar. No se aprueba un motor general de análisis de dependencias.

**Contraste actual.** [El flujo](../../../src/agent_bus/workflows/runner.py#L114) relaciona revisión, candidato, base y pruebas. [El integrador](../../../src/agent_bus/worker/integrator.py#L698) prepara y ensaya una combinación de versiones fijadas y [la publicación](../../../src/agent_bus/worker/integrator.py#L853) vuelve a comprobar el destino. Esto respalda distinguir contribución y resultado integrado. Falta demostrar el alcance de cada evidencia, especialmente fuera de Git. La [posible atribución de un fallo de infraestructura al candidato](08-decisiones.md#prioridad-de-verificación-en-el-integrador) es una investigación prioritaria pendiente de reproducción.

#### 2.4.7 Economía del almacenamiento, ciclo de vida y retención

**Acordada en el plano conceptual · alternativa C.** Cada aceptación debe conservar una explicación auditable durante el periodo autorizado. El riesgo, las políticas y los compromisos determinan qué requiere además reexamen o reproducción. Una obligación de reproducción puede exigir más material que una auditoría de la decisión. Una aceptación histórica no prueba que el resultado siga siendo válido hoy.

| Capacidad que se promete | Qué preservar según el caso | Qué se pierde si falta |
|---|---|---|
| Explicar lo decidido | Encargo y criterio versionados, autoridad y actor, objeto exacto, observación relevante, método, condiciones, límites, motivos, referencias de evidencia, decisión y efecto conocido. | Si solo queda un identificador o un «aprobado», no se puede explicar el fundamento. |
| Reexaminar la evidencia | Informe verificable o extracto suficiente para la afirmación, procedencia, versión del verificador, entradas pertinentes y acceso autorizado a las fuentes indispensables. | Sin los originales necesarios se puede explicar el dictamen conservado, pero no comprobar independientemente todo lo que afirma. |
| Reproducir la comprobación | Materiales, datos, condiciones y procedimiento recuperables con la equivalencia fijada en 2.4.5. | Un hash permite contrastar una copia que reaparezca. No restaura su contenido ni demuestra que la prueba se ejecutó. |

**Reutilización opcional e independiente.** Un resultado o conocimiento derivado puede sobrevivir a la eliminación de sus fuentes solo si tiene autorización propia y cumple las obligaciones de origen, incluidas confidencialidad y eliminación. Evaluar procedencia, vigencia, acceso y aplicabilidad al nuevo trabajo. Generalizar un diagnóstico no autoriza eludir restricciones. La autoridad editorial externa al núcleo decide qué promover.

Son capacidades que pueden combinarse por afirmación. Cada registro conserva el valor probatorio que admiten su procedencia e integridad. Un resumen unilateral no sustituye al comprobante exigido. Si la decisión o el efecto quedaron inciertos, preservar esa incertidumbre.

| Alternativa | Ventaja | Riesgo |
|---|---|---|
| A · Conservar todo por defecto | Menos decisiones tempranas de descarte. | Crecen exposición, duplicación y coste. Guardar los bytes tampoco garantiza poder ejecutar un entorno antiguo. |
| B · Retirar por antigüedad o cierre | Administración predecible y sencilla. | Puede destruir la única prueba de una aceptación o una base compartida que otro trabajo necesita. |
| **C · Retener según lo que se deba poder demostrar** | Permite retirar copias de ejecución y conservar justificación y evidencia suficientes para el compromiso vigente. | Exige definir al aceptar qué se promete, hasta cuándo, quién responde por la custodia y qué ocurre al caducar una fuente. |

**Al aceptar.** Identificar la custodia y el plazo autorizado. Definir de antemano qué afirmaciones requieren reexamen o reproducción y durante qué periodo. El proyecto puede aplicar una política proporcional por clase de trabajo y reservar excepciones para materiales singulares o de riesgo alto. No otorgar permanencia indiscriminada a registros, huellas o metadatos sensibles.

**Operaciones distintas.** Compactar reduce el detalle de una representación. Deduplicar evita copias redundantes. Archivar cambia las condiciones de recuperación. Desvincular retira una relación. Eliminar suprime contenido en un ámbito determinado. Conservar constancia de la eliminación requiere permiso propio. Ninguna de las primeras cuatro operaciones acredita por sí sola el borrado.

**Antes de retirar.** Comprobar autoridad, obligaciones de conservación y eliminación, referencias compartidas, evidencias únicas y puntos de recuperación. Identificar qué trabajo, decisión, reclamación, operación pendiente o compromiso de recuperación depende todavía del material. Confirmar que las referencias restantes bastan y que la copia externa tiene custodia y vigencia comprobables. Si dos objetivos comparten contenido, retirar una referencia no habilita borrar la última copia requerida. Si hay conflicto entre obligaciones, restringir el acceso y elevarlo a la autoridad competente antes de la acción irreversible. Una eliminación exigida puede limitar las garantías futuras. Dejar constancia de esa limitación dentro de lo permitido.

**Al ejecutar.** Mantener válidas las condiciones evaluadas hasta la retirada efectiva. Si aparece una dependencia incompatible, reevaluar o impedir que se conceda la nueva garantía sobre ese material. Si el custodio no puede controlar esa concurrencia, restringir la retirada discrecional y escalar los conflictos de cumplimiento.

**Después de retirar.** Distinguir petición, ejecución y confirmación por custodio, incluidas réplicas y respaldos cuando corresponda. Registrar dentro de la política qué se retiró, quién lo autorizó, por qué, cuándo y qué sigue comprobable. No conservar el propio contenido eliminado dentro de la constancia. Revisar las garantías de los puntos de recuperación afectados. No afirmar borrado completo donde solo se constató pérdida de acceso. Una constancia permitida distingue una retirada legítima de una pérdida accidental. Sin evidencia suficiente, indicar causa desconocida. Una aceptación puede seguir siendo legítima bajo las condiciones originales aunque hoy solo pueda explicarse. Actualizar por separado las capacidades de reexaminar y reproducir.

**Principio para el futuro manifiesto**

> **Conservar lo necesario para explicar nuestras decisiones, preservar lo necesario para cumplir nuestros compromisos y reutilizar legítimamente lo aprendido.**

**Caso Odoo.** Puede retirarse un worktree temporal si el candidato integrado sigue accesible, las modificaciones únicas ya no son necesarias y se preservó la justificación de la aceptación. Para reexaminar el total calculado, conservar entradas sintéticas, regla de redondeo, expectativa independiente, valores observados y versión evaluada. Si además se prometió reproducir un defecto dependiente del estado histórico de PostgreSQL y filestore, conservar un conjunto recuperable o una reconstrucción equivalente demostrada durante el plazo comprometido. Una referencia a una rama móvil es insuficiente.

**Situación actual.** [ArtifactStore](../../../src/agent_bus/core/artifacts.py#L75) registra una indicación de retención, por defecto `until-task-deleted`, y [comprueba el contenido al leerlo](../../../src/agent_bus/core/artifacts.py#L135). La etiqueta por sí sola no demuestra eliminación ni análisis de consumidores. [EventLog](../../../src/agent_bus/core/events.py#L33) recorta historial por antigüedad y cantidad y registra el límite recuperable. Esa política del flujo de eventos no determina cuánto debe sobrevivir la evidencia de una aceptación. Los métodos de limpieza de [Direct](../../../src/agent_bus/workspaces/direct.py#L17) y [Worktree](../../../src/agent_bus/workspaces/worktree.py#L30) no retiran materiales en esas implementaciones. No extrapolar a otros custodios.

**Prueba decisiva.** Un evaluador sin conversación ni workspace original debe poder justificar una aceptación y delimitar lo que ya no puede comprobar. Repetir con evidencia compartida, un enlace externo expirado y una obligación de reproducción aún activa. Medir el [coste de conservación a escala](09-investigacion-persistencia.md#coste-de-conservar-una-aceptación). Siguen abiertos plazos, controles de retirada, formatos y tecnologías.

#### 2.4.8 Efectos externos, restauración y compensación

**Acordada · Alternativa C.** Antes de autorizar una actuación externa sensible o potencialmente irreversible dentro de su control efectivo, Agent Bus debe exigir una estrategia explícita de identificación, observación, recuperación y tratamiento de la incertidumbre. Graduarla según impacto, reversibilidad, duplicación, sensibilidad de los recursos y capacidades reales del destino. Puede bastar una detención segura con intervención humana. Si la protección es insuficiente, restringir la vía mediada o pedir una decisión competente dentro de la política. Escalar no permite saltarse una prohibición.

**Caso Odoo.** El destinatario procesa el comprobante. Se pierde la respuesta y se restaura un corte previo al envío. La base restaurada es compatible tanto con un envío consumado como con uno que nunca salió. Ningún análisis exclusivo de esa base distingue ambas historias. Restaurar tampoco detiene al emisor anterior ni a sus colas.

| Alternativa | Consecuencia |
|---|---|
| A · Reanudar desde lo pendiente en la copia local | Puede duplicar un efecto irreversible incluso si el nuevo agente ejecuta fielmente el encargo. |
| B · Exigir resolución humana de toda interrupción | Útil sin garantías técnicas. Añade espera incluso con confirmación concluyente y la intervención humana por sí sola tampoco determina qué ocurrió. |
| **C · Conciliar por operación y permitir automatización condicionada** | Recuperar la correspondencia demostrable, restringir los efectos inciertos y escalar solo lo que exceda la evidencia o el mandato. Requiere conocer los límites de cada destino. |

**Contrato de recuperación por operación.** Identificar quién puede consultar qué hechos, por qué vías, con qué cobertura y durante cuánto tiempo. Distinguir supresión de transmisiones duplicadas de idempotencia del efecto de negocio. Precisar quién concilia, repara, compensa o recibe el escalamiento, qué prueba necesita y cuándo detenerse. Una política común del proyecto y las capacidades comprobadas de la integración pueden bastar para muchos encargos. Reutilizar referencias, intentos, decisiones y evidencias donde permitan responder esas preguntas. Exigir una prueba de la carencia antes de crear una entidad o interfaz adicional.

**Antes de transmitir.** Cuando la recuperación lo requiera, establecer y preservar la identidad lógica antes de producir el efecto, incluso si la conciliación será manual. Distinguir la intención empresarial de la operación que la realiza, el intento que la ejecuta, cada transmisión y el efecto observado. Una retransmisión mantiene la identidad y exige contenido equivalente según el dominio. Tratar como conflicto el contenido incompatible y comprobar si una identidad nueva duplicaría una intención ya atendida. Vincular emisor, destino, ámbito, referencia estable y versión del contenido. La referencia debe sobrevivir al retroceso local o poder reconstruirse inequívocamente desde una fuente autorizada. Aprovechar registros existentes del dominio cuando basten. Una huella sola puede confundir dos operaciones legítimas de igual contenido. Registrar intención tampoco demuestra envío.

**Descubrimiento y conciliación.** Consultar por identificador resuelve casos conocidos. Si desaparecieron horas de actividad, contrastar el último corte fiable con registros independientes del emisor, middleware o destino hasta cubrir también las entregas tardías. Comprobar alcance, continuidad y lagunas de esas fuentes. Resolver cada caso encontrado no demuestra haber descubierto todos. Si la cobertura es incompleta, conservar intervalo incierto, ámbitos afectados y límites de observación. Restringir las decisiones que dependan de su integridad, aunque la lista local esté vacía.

**Al restaurar.** Antes de reactivar emisores, delimitar el intervalo y los trabajos posiblemente afectados, incluidas operaciones posteriores al corte ausentes de la copia. Contener reintentos, colas y automatizaciones antiguas donde exista control efectivo. Si se perdió la referencia, buscar por fuentes independientes autorizadas y ampliar la restricción al ámbito de posible duplicación hasta identificarlo. Mantener disponibles consultas y trabajo independiente. Si alguna vía escapa al control, declarar el riesgo residual.

| Evidencia disponible | Actuación propuesta |
|---|---|
| Procesamiento confirmado para el mismo emisor, operación y versión | Vincular la respuesta y su procedencia, corregir la representación interna bajo autoridad vigente y comprobar que la reparación no dispara otro envío. Conservar el historial de la discrepancia. |
| Acuse de un intermediario, demora, consulta vacía provisional o respuesta perdida | Registrar solo el hito demostrado. Consultar al custodio competente para el efecto concreto. Mantener incierto lo demás. |
| Ausencia concluyente de efecto y sin envíos pendientes capaces de producirlo | Reevaluar encargo, versión, autoridad y recursos antes de ejecutar. Un rechazo definitivo requiere atender su causa. |
| Resultado incierto con deduplicación demostrable de extremo a extremo | Admitir retransmisión autorizada de la misma operación y contenido solo dentro del ámbito y vigencia garantizados, incluso frente a entregas tardías. Confirmar después el desenlace. |
| Referencias ambiguas, contenido discordante, protección vencida o fuentes contradictorias | Restringir la actuación y escalar. Generar otra referencia para eludir la incertidumbre puede duplicar el efecto. |

**Autoridad y compensación.** Agent Bus gobierna las actuaciones que media y conserva la relación entre intención, intentos, observaciones y decisiones. La integración interpreta el contrato del destino. Odoo acredita su estado interno. El middleware de facturación electrónica se ocupa de la transmisión. Distinguir recepción, transmisión, aceptación técnica, procesamiento empresarial y efecto final. Cada fuente acredita solo los hitos que demuestra según su contrato. Vera podría analizar, supervisar o ayudar a conciliar con acceso autorizado, sin ser infraestructura requerida ni fuente privilegiada de confirmación. El destinatario acredita lo ocurrido en su ámbito. La autoridad de negocio designada por el proyecto decide si procede compensar o puede delegarlo expresamente dentro de límites verificables. El permiso de emitir, restaurar o conciliar no concede esa facultad. Corregir una copia local desactualizada basta si el efecto era el deseado. Una compensación admisible es otra operación vinculada, con justificación, autorización, identidad y confirmación propias. Tiene condiciones y tratamiento de incertidumbre propios. Puede ser parcial, imposible, quedar incierta o provocar consecuencias adicionales que requieran otra decisión. Preservar el efecto original en el historial.

**Límite actual y prueba.** [ExternalCommandRuntime.reconcile](../../../src/agent_bus/runtimes/external.py#L146) permite resolver un intento desconocido con un desenlace terminal aportado por quien llama. Esa transición no consulta al destinatario ni acredita un efecto comercial. El [ensayo de respuesta perdida](07-validacion.md#comprobante-con-respuesta-perdida) debe demostrar por separado contención, conciliación y reparación. Sin una vía de exclusión o deduplicación efectiva y evidencia suficiente, el núcleo no puede prometer ejecución exactamente una vez. Quedan abiertos mecanismos de persistencia, integraciones y políticas de compensación.

**Principios para el futuro manifiesto**

> Recuperar el pasado interno no permite retroceder la realidad externa.

> Antes de producir un efecto, debemos conocer cómo reconocerlo y qué hacer si perdemos la certeza de haberlo producido.

> Una intención debe poder sobrevivir a los agentes, las sesiones, los intentos y los mecanismos empleados para realizarla.

> Repetir una solicitud no debe multiplicar sus consecuencias. Una nueva consecuencia debe corresponder a una intención legítima y autorizada.

> La incertidumbre también es información. Perderla puede ser tan peligroso como perder el resultado.

> Toda garantía de recuperación debe declarar desde qué momento existe, quién la sostiene y frente a qué pérdidas permanece válida.

> Recordar una decisión implica también poder determinar si se cumplieron las consecuencias que le correspondían.

> La responsabilidad puede transferirse. La identidad, la autoría y el juicio personal permanecen atribuibles a quien los originó.

> Toda resolución debe poder explicar qué autoridad la amparó, qué evidencias y dictámenes consideró y qué procedimiento permitió adoptarla.

> La concurrencia protege la consistencia de las decisiones. La gobernanza determina su legitimidad.

Siguen pendientes los [escenarios materiales](08-decisiones.md#escenarios-para-workspace-y-git), la automatización de bifurcaciones y la medición del [coste de aislamiento](09-investigacion-persistencia.md#economía-del-aislamiento).

#### Revisión transversal de 2.4

Las ocho subdecisiones son compatibles. Se resuelven las aparentes contradicciones delimitando qué se promete y dónde se comprueba. La revisión documental deja estas garantías por demostrar.

| Cruce | Criterio común y límite | Demostración pendiente |
|---|---|---|
| 2.4.1 y 2.4.2 | El área es opcional. Si existe, su continuidad lógica exige distinguir las instancias que aún puedan actuar. | Mover el trabajo sin commit y reconocer el retorno de la instancia original. |
| 2.4.3 y 2.4.8 | La misma exigencia de control efectivo cubre escrituras y envíos tardíos. Dos worktrees pueden compartir base, filestore o canal de salida. | Observar el recurso y el destino durante el relevo, incluso por vías ajenas al bus. |
| 2.4.4 y 2.4.5 | Una sola evaluación de suficiencia por propósito evita duplicar comprobaciones. Recuperar bytes y reconstruir un entorno responden a preguntas distintas. | Continuar con materiales auténticos y detectar cuándo faltan las condiciones de una prueba histórica. |
| 2.4.6 y 2.4.7 | La aplicabilidad de la evidencia y su disponibilidad evolucionan por separado. Una aceptación explicable puede haber perdido reproducibilidad. | Atribuir evidencia al candidato integrado y mostrar qué queda comprobable tras una retirada. |

**Límite entre recuperación y retención.** Mientras se dependa de una referencia para descubrir efectos tardíos, su retirada puede invalidar la estrategia de 2.4.8. Revisar esa dependencia bajo 2.4.7. Si la eliminación es obligatoria, registrar la pérdida de cobertura dentro de lo permitido y restringir las actuaciones afectadas. No exigir copias ilimitadas.

**Mínimo para el primer ensayo.** Base conocida, dos ejecutores distinguibles, encargo y relevo autorizados, cambios originales recuperables, contexto suficiente sin conversación, control del recurso, comprobación independiente del candidato y registro de observaciones. El [snapshot actual](../../../src/agent_bus/workspaces/worktree.py#L33) consulta dos referencias HEAD, insuficientes para demostrar la preservación de cambios locales. Las [cuatro pruebas independientes](11-plan-experimental.md) aíslan las carencias antes del relevo Odoo completo. No se exige resolver primero toda la agenda de persistencia.

### 2.5 Persistencia, memoria operativa y conocimiento externo

**Acordada · Alternativa C.** Agent Bus identifica y gobierna las dependencias de información necesarias para cumplir los compromisos del trabajo. Los participantes y verificadores deben declarar las dependencias que solo ellos pueden reconocer. El núcleo no puede deducirlas todas a partir de un historial de consultas. Se conserva la autonomía editorial y tecnológica de las fuentes.

| Alternativa | Consecuencia |
|---|---|
| A · Mantener solo referencias externas para el conocimiento consultado | Evita duplicación. Una referencia mutable o caducada puede impedir justificar una decisión. |
| B · Copiar por defecto cada fuente al expediente | Facilita la consulta histórica a costa de duplicación, exposición y versiones divergentes. Puede exceder el permiso de conservación. |
| **C · Conservar según dependencia y compromiso** | Usar una referencia versionada cuando su custodia y acceso basten. Cuando sean insuficientes, asegurar el mínimo soporte autorizado que permita cumplir la garantía o explicitar la limitación antes de asumirla. |

**Responsabilidades.** La persistencia responde por los registros y contenidos que confirma. El proyecto gobierna estado, autoridad y decisiones. La memoria operativa vincula esas fuentes, conserva aportaciones originales con procedencia y regenera vistas para cada responsabilidad. La fuente editorial externa gobierna publicación, sustitución y retirada del conocimiento. El proyecto determina su aplicabilidad. Una misma infraestructura puede cumplir varias funciones. Las matrices siguientes precisan contratos y fallos.

**Memoria operativa e institucional.** La primera permite continuar un encargo. La segunda reúne conocimiento reutilizable de la organización, proyecto o dominio. Agent Bus facilita capturar y consultar un descubrimiento con autor, procedencia, condiciones de acceso y evidencia, y proponer su promoción. El responsable editorial decide qué valida, publica, sustituye o retira. Una observación local conserva su alcance original aunque inspire una regla más amplia.

| Relación con la fuente | Compromiso proporcional |
|---|---|
| Consultada | La consulta por sí sola no obliga a retener la fuente. Aplicar las obligaciones de registro pertinentes. |
| Orientativa | Conservar la referencia si ayuda a continuar. Su ausencia por sí sola no bloquea el encargo. |
| Determinante para decidir | Identificar versión, condición aplicable, fundamento utilizado y autoridad de la decisión durante el plazo autorizado. |
| Necesaria para reexaminar o reproducir | Asegurar el acceso o soporte autorizado suficiente para la afirmación y el propósito comprometidos según 2.4.5 a 2.4.7. |

Una misma fuente puede cumplir funciones distintas según la afirmación. Ante pérdida o revocación, reevaluar por separado explicación, reexamen, reproducción, reutilización y continuidad. Una referencia o huella superviviente no acredita disponibilidad. Admitir una alternativa solo si está autorizada y es suficiente. Restringir el paso dependiente y hacer visible la garantía perdida.

**Caso discriminante.** Una aceptación Odoo usó una regla de redondeo publicada fuera del proyecto. Al sustituirla, conservar el fundamento histórico permitido y comprobar la regla vigente antes de otra emisión. Si cae la fuente, distinguir una copia autorizada para auditoría de una regla válida para actuar hoy. Si se pierde la vista compacta, regenerarla desde registros accesibles. Si se pierde el diagnóstico original, señalar la laguna y atribuir cualquier reconstrucción posterior a su nuevo autor. Continuar el trabajo independiente.

**Independencia.** El núcleo debe poder coordinar sin Obsidian, Ops Brain ni inferencia, con soportes que satisfagan las garantías requeridas sin imponer un motor concreto. Registrar las dependencias particulares en el encargo que las exige. Como evolución futura, localizar trabajos, resultados y aceptaciones potencialmente afectados por un cambio de fuente. La evaluación funcional compete a responsables y verificadores del dominio. Una alerta no invalida automáticamente la decisión histórica.

**Selección prioritaria.** Filtrar primero por autorización y ámbito. Preservar restricciones obligatorias, criterios de aceptación, operaciones inciertas y decisiones vigentes pertinentes. Ordenar lo demás por aplicabilidad, relevancia y presupuesto. Si falta espacio para lo indispensable, reducir la responsabilidad o detener el paso afectado. Aumentar el número de decisiones recientes sigue dejando fuera obligaciones antiguas y puede reincorporar instrucciones sustituidas.

**Contraste y coste.** [AgentRunner](../../../src/agent_bus/worker/runner.py#L119) incluye las tres últimas decisiones recibidas. Una regla vigente anterior puede quedar fuera. Comparar el recorrido actual con una selección determinista por obligación y vigencia, sin caché, conversación ni inferencia auxiliar. Retirar por separado la vista, una aportación original y el acceso a la regla. Medir qué se recupera, qué se bloquea justificadamente, tokens, tiempo hasta la primera acción útil y coste total de custodia y reconstrucción según la [investigación existente](09-investigacion-persistencia.md). Probar primero las referencias y soportes disponibles. Mantener abiertas la investigación económica, la selección contextual, los formatos compactos y la recuperación progresiva. Los [ensayos de dependencia](07-validacion.md#dependencias-de-información) no requieren diseñar un sistema independiente de memoria.

**Principio para el futuro manifiesto**

> **La inteligencia puede contratarse, sustituirse y renovarse. El conocimiento adquirido por la organización debe permanecer bajo su gobierno.**

### 2.6 Verificación, aplicación y destinos externos

**Acordada · Alternativa C.** Agent Bus gobierna los requisitos de verificación, autorización y trazabilidad. El componente capaz de producir el efecto comprueba e impone las condiciones bajo su control. Situar la última barrera tan cerca del efecto como sea posible, preferentemente en el destino o en una vía obligatoria que pueda impedir actuaciones incompatibles. Declarar vías alternativas y condiciones sin cobertura. Si el riesgo excede la protección demostrable, restringir la actuación mediada.

| Alternativa | Consecuencia |
|---|---|
| A · Confiar en la declaración del ejecutor | Permite registrar trabajo externo con escasa integración. La declaración sola resulta insuficiente para garantizar una publicación protegida. |
| B · Hacer que el núcleo verifique y aplique cada cambio | Unifica el recorrido administrado, pero exige acceso directo a cada destino y conocimiento de cada dominio. Limita la coordinación de ejecutores externos. |
| **C · Exigir garantías en el punto de aplicación y admitir ejecución delegada** | Agent Bus gobierna las condiciones de la vía mediada. El verificador fundamenta la afirmación, el aplicador autorizado controla la actuación y el destino aporta la confirmación disponible. Hay que declarar qué vías eluden ese control. |

**Responsabilidades.** El verificador identifica criterio, versión, condiciones, procedimiento, resultado y límites. La autoridad competente determina si la evidencia basta y quién puede aplicar qué versión, sobre qué recurso y bajo qué condiciones. Una política vigente puede cubrir actos ordinarios. Separar estas funciones exige actores diferentes solo cuando la independencia comprometida lo requiera. La aceptación del trabajo, el permiso de aplicar y la constatación del efecto conservan significados distintos. El encargo puede requerir observar el efecto antes de aceptar.

**Correspondencia exigible.** Para cada aplicación sensible, vincular operación, actor, mandato, criterios, evidencia, restricciones, base, destino y versiones verificada, autorizada y efectivamente aplicada. Si falta confirmación, mantener explícita la incógnita. Distinguir la decisión que concede permiso, la comprobación de vigencia, la imposición al actuar y la confirmación posterior. Ni leer antes ni comprobar después acredita por sí solo que se excluyó una interferencia durante la escritura.

**Antes de producir el efecto.** El aplicador comprueba mandato vigente, identidad del candidato, destino y precondiciones relevantes. Si cambia la base, determinar qué evidencia y permiso siguen siendo aplicables. Si se genera otra integración, comprobar las propiedades del conjunto. Una lectura previa deja margen para cambios concurrentes. Cuando sea indispensable excluirlos, exigir una condición efectiva en el destino o protección equivalente. Si falta, restringir la actuación sensible. Las vías externas solo observables permiten registrar hechos con su procedencia y límites.

**Después.** Relacionar la versión autorizada con la efectivamente aplicada mediante recibo o lectura atribuible. Si el destino transforma el candidato, exigir evidencia de la correspondencia relevante para la afirmación. Observar después otra versión por sí solo no distingue un rechazo de una aplicación seguida de otro cambio. Conservar la incertidumbre y conciliar. Publicar código en Git tampoco acredita que una instancia Odoo lo esté ejecutando.

**Alcance por efecto.** El productor identifica la entrega, el verificador acredita sus comprobaciones y la autoridad delimita lo permitido. Git acredita la integración en la referencia observada, la infraestructura el despliegue, la instancia Odoo la actualización y el verificador de dominio el comportamiento funcional. La autoridad del objetivo decide la aceptación según sus criterios. El encargo determina qué hitos necesita. Un cierre administrativo solo acredita el estado registrado.

**Contraste estático.** [BranchIntegrator._publish](../../../src/agent_bus/worker/integrator.py#L853) contrasta la rama y la base prevista cuando se proporciona, usa una fusión de avance rápido y compara referencia, HEAD y árbol con la integración. [TaskManager.finish_integration](../../../src/agent_bus/core/tasks.py#L562) registra el cierre desde estados distintos de `done` sin comprobar por sí mismo esos hechos. Son garantías distintas. El [ADR-003](08-decisiones.md#adr-003--separar-cierre-aceptación-y-permiso-de-aplicar) sigue propuesto.

**Investigación prioritaria.** Distinguir avance rápido de exigencia de base exacta y contrastar el cierre por HTTP y por llamada interna. Quedan pendientes los [ensayos del flujo completo](07-validacion.md#publicación-condicionada-y-cierre-administrativo). El contraste externo de comandos comunicado por el operador no clasifica un defecto de Agent Bus ni selecciona una corrección.

### 2.7 Urdivo, clientes y ecosistemas de dominio

**Acordada · Alternativa C.** Según la facultad expresamente concedida, Urdivo puede actuar como autoridad reconocida, custodio de decisiones, verificador especializado o canal de interacción humana. Agent Bus gobierna las condiciones de reconocimiento de consecuencias sobre el trabajo delegado. La confianza se limita al proyecto, actuación y condiciones autorizadas. Distinguir sistema emisor, actor que decidió y fundamento de su autoridad.

| Alternativa | Consecuencia |
|---|---|
| A · Urdivo gobierna el flujo común | Facilita una experiencia integrada, pero una decisión operativa dependería de ese producto incluso para clientes sin interfaz gráfica. |
| B · El núcleo incorpora los flujos de cada producto | Centraliza su ejecución a costa de introducir semántica fiscal, editorial o de desarrollo en cada instalación. |
| **C · Autoridad por ámbito y contratos comunes de coordinación** | Urdivo gobierna su experiencia y sus objetos propios. Agent Bus gobierna el trabajo delegado. Los sistemas de dominio conservan sus reglas, datos y efectos. Exige identificar qué fuente prevalece para cada hecho. |

**Autonomía.** Urdivo conserva investigación, creación desde ideas, artefactos, colaboración humana, organización, navegación, comparación y revisión como responsabilidades de producto, con distinto grado de implementación. Agent Bus debe coordinar sin Urdivo y Vera podrá interactuar directamente bajo su propio mandato. Urdivo puede solicitar decisiones en nombre de un actor identificable. Si una anotación fundamenta una aceptación, asegurar la custodia necesaria según 2.5. Una intención de decisión delegada queda pendiente hasta comprobar su registro por la autoridad competente. Una revisión local confirmada puede existir independientemente. El acceso a la interfaz no concede facultades adicionales. Una persona, un servicio y quien delegó pueden ser sujetos distintos.

**Modalidades.** Un proyecto independiente puede operar con autoridad local. Para integrar trabajo elegido, acordar su alcance, correlacionar identidades y versiones y resolver actuaciones en curso antes de confirmar qué sistema gobierna cada decisión. Una desconexión posterior conserva esa distribución. Permitir trabajo local autorizado sin reactivar facultades transferidas. Mantener referencias e historial en ambos lados sin dos escritores independientes de la misma decisión vinculante.

**Contrato mínimo.** El cliente identifica proyecto, actor, intención, objeto y versión observada cuando corresponda. El bus devuelve el resultado atribuible, su alcance y las discrepancias. Ante pérdida de respuesta, consultar la operación antes de repetirla. Al reconectar, contrastar identidad, intención, revisión esperada, vigencia, mandato y conflictos. La última escritura recibida no decide la precedencia. Exigir autorización, idempotencia y trazabilidad equivalentes para la misma operación en Urdivo, CLI, HTTP y MCP. Ante una vista obsoleta, refrescar y exigir nueva decisión si cambió el objeto autorizado. Los clientes pueden ofrecer capacidades distintas conservando el significado de cada acción compartida. El rechazo debe mantenerse por cualquier vía gobernada con las mismas condiciones.

**Dominio e independencia.** Odoo determina sus registros de negocio y el middleware acredita las transmisiones observadas. Una integración traduce esas observaciones a evidencia con procedencia. Un requisito fiscal puede bloquear el encargo que lo necesita sin afectar a una revisión de texto. Si cae el bus, pueden continuar borradores locales identificados como tales. Si cae Urdivo, otro cliente autorizado debe poder consultar y continuar el trabajo común. Si falta un verificador especializado, limitar el paso que lo exige.

**Emisión, reconocimiento y aplicación.** La autoridad competente emite el dictamen. Agent Bus comprueba si satisface el criterio concreto conservando significado, alcance, objeto, versión, actor, procedencia, vigencia e independencia. Si basta, se evita una segunda intervención humana equivalente. El aplicador impone las condiciones del efecto conforme a 2.6 y documenta lo ocurrido. Una aprobación de la integración de A y B no aprueba automáticamente cada componente ni permite publicar.

**Prioridad experimental.** Distinguir operación lógica, actor, sesión, canal y transmisión. Una sesión autorizada puede recuperar un desenlace previo bajo sus permisos actuales sin heredar los del originador. Evaluar por operación la necesidad de identidad durable entre sesiones y clientes. Conservar el ámbito de sesión donde protege recursos o accesos. Véanse el [contraste](10-urdivo.md) y el [plan de aceptación](11-plan-experimental.md).

**Principio para el futuro manifiesto**

> **La interoperabilidad debe permitir compartir el trabajo, las decisiones y el conocimiento sin exigir que los sistemas renuncien a su autonomía.**

#### Revisión final de coherencia del punto 2

- **Contradicciones fundamentales.** Ninguna identificada que impida experimentar. La autoridad local de Urdivo y el gobierno del encargo delegado son compatibles al delimitar objeto y efecto. La ejecución opcional de 2.1 limita las garantías exigibles fuera de vías controladas.
- **Garantías sin demostrar.** Preservación antes del commit, exclusión efectiva del participante sustituido, conciliación sin duplicar y recuperación de decisiones sin ampliar autoridad. Los contratos de 2.3 y la custodia de 2.5 condicionan lo que puede probarse.
- **Duplicaciones relevantes.** Conservar ambos repositorios, persistencias e implementaciones independientes. Compartir primero experiencia, escenarios y criterios de conformidad. Vigilar dobles asignaciones, limpiezas, reintentos y aprobaciones del mismo objeto. La convergencia técnica requiere evidencia de necesidad.
- **Dependencias experimentales.** Observadores independientes del ejecutor, cortes reproducibles y recursos sintéticos. Ningún ensayo requiere integrar Urdivo, contratar inferencia ni resolver antes los ADR.

#### Estado de las fronteras del punto 2

Las fronteras están acordadas. Las garantías descritas siguen sujetas a comprobación. Las dos matrices siguientes mantienen las responsabilidades, dependencias, garantías, fallos y pruebas por componente.

| Frontera | Pregunta que discrimina las alternativas |
|---|---|
| 2.4 · Workspace y Git | Acordadas 2.4.1 a 2.4.8. Resultados parciales en E1, E2 y E3. |
| 2.5 · Persistencia, memoria operativa y conocimiento externo | Acordada la custodia según dependencia efectiva. Pendiente comprobar la recuperación y la degradación de garantías. |
| 2.6 · Verificación, aplicación y destino | Acordada la imposición cercana al efecto. Pendientes las pruebas de concurrencia y cierre. |
| 2.7 · Urdivo, otros clientes y dominio | Acordado el reconocimiento acotado de decisiones externas. E4 contrastó dos clientes HTTP sintéticos. Queda pendiente la interoperabilidad con productos reales. |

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
| 11 · Urdivo | Origina proyectos y artefactos, organiza tareas, prepara propuestas y registra revisiones locales. | Objetos y decisiones de su ámbito. Puede emitir decisiones vinculantes dentro del mandato que Agent Bus reconoce para el encargo. | Vincular referencias y revisiones sin reinterpretar al actor. Consultar antes de repetir. | Autónomo para trabajo local. Requiere una vía autorizada para actos gobernados por el bus. |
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
| 11 · Urdivo | Condiciona la revisión local al commit y revisión esperados. | Al desconectar conserva su autoridad local, sin asumir el mandato del bus. | Probar dos clientes, pérdida de respuesta y sustitución del candidato. | [Contraste de ambos productos](10-urdivo.md). Las entradas [HTTP](../../../src/agent_bus/core/bus.py#L786) y [MCP](../../../src/agent_bus/mcp/server.py#L493) requieren pruebas de equivalencia. |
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
