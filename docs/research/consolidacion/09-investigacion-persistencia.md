# Persistencia y recuperación económica para agentes

**Trabajo futuro · 15 de diciembre de 2026 · Sin selección tecnológica.** Esta investigación deriva de la [decisión 1.3 ya consolidada](05-arquitectura.md#13-reemplazabilidad-de-los-participantes). No reabre sus principios ni autoriza implementación, dependencias, migraciones o un proyecto independiente.

**Pregunta.** ¿Podemos recuperar para la próxima acción la información autorizada, vigente y suficiente a un coste total razonable con los recursos actuales? Si queda una brecha, ¿se resuelve con una consulta, una representación, una mejora de almacenamiento o una responsabilidad propia de Agent Bus que se repite entre motores?

Guardar un expediente grande, localizar una prueba y preparar una entrada breve y fiable para un modelo son problemas medibles por separado. Un motor puede ahorrar espacio sin reducir la cantidad de texto que debe interpretar el agente. Una vista breve puede ahorrar tokens y aumentar la investigación repetida. La unidad de valor será una continuación aceptable y verificable.

## Punto de partida que debemos intentar conservar

| Recurso disponible en `12f3316` | Primer uso a evaluar sin añadir infraestructura | Límite que debe medirse |
|---|---|---|
| [Base del proyecto](../../../src/agent_bus/reputation/database.py#L220), tareas, [decisiones](../../../src/agent_bus/core/decisions.py#L14) y auditoría | Resolver por proyecto, identidad, tarea, criterio, dependencia y vigencia antes de buscar por similitud. | Cobertura de relaciones, selección de decisiones sustituidas, coste de consulta y consistencia al cambiar el titular. |
| [Artefactos](../../../src/agent_bus/core/artifacts.py#L69), Git y archivos autorizados | Usar identificador, huella, tamaño, versión y procedencia para descubrir contenido antes de abrirlo. | Un hash acredita coincidencia de bytes. El almacén usa identificadores por publicación y escribe los bytes antes de la fila. Medir repetición real, referencias huérfanas y recuperación de archivos sin commit. |
| [Pendientes paginados](../../../src/agent_bus/core/coordination.py#L133), [eventos](../../../src/agent_bus/core/events.py#L166) y [contexto de proyecto](../../../src/agent_bus/core/bus.py#L1681) | Evaluar vista mínima por responsabilidad y ampliación bajo demanda desde datos existentes. | Un cursor de entrega no representa un punto recuperable del trabajo. El contexto global puede incluir datos irrelevantes o desactualizados. |
| [Registro de uso](../../../src/agent_bus/core/usage.py#L25) y [plan de medición](07-validacion.md#qué-se-mide) | Contrastar llamadas, tiempos y costes con una hoja de observación independiente por intento y petición. | Los cargos desconocidos y las asociaciones aproximadas impiden afirmar ahorro completo. No sumar dos veces la misma entrada en caché. |

**Orden de comparación.** Medir primero el recorrido actual. Luego aislar el efecto de filtrar por permisos, seleccionar por vigencia, ordenar por relevancia y entregar por niveles con el mismo almacenamiento. Mantener fija la representación al cambiar el mecanismo de consulta. Solo evaluar otra tecnología ante un cuello de botella observado. Una hoja preparada manualmente puede simular una vista para medir su utilidad, pero no acredita generación determinista automática.

## Hipótesis refutables

| Hipótesis | Comparación y datos | Criterio para conservar o descartar |
|---|---|---|
| H1 · La actividad permite distribuir el coste de retención. | Comparar una única política con trabajo activo, reciente y archivado. Separar frecuencia de lectura, criticidad y antigüedad. Simular reactivación de expedientes antiguos y una restricción vigente rara vez consultada. | Conservar niveles solo si reducen coste total bajo el límite acordado de recuperación al reactivar y sin ocultar datos críticos. |
| H2 · Varias representaciones ayudan bajo presupuestos distintos. | Comparar índice con metadatos, ficha compacta, secciones ampliables y originales. Variar presupuesto y papel del receptor. Medir omisiones, ampliaciones y tiempo hasta la primera acción útil. | Si la recuperación progresiva necesita más consultas y resulta más costosa para igual calidad, preferir la ficha suficiente. Si lo obligatorio no cabe, acotar el trabajo o detenerse. |
| H3 · Instantáneas y cambios diferenciales reducen escritura y reconstrucción. | Contrastar copias completas, deltas y combinación periódica. Cortar durante la escritura, alterar un delta, retirar una fuente y recuperar desde distintas profundidades. | Exigir equivalencia del estado reconstruido o detección explícita del hueco. Descartar una cadena cuyo tiempo de reproducción o riesgo de pérdida exceda el presupuesto acordado. |
| H4 · Deduplicar contenido aporta valor sin confundir identidades. | Medir huellas repetidas y coste de calcularlas. Usar bytes idénticos con autores, tareas, permisos y vencimientos diferentes. Probar retiro de una referencia y restauración de la otra. | Conservar procedencia y retención por referencia, con acceso aislado y sin revelar existencia en otro proyecto. Descartar si el ahorro neto es irrelevante. Empezar dentro de un proyecto. |
| H5 · La búsqueda requerida depende de la pregunta. | Comparar filtros estructurados por identificador y estado, texto por términos, relaciones explícitas para dependencias y sustituciones y similitud semántica para paráfrasis. Usar consultas con respuestas conocidas y distractores obsoletos. | Medir proporción de hechos requeridos recuperados, precisión entre los primeros resultados, evidencia útil por token, latencia y coste de indexar. Justificar semántica solo por ganancia adicional con condiciones de seguridad equivalentes. |
| H6 · El formato conveniente en disco puede diferir del que recibe el modelo. | Representar la misma información con formatos distintos. Medir espacio, serialización, bytes transmitidos, tokens por modelo, comprensión y reconstrucción exacta de campos obligatorios. | Rechazar cualquier representación que pierda restricciones, alcance, valores nulos relevantes o identidad de fuentes. Contabilizar la conversión hasta la entrada efectiva del modelo. |
| H7 · La recuperación básica puede funcionar sin inferencia auxiliar. | En frío, con el expediente autorizado y suficiente, retirar la conversación, desactivar inferencia auxiliar, reconstruir referencias y comparar con una rúbrica independiente. Repetir con fuente crítica ausente. | Exigir cero llamadas auxiliares, recuperación de todas las condiciones obligatorias disponibles y bloqueo explícito de la acción afectada si falta una de ellas. La inferencia usada después para resolver se contabiliza aparte. |
| H8 · Una capa propia solo aporta valor si existe una responsabilidad recurrente independiente del motor. | Identificar dónde se pierde vigencia, procedencia o presupuesto al cambiar de cliente, fuente o almacenamiento. Comparar consulta directa, vista derivada y comportamiento compartido en dos recorridos reales. | Si basta una consulta o ajuste local, cerrar la investigación para ese caso. Considerar una abstracción acotada solo si una regla repetida reduce errores o coste de mantenimiento con beneficio medido y sin otra autoridad editable. |

## Economía del aislamiento

**Extensión futura de H3 y H4.** Comparar una copia completa de referencia con copia en escritura (copy-on-write), instantáneas incrementales, capas compartidas, clonación y deduplicación. Pueden combinarse. Variar una condición cada vez sobre la misma base autorizada. Medir espacio físico adicional, tiempo y coste de preparación, primera escritura, transferencia, recuperación, verificación y retirada al crecer el número de alternativas.

Usar el [relevo Odoo](07-validacion.md#relevo-de-claude-a-codex-en-odoo) y dos estrategias que divergen desde el mismo corte. Comprobar aplicabilidad, integridad y permisos antes de reutilizar contenido inmutable. Alterar una copia, retirar una referencia y perder una capa de origen. Descartar ahorros que introduzcan interferencia, revelen materiales privados, impidan detectar una restauración incompleta o incumplan la recuperación requerida. Evaluar por separado código, datos y filestore. Una comparación de espacio no demuestra coherencia entre recursos. Sin selección tecnológica.

**Medición del [ensayo de aislamiento](07-validacion.md#variantes-del-relevo).** Comparar la misma tarea y base con uno y varios participantes. Repetir con y sin reutilización autorizada. Informar por estrategia, fase y participante, incluidos fallos.

| Métrica | Medición propuesta |
|---|---|
| Almacenamiento incremental | Bytes físicos adicionales al incorporar cada participante y tras sus escrituras. Separar base común, copias privadas y espacio retenido al terminar. |
| Preparación | Tiempo hasta disponer de materiales y entorno comprobados. Separar espera de reserva de trabajo efectivo. |
| Recursos adicionales | Segundos de CPU, memoria máxima, bytes de lectura, escritura y transferencia frente al control comparable. |
| Reutilización | Bytes lógicos reutilizados sobre materiales elegibles y ahorro físico observado. Contar la base compartida una sola vez. |
| Esperas | Tiempo bloqueado por reservas por participante, frecuencia de espera y efecto sobre la duración total. |
| Conflictos | Casos por operaciones concurrentes comparables, separados por ámbito, prevención, detección y efectos que escaparon al control. |
| Retrabajo | Cambios rehechos, pruebas repetidas, minutos humanos, tokens y coste para obtener un candidato verificable. Separar repeticiones previstas de trabajo perdido por interferencia. |

Comparar costes únicamente bajo garantías equivalentes. Una estrategia barata que incumple el aislamiento requerido se registra como fallo. Si la infraestructura no permite atribuir una métrica, conservar el dato agregado e indicar la limitación.

## Coste de conservar una aceptación

**Investigación futura de 2.4.7.** Usar la [auditoría tras retirar materiales](07-validacion.md#auditoría-tras-retirar-materiales). Comparar conservación completa, caducidad por edad y retención según garantías sobre una misma carga sintética. Variar años simulados de actividad, participantes, tamaño de artefacto, duplicación, reutilización entre objetivos, frecuencia de auditoría y caducidad de fuentes. Separar materiales únicos, copias regenerables, informes, registros de decisión, índices y respaldos.

Medir bytes físicos y crecimiento por aceptación y periodo, coste de mantener referencias e índices, tiempo y coste de consulta, reexamen, restauración, repetición y eliminación comprobada. Contar también decisiones que ya no se pueden explicar, pruebas inaccesibles, objetos huérfanos y retiradas que dañan otro trabajo. Comparar el coste acumulado por aceptación que aún satisface sus compromisos, informando también el total de aceptaciones y pérdidas. Si dos políticas prometen garantías distintas, presentar el coste de cada garantía por separado. Ninguna cifra de antigüedad ni tecnología queda seleccionada.

Medir almacenamiento lógico por objetivo y físico incremental al incorporar otro consumidor, sin cargar varias veces la misma copia. Informar redundancia, proporción de materiales reutilizados y restauraciones satisfactorias sobre intentos por propósito. Estimar el valor neto del conocimiento reutilizado comparando trabajo evitado con el coste de selección editorial, custodia, revalidación y adaptación. Declarar incertidumbre y evitar contar dos veces el mismo ahorro.

Contrastar conservar, archivar y reconstruir a igualdad de garantías. Incluir frecuencia de uso, cómputo, transferencia, demora y coste de recuperaciones fallidas durante todo el ciclo de vida. Identificar cuándo conservar sale más barato que reconstruir. Excluir opciones que incumplan obligaciones aunque parezcan más económicas.

## Formatos y tecnologías por evaluar en su ámbito

Las filas son preguntas para una evaluación posterior. No se asume compatibilidad, rendimiento ni disponibilidad de ninguna extensión en el entorno del proyecto.

| Representación | Dónde compararla | Caso que podría invalidarla |
|---|---|---|
| Markdown | Notas originales y vistas humanas con secciones y referencias. | Regenerar borra una anotación o una instrucción histórica se interpreta como vigente. |
| JSON | Intercambio estructurado de objetos heterogéneos con tipos y validación. | Coste excesivo de claves repetidas o pérdida de precisión al convertir. |
| JSONL | Registros incrementales y lectura parcial por entrada. | Última línea incompleta, reordenación o duplicación tras reinicio. |
| [TOON](https://github.com/toon-format/spec) | Presentación compacta de colecciones al modelo frente a JSON y tablas equivalentes. | Datos anidados, campos irregulares, escape o errores de interpretación compensan el ahorro de tokens. |
| Tablas de texto, CSV o TSV | Filas homogéneas, comparaciones y resultados de consulta. | Campos multilínea, relaciones o nulos ambiguos deterioran interpretación o reconstrucción. |
| Binario o columnar | Almacenamiento, transporte interno o consulta analítica antes de preparar una vista legible. | Costes de lectura parcial, conversión y herramientas superiores al ahorro de espacio. |

| Necesidad que activaría el estudio | Candidatos para comparar después | Pregunta de descarte |
|---|---|---|
| Búsqueda por términos insuficiente en los datos actuales | SQLite FTS5 frente a consultas y filtros convencionales | ¿Mejora recuperación y latencia una vez contabilizadas actualización, borrado y reconstrucción del índice? |
| Contención o acceso concurrente con requisitos medidos | PostgreSQL frente al despliegue SQLite actual | ¿Compensa la operación de otro servicio para la concurrencia y disponibilidad reales? |
| Pérdidas de recuperación al usar paráfrasis | pgvector frente a búsqueda textual y relaciones explícitas | ¿Qué añade la similitud después de limitar el alcance autorizado, incluyendo generación, actualización y coste de vectores? |
| Análisis histórico que interfiere con el trabajo activo | DuckDB y Parquet, distinguiendo motor de consulta y formato de archivo | ¿Basta una lectura analítica separada sin duplicar autoridad ni perjudicar la reconstrucción? |
| Acceso intensivo por clave o escritura incremental | RocksDB y LMDB frente al almacenamiento existente | ¿Se justifica reconstruir índices, transacciones requeridas, mantenimiento y respaldo para este patrón? |
| Artefactos voluminosos o fríos | Almacenamiento de objetos frente a archivos locales por proyecto | ¿Compensan transferencia, latencia, ciclo de vida, restauración y control de acceso? |
| Consultas frecuentes de proyecciones repetibles | Valkey frente a recomputación o reutilización local | ¿Sobrevive la ventaja a invalidaciones, reinicios y revocaciones? La recuperación debe seguir funcionando con la caché vacía. |

## Referencias y preguntas de lectura

Revisar versiones, licencias, pruebas y límites al comenzar la evaluación. Los siguientes son puntos de entrada para investigar, sin atribuirles garantías ni recomendar su adopción.

- [OpenViking](https://github.com/volcengine/OpenViking) y [Letta](https://github.com/letta-ai/letta). Comparar organización por niveles, contexto activo y recuperación de material externo. ¿Qué permanece al reemplazar al participante?
- [Mem0](https://github.com/mem0ai/mem0) y [Hindsight](https://github.com/hindsightai/hindsight). Examinar selección y actualización de recuerdos, procedencia, contradicciones, olvido y coste de inferencia auxiliar.
- [Graphiti](https://github.com/getzep/graphiti). Identificar cuándo las relaciones temporales resuelven preguntas que no bastaría contestar con dependencias o decisiones enlazadas.
- [LangGraph](https://github.com/langchain-ai/langgraph). Contrastar persistencia de ejecución y reanudación con la recuperación del trabajo entre participantes independientes. Examinar repeticiones y efectos externos.
- [Ops Brain, referencia local estudiada](02-ops-brain.md). Contrastar descubrimiento compacto, paginación y ampliación por identificador. Revisar las razones de retirar funciones y el coste de mantenerlas.
- [Jesús Rafael Sánchez, manuscrito v1.2](03-manuscrito.md), pp. 4, 12, 19–24 y 27–30. Contrastar deriva de contexto, selección de fuentes, coste por aceptación y separación entre hechos, procedimientos y conocimiento aprobado. Distinguir sus hipótesis de nuestras mediciones.

## Protocolo y regla de decisión

1. Preparar expedientes desidentificados o sintéticos con trabajo reciente e histórico, dos proyectos con nombres coincidentes, cambios de permiso, fuentes retiradas, decisiones sustituidas, resultados negativos, duplicados y modificaciones pendientes. Fijar consultas y respuestas esperadas antes de medir. Incluir la tarea y los cortes del [experimento de continuidad](07-validacion.md#experimento-de-continuidad-contextual).
2. Calibrar con los datos actuales. Acordar antes de la comparación la mejora mínima útil, límites de latencia y recuperación, margen de calidad, coste de operación y tamaño de muestra. Mantener hardware, permisos, criterios, modelos y versiones comparables. Separar pruebas en frío, caché controlada y estado desconocido. Repetir por bloques y publicar dispersión y fallos, además de promedios.
3. Separar **almacenamiento** (bytes por periodo, copias e índices), **consulta** (lecturas y cómputo), **preparación** (selección, conversión y compactación sin inferencia), **transferencia** (bytes y llamadas), **inferencia** (auxiliar y de resolución) y **reconstrucción** (restauración y reproducción de cambios). Asignar cada cargo a una sola partida. Etiquetar su fase sin sumarlo otra vez. Informar latencias p50 y p95 cuando la muestra lo permita, tokens, minutos humanos, gasto observado, estimaciones y cobertura por separado. Amortizar alta y mantenimiento con un horizonte explícito.
4. Exigir aislamiento entre proyectos antes de mostrar incluso metadatos, revisión de vigencia al leer, procedencia verificable y respeto de revocaciones. Una huella no autoriza el acceso. Una coincidencia semántica no decide quién tiene autoridad. Detener y registrar cualquier exposición, pérdida obligatoria silenciosa o efecto duplicado. Comparar coste por continuación aceptada incluyendo fallos, con calidad comparable.
5. Entregar una matriz de resultados reproducibles y una recomendación por caso. Preferir, en orden de complejidad, **reusar lo actual**, **ajustar consultas, vistas o índices**, **incorporar una capacidad existente** o **proponer una capa propia limitada a la regla que se demostró transversal**. Si falta evidencia, mantener la solución vigente y señalar qué medición cambiaría la decisión.

Una capa propia, si se justificara, podría limitarse a preparar la selección autorizada, vigente y trazable bajo presupuesto. La decisión sobre un motor nuevo, una dependencia o un proyecto separado requeriría evidencia y autorización específicas. Nada de ello se deriva del registro de esta investigación.
