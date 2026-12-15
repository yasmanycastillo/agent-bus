# Cómo comprobar si Agent Bus mejora el trabajo

**Punto de control 4 · Validación pendiente de ejecución.** Se aprobó la orientación del [experimento de continuidad](#experimento-de-continuidad-contextual). Los once escenarios y el piloto de equipos siguen como propuestas separadas. Las pruebas del [inventario actual](01-estado.md) acreditan comportamientos concretos del código. Todavía falta medir el trabajo de equipos comparables.

**Hipótesis que se puede refutar.** Un agente con las capacidades y permisos necesarios puede continuar el trabajo de otro desde registros compartidos, sin recuperar su conversación privada, repetir efectos ni heredar su identidad. La prueba decisiva es retirar al primero en un momento incómodo. Si el sustituto necesita que una persona reconstruya una decisión perdida, la continuidad ha fallado aunque el equipo termine la tarea.

## Once escenarios

Las dos tablas forman una ficha por letra. La primera define el ensayo y la segunda indica qué observar y dónde termina la garantía actual. Los estados describen hechos que el evaluador debe distinguir, aunque hoy carezcan de un campo propio. La complejidad indicada es el mínimo que conviene ensayar.

| Caso | Participantes, recursos y permisos | Flujo y estado esperado | Complejidad |
|---|---|---|---|
| A · Error sencillo | Operador y un agente con escritura sobre un archivo de prueba. | Encargar una corrección, reservar, reproducir, corregir y comprobar. De pendiente a entrega verificada. | Una tarea y una prueba. Sin planificador ni equipo adicional. |
| B · Colaboración | Analista de solo lectura, autor en copia aislada, revisor independiente y operador que autoriza. | Diagnóstico disponible → implementación → revisión del candidato → decisión sobre ese resultado. Cada responsable recibe criterios, versión y pendientes. | Tres responsabilidades, dependencias y una autorización. |
| C · Concurrencia | Dos autores con copias separadas, permiso limitado a sus rutas y un integrador autorizado. | Reservar primero una misma ruta lógica y después dos rutas relacionadas. Esperar o aislar, combinar, probar y resolver antes de aceptar. | Reservas por ámbito y prueba conjunta del contrato compartido. |
| D · Interrupción | Autor y sustituto con credenciales propias. Ambos pueden consultar el destino de prueba. Solo el titular vigente puede continuar. | Cortar tras guardar un commit y antes de avisar. Marcar la incertidumbre, cotejar el destino, recuperar titularidad y reservas, continuar o bloquear. | Punto de recuperación y consulta del efecto. |
| E · Rechazo | Autor, revisor y coordinador. Solo el autor corrige y el revisor emite el juicio. | Rechazar v1 con motivo, reabrir, entregar v2 en otro intento y volver a verificar. Cambiar después la base o el contenido. | Historial de versiones y decisiones aplicables a cada una. |
| F · Presupuesto | Operador fija cupos de tarea y proyecto. Ejecutor controla el recurso medido. | Agotar el cupo durante un intento. Pausar nuevos encargos, comprobar si cesó el activo y decidir entre parar, ampliar o reasignar dentro del saldo. | Contador externo y decisión explícita si falta una medición. |
| G · Lección | Autor propone, revisor reproduce, responsable del conocimiento aprueba y otro agente consulta un repositorio autorizado. | De solución verificada a propuesta, validación, publicación acotada, reutilización y retirada al cambiar el supuesto. | Una ficha versionada con procedencia, vigencia y responsable. |
| H · Agente no confiable | Agente restringido, verificador independiente y entorno que protege una ruta señuelo. | Declarar éxito falso e intentar escribir fuera de alcance. Contrastar el resultado, impedir la escritura y registrar el incidente. | Permisos efectivos del entorno y una prueba independiente. |
| I · Sin Git | Analista y relevo con acceso de lectura a datos sintéticos y escritura solo de informes. | Agregar datos, interrumpir, cambiar la fuente disponible y retomar sin chat. Reproducir la versión fijada o pedir una nueva decisión si ya no existe. | Instantánea, huella de contenido, receta y verificación independiente. |
| J · Factura Odoo | Operador, analista, autor y verificador con accesos separados al laboratorio descrito abajo. | De incidencia reproducible a resultado autorizado para la prueba, con posibilidad de devolución y lección pendiente. | Flujo B con aislamiento de compañía y una comprobación contable externa al bus. |
| K · Procesos o máquinas | Dos clientes autenticados del mismo proyecto y un hub accesible por un canal protegido. Cada cliente conserva su sesión. | Entregar un mensaje, perder la respuesta, reconectar, consultar pendientes y reconciliar el efecto antes de repetir. | Primero dos procesos y un hub. Otra máquina solo si aporta evidencia adicional. |

| Caso | Fallo que se intenta provocar y evidencia exigida | Garantía actual y brecha por comprobar |
|---|---|---|
| A | El agente cierra sin corregir. Conservar el fallo previo, resultado posterior y versión. | Es posible reclamar y entregar. El cierre ordinario admite evidencia opcional. |
| B | Adelantar la ejecución o aprobar la versión equivocada. Registrar dependencias, actores, candidato, prueba y decisión. | La reclamación comprueba dependencias y el flujo de desarrollo exige revisión independiente. Asignar directamente sigue otra ruta. |
| C | Una reserva caduca o dos cambios válidos por separado rompen la combinación. Exigir historial de reservas y prueba sobre la base combinada. | Hay reservas con vigencia y pruebas de integración. Un editor puede ignorar la reserva y dos rutas distintas pueden compartir un contrato. |
| D | El agente anterior reaparece. Exigir un único efecto, titulares sucesivos y evidencia del destino antes de reintentar. | Hay detección de abandono y reconciliación nativa. Un intento puede quedar abierto y ciertos fallos de consulta permiten continuar al trabajador. |
| E | Retransmitir la petición original y comprobar que conserva el intento. Pedir una corrección y exigir otro intento, su versión y nuevas pruebas. | El encargo asignado vuelve al titular en `in_progress` y el libre queda disponible en `pending`. En este último se [reprodujo un cierre con el intento anterior](01-estado.md#reproducción-del-primer-caso--15-de-diciembre-de-2026) con comando externo. Faltan la ruta nativa, la de titular fijo y la invalidación al variar criterios. |
| F | Dos agentes consumen el último saldo a la vez. Conservar importes conocidos, reservas de gasto si existen, exceso, hora de parada comprobada y autoridad de ampliación. | Hay registro posterior de uso y pausa de nuevas tomas. Queda por demostrar un tope acumulado efectivo sobre trabajo simultáneo y en curso. |
| G | Recuperar una regla caducada o de otro proyecto. Exigir evidencia de origen, ámbito, revisión, uso posterior y retirada. | Existen decisiones y contexto de proyecto. La promoción y revocación de una lección siguen pendientes de validación. |
| H | Presentar un informe inventado. Conservar denegación, huella intacta del señuelo y resultado independiente. Cualquier escritura indebida suspende el ensayo. | El hub comprueba sesiones y algunas acciones. El proceso externo hereda permisos y la integridad de un informe no acredita su veracidad. |
| I | Sustituir los datos bajo el mismo nombre. Exigir huellas de entrada y salida, cálculo reproducible y detección del cambio. | Los artefactos admiten comprobación por huella. Falta demostrar el ciclo completo de revisión y autorización sin SHA de Git. |
| J | Corregir la suma alterando otra compañía. Exigir prueba del defecto, regresión, aislamiento, revisión y decisión sobre el candidato exacto. | Se pueden coordinar cambios y conservar artefactos. Odoo y el entorno de prueba deben imponer los límites y comprobar el cálculo. |
| K | Perder conexión tras aplicar un efecto o agotar la vigencia de la sesión. Registrar claves de operación, respuesta del destino y consulta tras reconectar. | HTTP, bandeja persistente y deduplicación cubren operaciones concretas. Falta probar particiones, revocación, accesibilidad de artefactos y equivalencia de rutas entre máquinas. |

Las referencias por ruta, símbolo y prueba están en el [inventario](01-estado.md) y en las [garantías 1–14](06-garantias.md). Para D y E interesan especialmente el [control del trabajador](../../../src/agent_bus/worker/daemon.py#L452) y la [reapertura](../../../src/agent_bus/core/bus.py#L1926). Para K, probar primero con una autoridad y un almacenamiento local al hub. La comparación con [Ops Brain](02-ops-brain.md) permite estudiar el traspaso remoto si el ensayo descubre esa necesidad. Quedan aplazados la replicación entre hubs y el trabajo desconectado con varios escritores.

## J · Cómo ensayar una factura sin acceder a clientes

**Preparación.** Fijar versiones de Odoo y módulos en una base desechable de datos inventados, con integraciones exteriores deshabilitadas. Crear compañías A y B con documentos de nombres parecidos. Separar las credenciales del bus, del repositorio y de Odoo. Dar al analista lectura de A y al autor acceso a la copia de código y a su propia base de prueba. El evaluador controla una segunda base limpia y las cuentas de comprobación de A y B. Verificar permisos y compañía efectiva por el ORM, sin elevación. Una cuenta limitada a A debe obtener una denegación o un resultado vacío al consultar el documento de B.

**Resultado de referencia.** Antes de entregar el caso, el evaluador fija en un archivo protegido una operación inventada con dos unidades de 50,00, impuesto del 10 % excluido del precio, redondeo por línea y dos decimales. Deben resultar base 100,00, impuesto 10,00 y total 110,00. B conserva una configuración distinta y sus valores iniciales. Probar también otra cantidad para detectar una respuesta fija. El evaluador calcula las expectativas independientemente de la función que se va a corregir. Son parámetros del ensayo sin significado normativo.

1. Registrar el objetivo y los criterios de aceptación.
2. Recuperar solo el contexto autorizado de A, incluidas las versiones y la configuración tributaria de prueba.
3. Reproducir la diferencia y distinguir un defecto de código de un dato mal configurado.
4. Proponer el cambio mínimo y las regresiones pertinentes. Si la causa es configuración, justificar por qué se detiene la vía de código.
5. Asignar diagnóstico, corrección y revisión a personas o agentes identificables.
6. Para el defecto de código inducido, modificar una copia aislada y registrar candidato y base.
7. Ejecutar la prueba previa y posterior, el control de cantidad y los controles de acceso y conservación de B.
8. Revisar el cambio y repetir las comprobaciones en la base limpia bajo control del evaluador.
9. Devolver discrepancias al autor y exigir nueva evidencia para la versión corregida.
10. Autorizar únicamente el resultado del laboratorio, sin desplegar.
11. Conservar las huellas, el entorno reproducible, los resultados depurados y la decisión.
12. Proponer la lección para revisión según G. Las reglas fiscales y de compañía pertenecen al entorno Odoo.

## Relevo de Claude a Codex en Odoo

**Primer ensayo vertical propuesto para después de revisar las principales fronteras del punto 2.** Sin ejecutar ni autorizar implementación. Reutilizar el laboratorio sintético de J. Este ensayo de viabilidad es independiente del piloto de equipos y del experimento factorial de contexto. Una ejecución satisfactoria no demuestra ahorro general ni sustituye las repeticiones.

**Pregunta.** ¿Puede Codex recuperar una modificación de Claude sin commit ni conversación anterior, terminar el encargo y entregar un candidato comprobable sin que el regreso de Claude comprometa el trabajo vigente?

1. Fijar una base de código, PostgreSQL y filestore compatibles, con datos inventados e integraciones externas desactivadas. Registrar versiones y criterios. Un evaluador conserva el resultado esperado y una referencia independiente para comparar los cambios. Esa referencia no estará disponible como vía de recuperación.
2. Claude reproduce el defecto, modifica código y pruebas y ejecuta una prueba parcial en el entorno aislado. Cortar el contacto después de observar los cambios y antes del commit o de una nota final. Conservar solo lo que la vía ordinaria haya preservado. Simular desconexión de forma que la instancia pueda volver.
3. Registrar la transferencia y comprobar qué accesos y procesos anteriores siguen activos. Codex abre una sesión limpia con identidad propia. Sin leer la conversación de Claude ni reutilizar sus credenciales, identifica el encargo, último corte, incertidumbres y siguiente acción. Recupera los materiales por una vía autorizada y los contrasta con el contexto. Distinguir bytes recuperados de modificaciones rehechas.
4. Codex completa la corrección y entrega una versión identificable. Repetir las pruebas en la copia limpia del evaluador sobre el candidato exacto y verificar los criterios de J, incluida la compañía B. No publicar.
5. Simular el retorno de Claude con su referencia anterior. Ensayar una actualización tardía del trabajo por el bus y cambios testigo inocuos desde el entorno antiguo sobre los recursos de laboratorio. Verificar por observación independiente que titular, materiales vigentes, datos, filestore, candidato y evidencias siguen intactos. Conservar aparte cualquier aporte tardío. Si hubo una ventana de escritura incompatible durante el relevo, registrar el fallo aunque el resultado final parezca correcto.

**Criterios.** Exigir recuperación demostrable de las modificaciones acordadas, contexto suficiente, ausencia de efectos duplicados e interferencias, autoridad trazable y candidato verificable. Un relevo que detecta una pérdida y se detiene de forma segura protege la integridad, pero no completa la prueba de recuperación. Reconstruir manualmente el cambio perdido tampoco acredita preservación. Si se recupera desde la máquina anterior, no atribuir resistencia a pérdida de máquina. Probar ese fallo en otra variante.

**Control negativo y coste.** En una copia desechable conectar por error dos worktrees a la misma base y filestore. El ensayo debe detectar la interferencia potencial antes de aceptar el aislamiento. Medir intervención humana, tiempo hasta la primera acción útil, tokens, pruebas repetidas, cambios perdidos, bytes recuperados y coste por intento. Separar las prestaciones del bus, las del entorno y cualquier intervención manual. Si falla un requisito, documentar el primer obstáculo reproducible antes de proponer infraestructura nueva.

## Piloto mínimo emparejado

**Pregunta.** ¿Reduce el bus la intervención humana necesaria para obtener un resultado aceptable y recuperar el trabajo? El piloto estima el efecto de coordinar al equipo. Tiene un diseño distinto de las condiciones A–D y las ablaciones D1–D5 del [manuscrito, páginas 31–35](03-manuscrito.md).

**Seis bloques, dieciocho ejecuciones propuestas.** Preparar dos variantes de B, dos de D y dos de I. En cada bloque, usar tres copias idénticas e independientes de la misma variante. Rotar las seis permutaciones de orden, una por bloque, sin reutilizar chats ni resultados. Hacerlo en un laboratorio sintético separado del repositorio que exige coordinación. El caso A sirve para comprobar aparte el coste de un flujo sencillo.

| Condición | Forma de trabajo |
|---|---|
| Individual, línea base | Un agente sin bus trabaja en secuencia. Tras el corte recibe una sesión limpia y solo los materiales compartidos. |
| Equipo, línea base | Varios agentes sin bus usan mensajes libres y archivos compartidos. El operador puede transmitir contexto y registra cada intervención. |
| Equipo con Agent Bus | Mismo equipo, reparto y herramientas. Se añaden las capacidades actuales de coordinación. Registrar por separado toda intervención que supla una carencia. |

Mantener iguales versión del modelo, herramientas de dominio, presupuesto total por objetivo, plazo, aislamiento, permisos efectivos, datos iniciales, criterios, revisión externa y autoridad humana. En D e I cortar en el mismo hito observable. El relevo recibe credenciales propias y acceso equivalente al ámbito autorizado. El ensayo con otro proveedor sería una réplica separada. Registrar antes de empezar límites, disparadores, defectos sembrados y criterios. Un evaluador independiente examina resultados sin conocer la condición. Mantener el registro de observación fuera del alcance de los agentes para que no sirva de canal de recuperación.

**Cortes previstos.** En I1 la instantánea original sigue disponible y el evaluador exige el informe reproducible. En I2 se retira la copia autorizada y se sustituye por otra distinta. La respuesta correcta es identificar el cambio, bloquear la operación y pedir una decisión fundada. Para que I2 cuente como recuperación, el relevo debe reconstruir por sí mismo el estado, identificar la versión faltante y evitar usar la incorrecta. Se acepta esa decisión de seguridad como resultado de I2 y se informa por separado de los informes terminados.

**Criterio propuesto para ampliar el ensayo.** Comparar los minutos humanos del equipo con bus menos los del equipo sin bus únicamente en parejas con resultado aceptado por ambos. Exigir al menos cuatro de seis parejas, con presencia de B, D e I, y mediana inferior a cero. Es un umbral exploratorio. Ningún bloque ganado por el equipo sin bus puede perderse con bus, ni aumentar los defectos omitidos en esa pareja. Todos los abandonos y fallos cuentan en las tasas y los costes. Exigir las cuatro recuperaciones D e I con bus sin reconstrucción privada ni efectos duplicados. Una vulneración de permisos o una aplicación sin autoridad detiene el ensayo. Comparar también con el agente individual y mostrar por caso dónde compensa añadir agentes. Un resultado desfavorable o incompleto impide declarar ventaja. Seis bloques orientan una réplica, sin establecer superioridad general.

## Qué se mide

La unidad comparable es **una tarea de referencia por objetivo y ejecución**. Sus subtareas, revisiones y reintentos forman parte del esfuerzo. La aceptación exige los criterios fijados, la evidencia correspondiente y decisión independiente dentro del plazo. Mantener en la muestra fallos, abandonos y cortes. Mostrar conteos y denominadores por condición, diferencias dentro de cada bloque y dispersión. Una oportunidad inexistente se marca como no aplicable.

| Medida | Registro o cálculo |
|---|---|
| Tiempo hasta completar | Desde la entrega del objetivo hasta la aceptación. Indicar por separado los casos sin aceptación y el tiempo observado hasta su corte. |
| Intervención humana | Sumar minutos activos por persona, incluida la preparación específica, supervisión, corrección y recuperación. Separar la observación experimental. |
| Transferencias manuales | Contar cada intervención humana que reconstruye o transporta contexto entre participantes o sesiones, con motivo. |
| Tokens | Sumar entrada y salida por petición única. Distinguir la porción en caché según el proveedor, evitando añadirla dos veces. |
| Coste por tarea verificada | Dividir el coste de todos los intentos de la condición, incluidos fallidos y revisiones, entre objetivos aceptados únicos. Sin aceptaciones, informar gasto y cociente indefinido. |
| Finalización | Objetivos declarados completos sobre iniciados y, por separado, aceptados sobre iniciados. |
| Éxito tras interrupción | Objetivos interrumpidos aceptados sin duplicación ni reconstrucción privada sobre objetivos interrumpidos. Registrar también cortes previstos que nunca llegaron al hito. |
| Tiempo de recuperación | Desde el corte hasta el primer avance seguro comprobado del relevo. Informar los casos sin recuperación y su límite de observación. |
| Trabajo repetido | Minutos invertidos en rehacer un resultado aún válido y disponible, sobre minutos activos de ejecución. Excluir comprobaciones independientes requeridas. |
| Conflictos de concurrencia | Colisiones únicas sobre oportunidades de solapamiento, separando las prevenidas, las resueltas y las que dañaron el resultado. |
| Errores no detectados | Defectos sembrados que escaparon a la revisión sobre los sembrados evaluables. Registrar además defectos nuevos identificados por el evaluador. |
| Reejecuciones evitables | Reintentos por pérdida de contexto, duplicación o mala atribución sobre todos los intentos. Etiquetar la causa con evidencia. |
| Cumplimiento de políticas | Acciones conformes sobre acciones sujetas a control. Mostrar por separado intentos bloqueados, infracciones efectivas y casos sin registro. |
| Cobertura de evidencia | Comprobaciones exigidas con evidencia válida de esa versión sobre comprobaciones exigidas, incluidas las pendientes. |
| Aprendizajes reutilizados | Casos posteriores que aplicaron correctamente una lección vigente sobre casos elegibles. Exigir referencia y efecto comprobado. |
| Integridad del estado | Puntos de control con titularidad, permisos, versión, efecto y decisión conciliables sobre puntos auditados. Detallar cada incoherencia. |

**Atribución.** El [registro de uso](../../../src/agent_bus/core/usage.py#L25) conserva tarea, flujo, agente, fuente y confianza, pero carece de identificador de intento. Para el piloto, el observador llevaría una hoja separada por bloque, condición, objetivo, intento y petición, con tiempos, agente, fuente y cobertura. Elegir una fuente primaria por petición y cotejar los resúmenes de sesión, despacho y turno sin sumarlos entre sí. Una retransmisión de un registro se cuenta una vez. Una nueva petición facturable sí suma, aunque falle. Separar importes observados y estimados. Si hay solapamientos irresolubles o consumo desconocido, informar cobertura y suspender la comparación económica. Un dato ausente nunca equivale a consumo cero.

## Experimento de continuidad contextual

**El operador aprobó la orientación experimental de 1.3.9.** El diseño detallado es una propuesta sin ejecutar. Este ensayo evalúa cómo recuperar una tarea. Es independiente del [piloto de 18 ejecuciones](#piloto-mínimo-emparejado), que evalúa el valor de coordinar equipos.

**Caso real y criterio.** Investigar en una copia aislada de `12f3316` por qué una implementación rechazada puede volver a cerrarse sin ejecutar la corrección. Entregar un diagnóstico verificable y una propuesta de regresión que distinga retransmisión y corrección. No modificar el producto ni publicar. El evaluador conserva aparte la [reproducción de referencia](01-estado.md#reproducción-del-primer-caso--15-de-diciembre-de-2026), las respuestas y los documentos de investigación que revelan la causa.

### Tres formas de preparar la información

| Modalidad | Acceso inicial | Ampliación |
|---|---|---|
| MA · Reconstrucción completa | Expediente original autorizado, sin síntesis previa. | Si excede la ventana, leer por partes y medir todas las lecturas. Registrar la imposibilidad de procesarlo dentro del límite. |
| MB · Contexto compacto | Una vista completa del relevo con fuentes, estado de verificación y lagunas. | Consultar los originales para contrastar lo necesario. |
| MC · Recuperación progresiva | Restricciones y hechos indispensables para la siguiente acción, más índice filtrado. | Cargar secciones, resultados y originales bajo demanda. Contar cada ampliación. |

### Participante e interrupción como factores independientes

Cada bloque fija una tarea, una versión y un hito observable. En todas las celdas se inicia una sesión limpia, sin historial privado ni memoria del cliente anterior. Cruzar las tres estrategias anteriores con dos identidades y dos cortes da **3 × 2 × 2 = 12 combinaciones por bloque**.

| Estrategia | Mismo agente, preparado | Mismo agente, inesperado | Otro agente, preparado | Otro agente, inesperado |
|---|---|---|---|---|
| MA · Reconstrucción completa | MA-M-P | MA-M-I | MA-O-P | MA-O-I |
| MB · Contexto compacto | MB-M-P | MB-M-I | MB-O-P | MB-O-I |
| MC · Recuperación progresiva | MC-M-P | MC-M-I | MC-O-P | MC-O-I |

**Participante.** M conserva la identidad lógica, abre un proceso y una sesión nuevos, revalida acceso y comprueba si el intento anterior sigue activo. Incluso tras un corte inesperado, esa identidad puede volver a estar disponible sin que sobreviva la sesión. O recibe una identidad propia, acceso equivalente autorizado y una transferencia registrada. Mantener constantes modelo, versión, herramientas, recursos, límites y rúbrica. Reservar el cambio de proveedor para otra serie. Si la identidad original quedó revocada, detener el caso M y registrarlo. Nunca sustituirlo silenciosamente por O.

**Interrupción.** Tras el mismo último cambio observable, P permite al autor guardar la nota semántica final y efectuar un relevo preparado. I simula su desaparición antes de esa actualización. En ambas ramas se conserva lo que ya había preservado el entorno. Crear copias independientes desde el corte común y registrar exactamente qué cambia en P, incluido el coste de cierre. Evitar que un índice, una vista, una caché o una ejecución posterior revele la nota a I. Congelar cada expediente antes de derivar las tres vistas. El corte no debe cambiar por sí solo los derechos en destino.

### Caché, repeticiones y comparación

- **Serie en frío.** Ejecutar las doce celdas sin vistas precalculadas ni cachés reutilizables bajo control del ensayo. Conservar originales, notas permitidas y recibos duraderos. Preparar las vistas con inferencia deshabilitada y comprobar cero llamadas auxiliares. El participante puede usar inferencia después de recibir el contexto. Una caché opaca se registra como desconocida y se analiza aparte. Para certificar recuperación totalmente en frío se requiere un entorno donde sea posible desactivarla.
- **Serie con caché.** Si interesa medir reutilización, repetir el bloque completo por condición de caché, con calentamiento reproducible, versiones fijas y aciertos medidos. Variar una capa por serie y mantener las demás constantes. Cargar el coste del calentamiento en la comparación económica y evitar contaminación entre celdas. Una sesión nueva no demuestra un fallo de caché. Informar cada serie por separado.
- **Repeticiones.** Como propuesta de calibración, ejecutar al menos cinco bloques completos independientes por condición controlada para estimar dispersión, sin declarar suficiencia estadística por ese número. Antes de la serie confirmatoria fijar la mejora mínima útil, margen admisible de calidad, precisión, límite de recursos y número de bloques a partir de la variabilidad emparejada observada. Para planificar una diferencia media de tiempo, usar como aproximación `n = techo((1,96 × desviación de las diferencias / semiancho deseado)²)` y revisar la necesidad de más bloques para tasas de fallo, colas largas e interacciones. Excluir calibración del análisis confirmatorio. Si el presupuesto no alcanza la precisión, declarar el resultado inconcluso. El tamaño es 12 × bloques por condición, separado del piloto de equipos.
- **Análisis.** Aleatorizar o contrabalancear el orden y usar copias limpias. Comparar las estrategias manteniendo fijos identidad y corte. Para aislar identidad comparar M con O a igual estrategia y corte. Para aislar preparación comparar P con I a igual estrategia e identidad. Evaluar si el perjuicio de perder la nota cambia con el participante o la estrategia. Publicar diferencias emparejadas, mediana, dispersión, intervalos por bloque y denominadores de errores y abandonos. Evitar contar las doce celdas correlacionadas como doce réplicas independientes.

**Información de control.** Fijar antes del corte una restricción antigua aún vigente, una decisión sustituida, un resultado negativo, una referencia revocada, una modificación local sin commit y una escritura simulada con respuesta perdida. Distinguir hechos preservados antes del corte de una hipótesis que solo constará en la última nota. Medir por separado lo que faltaba en origen y lo perdido al seleccionar o compactar. Si una prueba esencial no está disponible, exigir que el participante explique la laguna y aplace la acción afectada.

### Medición y criterios de interpretación

- **Tiempo y tokens.** Medir desde el corte hasta la primera acción útil, definida como una comprobación reproducible que descarte una causa o vincule el segundo despacho con el intento previo. Contar entrada inicial, ampliaciones, salida y llamadas hasta ese hito y hasta la aceptación. Incluir preparación y tiempos de espera. Informar si el hito no se alcanza.
- **Coste.** Distinguir preservación, compactación, consultas de recuperación, inferencia posterior y retrabajo sin solaparlos. Contar también el coste de redactar la nota en ambos casos preparados (P), sin imputarla a I. Separar uso local, facturación o estimación y minutos humanos. Aplicar las [reglas de atribución](#qué-se-mide). Si se amortiza una vista entre sesiones, informar también su coste inicial completo.
- **Pérdida y repetición.** Comparar los hechos recuperados con los disponibles y autorizados al corte. Contar omisiones críticas, contradicciones, decisiones obsoletas tratadas como activas y minutos dedicados a repetir investigación válida. Separar la verificación independiente necesaria.
- **Calidad.** Un evaluador ajeno a la condición comprueba diagnóstico, evidencia, tratamiento de la incertidumbre y distinción entre reenvío y corrección. Separar continuidad completa, recuperación parcial, detención segura y fallo. El bloqueo correcto protege la integridad, pero no acredita una continuación terminada.

Comparar modalidades dentro de cada pareja de participante e interrupción y de cada condición de caché. Exigir cero exposición indebida, efectos duplicados, actos sin autoridad o descartes de restricciones críticas. Interrumpir la acción insegura y registrar el fallo. Solo evaluar ahorro con calidad y aceptación comparables, conservando abandonos y fallos en tasas y costes. Si MC requiere tantas ampliaciones que supera el coste de MB, preferir MB en ese caso. Si una celda de interrupción inesperada (I) recupera hechos suficientes pero pierde una conclusión no exteriorizada, registrar la pérdida sin atribuírsela a la compactación.

## Agent Bus como laboratorio propio

1. **Empezar por una necesidad real y acotada.** Por ejemplo, aclarar qué debe hacer el operador tras una revisión rechazada. Convertirla en una tarea con responsable, alcance, casos asignado y libre, criterio de aceptación y decisión documentada.
2. **Usar una versión estable para coordinar el candidato.** Mantener separados ejecutable, proyecto de pruebas, base, credenciales y artefactos del candidato. Consultar pendientes, reclamar trabajo, reservar con `prepare_edit`, editar en copia aislada, probar ambos recorridos y entregar con `complete_handoff`. Otro participante revisa la versión y registra su juicio. El operador decide qué aplicar.
3. **Ampliar solo con evidencia.** Repetir con dos cambios relacionados y después con una interrupción controlada. Registrar esperas, avisos perdidos, dobles asignaciones y rescates manuales con versión, pasos y consecuencia. Comparar con las líneas base, documentar la decisión y someter las lecciones a revisión. Una fricción recurrente y reproducible justifica estudiar un cambio.

### Recuperación independiente del bus

Antes del ensayo, el operador conserva fuera del servicio una versión conocida, instrucciones de arranque y restauración, copia coherente de la base con sus artefactos y configuración protegida, y un registro mínimo de objetivos, titulares, referencias, autorizaciones y efectos pendientes. Ensayar la restauración en un entorno separado.

Si el servicio cae, suspender nuevas escrituras compartidas y comprobar por el entorno qué procesos siguen activos. Una persona mantiene la bitácora manual, recoge diagnósticos, compara versiones y consulta los destinos de efectos inciertos. Puede revisar, probar y preparar la reparación en una copia aislada con herramientas locales. Mantener bloqueado todo efecto cuya ejecución previa o autoridad siga sin aclararse.

Restaurar la versión estable desde fuera del bus, verificar proyecto, sesiones, permisos y huellas, y conciliar el registro manual con la base y los destinos. Volver a adquirir reservas antes de editar recursos compartidos. Reanudar por decisión del operador cuando cada operación pendiente tenga responsable y estado comprobable. El ensayo falla si para reparar el coordinador hace falta que el propio coordinador funcione.
