# 25 · Encargar, supervisar y decidir en H25

[Primer bloque humano](24-humano.md) · [Calibración local](25-evidencia.json) · [Supervisor](../../../experiments/architecture/direct.py) · [Participante](../../../experiments/architecture/direct_worker.py)

## Prueba como operador, sin inferencia

Desde la raíz con el entorno del proyecto, Python 3.12, Git y Linux con namespaces y bubblewrap habilitados. El laboratorio usa el bwrap existente para restringir el código ajeno. Si falta, detenerse. No instalar servicios ni ejecutar sin aislamiento.

```sh
R="$HOME/src/agent-bus"
D=$(mktemp -d)/C2
piloto25() { "$R/.venv/bin/python" "$R/experiments/architecture/direct.py" "$D" "$@"; }
piloto25 init --scenario correction --brief 'Convertir segundos a milisegundos. Conservar pruebas y destino.'
piloto25 run
piloto25 status
git -C "$D/target" diff main topic
```

Se puede dejar `piloto25 run` en primer plano y dedicarse a otra actividad. Para supervisar desde otra terminal reutilizar la ruta absoluta de D y la función. Mantener abierto el proceso hasta que termine. No necesita un servidor permanente ni un integrador. Cada init exige una carpeta nueva. El objetivo se acota a duration.py con D1–D3 fijos. Añadir restricciones con --criterion repetido. Revisar manualmente los criterios adicionales, que el simulador no interpreta.

Al regresar, comprobar awaiting_human, SHA, dos rondas, motivos, pruebas visibles y quality (ocho comprobaciones reservadas). En run.json revisar evidence.context, evidence.result.tree, current y publication_authorized falso. Comparar con `git -C "$D/target" rev-parse 'topic^{tree}'`. Si se acepta, ejecutar `piloto25 accept --reason 'Revisé el diff y las evidencias de la calibración'`. Para rechazar usar `piloto25 decline --reason 'motivo concreto'`. La aceptación vuelve a consultar G y comprueba Git. Registra el juicio local. Ninguna decisión publica. El control de la terminal del supervisor acredita al operador solo dentro del modelo de confianza local.

## Qué se reutilizó

- El [inventario 23](23-operador.md) identifica CLI, MCP y runtimes. NativeRuntime registra intentos y ExternalCommandRuntime filtra el entorno del bus. Watch y worker pueden lanzar trabajo separado. El integrador tiene otro propósito y queda fuera. El supervisor finito usa procesos hijos y bloqueo local para limitar los turnos. No requiere editar el núcleo.
- submit_instruction, assign_work y complete_handoff tienen soporte MCP. El handoff de CLI heredado carece del SHA necesario y record_verdict sigue la vía ordinaria. Se reutilizan HTTP autenticado, buzón y las operaciones exclusivas equivalentes a work exclusive y work verify. No se necesitan clientes MCP abiertos.
- El coordinador lead crea el encargo confirmado, I para dev, R para bob, mandato exclusivo y vínculo G mediante ASGI. La API aún no propaga todos los criterios. El adaptador de laboratorio carga I/R/G en SQLite antes de la entrega. El hub Uvicorn usa loopback temporal y sesiones de agente separadas del administrador. El registro declara el proveedor previsto claude incluso en calibración. El campo engine determina el ejecutable.
- Cada adaptador consulta su tarea y aviso, valida titular, estado y contrato. El productor edita una copia aislada. El adaptador limita el cambio, prueba y confirma en el worktree topic, después entrega el SHA. El revisor descubre el aviso, comprueba la revisión actual y recibe los dos archivos del commit exacto en solo lectura. Repite pruebas y vincula su decisión al intento E4. Una devolución activa otra lectura del buzón por el productor. El modelo no maneja tokens del bus ni potestades de cierre.
- G prepara la composición en clon temporal. En este proceso se envuelve el comando original unittest en bwrap. Se cotejan árbol, resolución, ronda, criterios, vigencia y recuperación por lookup. El evaluador separado corre sobre la copia revisada. B2 utiliza el mismo evaluador y control Git local, sin hub, SQLite, E4 ni G. El control de B2 solicita el SHA y la transcripción del dictamen, sin transportar código.
- Para la pareja se ha preparado Claude Code en modo no interactivo JSON, sin persistencia, herramientas Read y Edit para dev y solo Read para bob. Codex exec con --ephemeral, --json y sandbox workspace-write o read-only sería otra vía. Exigiría normalizar consumo, identidad, permisos y respuestas antes de otra pareja. Se mantiene un solo cliente para evitar cambiar de herramienta entre condiciones. No se ha probado inferencia en H25.

## Evidencia y fallos

Los dos participantes de calibración son programas deterministas. La edición, procesos, Git, HTTP, SQLite, sesiones, buzón, resolución y verificación sí se ejecutaron. B2 ordinario recibió por guion un SHA y un dictamen. C2 ordinario produjo el mismo commit sin esos pasos manuales. Ambas condiciones superaron los ocho casos sin traslado de código. C2 con corrección pasó de redondeo erróneo a correcto por dos entregas distintas, tres sesiones auditadas y una verificación. Los registros terminan antes de la elección humana. El test de aceptación es simulado. Los tiempos de calibración incluyen arranque y no miden ahorro humano.

Para repetir los controles, ejecutar `.venv/bin/pytest -q experiments/architecture/test_direct.py`. Para una sola anomalía, usar una carpeta nueva y sustituir correction por lost-session (401 de bob), timeout (espera forzada) o repeat (misma propuesta). Las tres quedaron en held sin G. También se probaron muerte del supervisor, exclusión concurrente, repetición tras éxito, mutación del destino, escritura prohibida, observaciones y bloqueo de llamadas reales. Durante el desarrollo el alta falló al declarar un proveedor inexistente llamado deterministic. Se corrigió la etiqueta y se repitió la serie completa.

Si aparece held, conservar la carpeta, consultar status y cotejar run.json, operator.jsonl, topic, espacios por turno y, en C2, lab.db. Un abandono se descubre en la siguiente consulta con el bloqueo libre. El intervalo entre since y detected solo acota la detección desde el inicio de la operación o fase. Sin reintento automático. Ante incertidumbre de consumo o de entrega, conciliar con el operador y proveedor antes de abrir otro intento en otra carpeta. No editar estado ni reutilizar una intención ambigua. Una aclaración requiere parar y documentar el nuevo encargo. No hay reanudación automática ni alerta remota.

## Pareja humana pendiente de autorización

Mismo contrato nuevo de conversión de duración, base, modelo solicitado claude-opus-5-5, Claude Code 2.1.337 y roles dev y bob en ambos brazos. Sesiones sin historial por turno. Nunca mostrar el simulador, soluciones, respuestas anteriores o evaluador a los participantes. Sortear el orden antes de empezar, registrarlo y alternar en pares posteriores. Registrar ayuda, aprendizaje del operador, caché y abandonos. No descartar fallos. B2 frente a C2 estima el efecto conjunto de coordinación y garantías adicionales. B1/B2, C1/C2 y A/C2 son aproximaciones históricas afectadas por tarea, aprendizaje, cliente y herramientas. Sin extrapolar rentabilidad.

El custodio debe disponer de dos credenciales OAuth independientes y autorizadas, entregadas al supervisor en H25_DEV_OAUTH y H25_BOB_OAUTH por un mecanismo privado. Nunca pegarlas en mensajes, comandos ni registros. El programa comprueba valores distintos, no la titularidad. No comenzar si falta alguna, si cambia la versión o si la disponibilidad del modelo es incierta. Solo se consultó la versión al preparar las carpetas. Falta validar autenticación, salida JSON, permisos reales de edición y consumo con el proveedor.

Por modalidad se permiten dos rondas, hasta cuatro invocaciones de cliente, 240 s por participante, 1.800 s de recorrido hasta evaluación y 20.000 tokens nominales incluidos caché, entrada y salida. Una invocación puede usar varios turnos internos. Se comprueba el tiempo en las fronteras y el consumo después de cada respuesta. Puede haber exceso en la última llamada y demoras de cierre. No hay tope monetario garantizado. Modelo inesperado, consumo desconocido, error o falta de progreso contienen la corrida. No ampliar límites silenciosamente.

Solo tras autorizar consumo, usar R y la función anteriores. Asignar a L la ruta absoluta del bloque privado preparado y seleccionar D debajo. Ejecutar únicamente el brazo sorteado y cerrar su evaluación antes del otro. Estas líneas describen interacciones separadas.

```sh
D="$L/B2"
piloto25 begin --live
piloto25 produce --live
piloto25 review --live --sha 'SHA completo mostrado'
piloto25 decide --live --decision approve --reason 'motivo literal del revisor'
```

Si bob devuelve changes_requested, trasladar ese valor y su motivo literal en decide. Repetir produce, review y decide con la segunda entrega. No ejecutar texto generado como shell. Para motivos complejos usar `read -r motivo` y `--reason "$motivo"`. Un desacuerdo de SHA o motivo detiene el ensayo.

```sh
D="$L/C2"
piloto25 run --live
piloto25 status
```

En ambos brazos inspeccionar el diff, pruebas y restricciones. En C2 revisar además E4 y G. Decidir explícitamente como en la calibración. No hace falta --live para consultar o decidir la aceptación.

## Cuaderno de observación

- run.json contiene informes, SHA, rondas, transferencias requeridas, segundos de reloj y cliente, CPU local, pico del supervisor en KiB, bytes aproximados, errores y ciclos idénticos. commands cuenta init y operaciones registradas con éxito o contenidas. Para contar también consultas, notas y tentativas usar init más las líneas de operator.jsonl. Registrar aparte comandos externos, terminales y cambios de aplicación. No inferir actividad humana a partir del tiempo del cliente.
- Usar `piloto25 note --reason 'inicio atención coordinación'` y marcas equivalentes de fin, autonomía aprovechada, bloqueo, ayuda, traslados extraordinarios, reintentos y aclaraciones. Registrar tiempo de aceptación por separado. No clasificar toda espera como tiempo aprovechado. Si las marcas perturban la medición, emplear cronómetro externo y anotar el método.
- Tras evaluar o contener, usar `piloto25 metrics --reason '{"terminals":1}'` solo si se observó una terminal. Facilitar por JSON los campos observados una vez. attention_s y usable_autonomy_s cubren intervalos excluyentes hasta evaluación, coordination_s es parte de la atención, detection_s mide desde el bloqueo conocido hasta detectarlo. app_switches, clarifications, routine_interventions y recovery_tokens son recuentos. Si el proveedor no desglosa recuperación, dejarla en null.
- Registrar en USD coordination_cost (tiempo humano de coordinación por tarifa documentada más recursos atribuibles), marginal_cost (incremento real constatado) e imputed_cost (asignación documentada). Anotar método y fuente. Separar reported_usd por cliente. No sumar conceptos solapados ni convertir datos ausentes en cero. Comparar también calidad inicial, correcciones y coste por aceptado incluyendo fallos.

El aislamiento presupone un host y adaptadores confiables. Las pruebas usan montajes de lectura y red aislada. El cliente real necesita red compartida para inferencia. No se demuestra protección contra código hostil, abuso de recursos, filtración por red, manipulación local del registro ni independencia entre proveedores. Sin datos privados, cambios del producto, publicación o despliegue. ADR-004 sigue Proposed.
