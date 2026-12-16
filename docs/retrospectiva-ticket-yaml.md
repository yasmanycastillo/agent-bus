# Primer ticket real · autonomía, devolución y verificación

El operador confirma que no intervino entre el inicio y la recepción del resultado de la primera entrega. Aceptó el enfoque funcional y solicitó corregir E402. El operador aceptó definitivamente la segunda entrega. La publicación es independiente de la aceptación local.

## Qué hizo cada parte

El primer encargo duró 107,73 s. Codex inició y observó la ejecución. El supervisor pasó a revisión sin recibir otra orden de Codex. No se cerró la sesión de Codex durante ese recorrido. La ausencia de intervención del operador está respaldada por su testimonio. Nadie midió su atención activa.

| Actuación | Evidencia de la primera ejecución | Si Codex hubiera terminado tras el lanzamiento |
|---|---|---|
| Selección y autorización | El operador autorizó el gasto. Codex reprodujo el fallo, propuso el ticket, comprobó el plan y pasó las dos rutas explícitas al iniciar. | El mandato ya estaba escrito. Una salida antes del despacho puede dejar un encargo sin supervisor. |
| Supervisión | La CLI inició un proceso con sesión propia, bloqueo heredado y entrada y salidas desacopladas. El supervisor local controló tiempos, saldo, procesos y sus respuestas. Codex consultó el progreso. | Se espera continuidad al cerrar solo el chat. No hay prueba real frente a la terminación del grupo de procesos de un cliente concreto. |
| Implementación | El bus preparó el clon, espacios, credenciales internas y buzones. Claude productor devolvió ediciones estructuradas. El adaptador validó rutas, aplicó y creó el commit privado. | El productor y el adaptador no necesitan leer el chat. |
| Revisión | El supervisor ejecutó pytest, registró la entrega y comprobó el buzón y la revisión actual antes de invocar a Claude revisor. Claude decidió aprobar y señaló E402. El bus registró su dictamen. | La transición la decide el programa. Las llamadas usan dos sesiones de Claude Code con una cuenta y un modelo comunes. |
| Verificación | El verificador Git del bus comprobó la resolución, árbol, pruebas ampliadas y originales en un clon temporal. Codex ejecutó aparte Ruff y el contraste de las pruebas nuevas sobre la base. | En la primera ejecución se habrían perdido las comprobaciones adicionales de Codex. El verificador del producto sí habría continuado si el supervisor seguía vivo. |
| Fin y aviso | El supervisor registró el resultado y escribió aviso.txt. Codex detectó el fin por consulta y devolvió un informe al chat. El operador recibió el resultado. | El aviso en disco es local. La primera versión no registraba el resultado de notify-send. El envío al escritorio depende de D-Bus. No hay constancia de lectura ni reactivación automática del chat. |
| Retorno | Desde otro proceso local se recuperaron el ticket, el diff y los datos y se comprobó la vigencia. Codex interpretó el resultado, contrastó diagnósticos y tramitó la devolución autorizada. | Otro cliente del mismo usuario con acceso a la CLI y la misma ruta puede consultar y tramitar la decisión. No recupera conversación privada, operaciones inciertas ni un supervisor muerto. La aceptación sigue perteneciendo al operador. |

La conducta se puede inspeccionar en [CLI](../src/agent_bus/cli/tickets.py) (dispatch, acquire, ticket), [supervisor](../src/agent_bus/ticket.py) (execute, turn, context, verify, supervise, notify), [cliente y pruebas](../src/agent_bus/ticket_runtime.py) y [verificación](../src/agent_bus/core/verification.py). En la revisión original 6038b77, dispatch formaba parte de launch. El watcher general del repositorio no dirigió este ticket.

**Sustitución del coordinador.** Un cliente con terminal puede invocar el producto sin Codex. Otro modelo puede interpretar el mandato y consultar la evidencia. No se ha medido la equivalencia de criterio, el traspaso entre proveedores o el funcionamiento remoto. La selección del problema, decisiones que no quedaron escritas, análisis extra, explicación conversacional y propuesta de próximos pasos dependieron del coordinador. El producto no necesita conservar ese chat para ejecutar un mandato ya registrado.

## Control de calidad y diagnóstico

La primera aprobación se refería al SHA 1c6b0c3bdfa684713e20dabbf5f5db9bc1a3b0f8. E402 era una recomendación del revisor. Ruff no estaba en la política obligatoria de aquella entrega. El adaptador permitía añadir pruebas solo al final y el productor agregó allí el import. El control de Git comprobaba pytest y el dictamen. El coordinador comprobó E402 aparte. No se reinterpretó la aprobación inicial.

Reproducción con Python 3.12 en lectura, sin red y con YAML temporal. La base 6038b77 lanza AttributeError al iterar sobre None con reputation nulo. Con weights inválido, una cadena o lista sustituye el objeto de pesos. El productor acertó en ambos diagnósticos. El primer revisor se equivocó en la explicación del comportamiento previo. Sus palabras y ambos informes se conservan. La segunda revisión recibió el contraste como contexto, por lo que su coincidencia no es otra reproducción independiente. Las entregas rechazan ambos casos mediante ValueError. Los mapas ausentes conservan ReputationWeights. La validación de valores individuales y rangos queda fuera de alcance.

En la devolución el operador exigió pytest y Ruff. Codex implementó la acción de producto fuera de la rama de origen y envió la observación por la CLI. El productor seleccionó la línea que mover y su destino. El adaptador limitó la operación a reubicar una importación existente. El coordinador no editó los archivos del candidato. El nuevo SHA da939941ac83d7adeac8bfb31995d13fa1b349a5 tiene por padre la primera entrega. Solo cambia la posición de import pytest y dos líneas vacías. Se contrastó también el árbol sintáctico de las pruebas excluyendo ese import.

| Implementación | Pruebas | Resultado local aislado |
|---|---|---|
| Original | Originales | 7 pasaron |
| Original | Ampliadas de la entrega corregida | 8 fallaron, 8 pasaron |
| Corregida | Originales | 7 pasaron |
| Corregida | Ampliadas | 16 pasaron |

Ruff pasó en los dos archivos afectados. El aviso de pytest corresponde a asyncio_mode sin plugin por el aislamiento. La repetición de --chdir en bubblewrap generó un aviso aparte, corregido posteriormente en el lanzador. La segunda entrega cuenta con revisión y verificación nuevas, reconsultadas y vigentes en sus referencias privadas. La anterior permanece verificable en su espacio propio. Solo la actual se ofrece para decidir. El destino conserva la rama y el SHA iniciales.

## Evidencia y coste

La identidad lógica y el gasto permanecen vinculados al primer ticket. Cada entrega aprobada tiene un expediente privado separado con su base de coordinación, sus sesiones, Git y resultados. La devolución abrió un mandato nuevo porque el veredicto previo ya era definitivo para su revisión. Los roles lead, dev y bob permanecen. Los clientes no heredan el historial privado del otro. La revisión interna comienza en ronda 1 por mandato. Los informes acumulados distinguen las entregas 1 y 2. La segunda no puede generar una tercera. La primera instantánea ticket.json mantiene SHA-256 fcb0696e961abb9d90210d7f331cebd4d36ed74673897eabe87aa00007922228.

| Actividad Claude Opus 5.5 | Tokens con caché | Segundos | USD comunicados |
|---|---:|---:|---:|
| Primera producción | 12.031 | 18,96 | 0,1176018 |
| Primera revisión | 13.609 | 84,50 | 0,1066068 |
| Corrección | 11.850 | 8,88 | 0,0851308 |
| Segunda revisión | 14.384 | 15,75 | 0,1150388 |
| Total de clientes | 51.874 | 128,08 | 0,4243782 |

Del presupuesto nominal de 120.000 quedan 68.126 tokens aritméticos, sin permiso para otra ronda. No se reinició el plazo de 30 minutos. Primera ejecución 107,73 s, devolución 28,09 s, suma 135,82 s. La diferencia frente a los clientes fue 4,27 y 3,47 s aproximadamente, que incluyen preparación, E/S, Git y pruebas. No es tiempo puro de coordinación. Hubo 666,61 s entre fin y solicitud, que incluyen conversación y desarrollo del producto. No se imputan a esfuerzo humano. La atención y recuperación de contexto no se cronometraron. En la segunda vuelta se reutilizaron el commit y las reglas, reenviando los archivos pertinentes y la petición. Hubo 4.828 tokens leídos de caché y 19.071 de creación entre ambas llamadas. El contexto no tuvo coste cero. No se ha demostrado cuánto contexto podría eliminarse.

**Codex en el primer turno.** Telemetría local de esa sesión, solo eventos task_started, token_count y task_complete entre las 23:04:02 y 23:06:34 del 15 de diciembre de 2026 (Santo Domingo). La resta de los contadores acumulados anterior y final da 1.744.074 tokens, de ellos 1.741.617 de entrada (1.733.479 cacheados y 8.138 restantes) y 2.457 de salida. Son lecturas repetidas de contexto, no texto único ni una factura. Se incluyen planificación, herramientas, espera, inspección y respuesta. El turno completo duró 151,94 s y se solapó con los 107,73 s del ticket. No se conocen el gasto monetario marginal de Codex, el tiempo exclusivo de supervisión o la porción exacta que habría desaparecido sin consultas. No sumar ambos relojes ni cargar Codex al saldo de Claude.

## Próxima prueba de desaparición del coordinador · preparada, sin ejecutar

1. Elegir y autorizar con el operador un ticket nuevo, alcance, proveedor y presupuesto. Mantener un segundo cliente local independiente, del mismo usuario y checkout, sin el chat original. Registrar versión, base, sesión y hora de salida del cliente A fuera del proceso observado.
2. Desde A iniciar una sola vez el recorrido ordinario y cerrar por completo su sesión tras recibir el comprobante de despacho. No detener el supervisor ni cerrar la sesión gráfica del sistema. No hacer consultas, traslados o reintentos durante el trabajo. No confundir el cierre del comando de terminal con la desaparición del cliente coordinador.
3. Un observador local sin inferencia debe constatar la salida de A y registrar el aviso y su hora, sin iniciar ni dirigir fases. Registrar por separado recepción visible del escritorio. La versión preparada registra PID y sesión POSIX de lanzador y supervisor, inicio de turnos y resultado de la petición de aviso. Estos campos por sí solos no demuestran la salida de A.
4. En el cliente B abrir el mismo proyecto y recuperar ticket, cambios y detalle sin relato previo. Comprobar que al menos la revisión y la verificación ocurrieron después de la salida de A, una entrega por ronda, consumo conciliado, aprobación actual, destino limpio, ninguna publicación y decisión pendiente. Registrar qué se entendió, tiempo de recuperación y evidencia adicional necesaria. Solo el operador puede decidir.
5. Si el trabajo terminó antes de salir A, declarar inconcluso. Si el supervisor se perdió, comprobar que la consulta contiene el intento, registra el bloqueo y no relanza inferencia. Ante saldo incierto conservar todo y conciliar. Una prueba con otro host, otro usuario o reinicio completo es diferente. No se autoriza aún ninguna llamada para esta prueba.

## Siguiente caso Odoo

Ya se puede seleccionar una copia Git externa con --project. Falta elegir con el operador módulo, versión, restricciones y escenario reproducible. El selector actual usa nombres e identificadores Python y pruebas relacionadas. Para investigar sin conocer el archivo hay que recorrer manifiestos, dependencias, modelos heredados, vistas y pruebas antes de acotar los archivos compartidos. Se necesita un entorno compatible con la versión elegida, dependencias y rutas de addons, PostgreSQL y base desechables con datos ficticios y pruebas funcionales del ORM. El perfil actual solo ejecuta pytest aislado. El verificador deberá conservar los resultados de instalación, actualización y pruebas originales y nuevas en el mismo expediente y mantener la decisión local sin publicar. En el momento de esta retrospectiva aún no se había elegido repositorio ni iniciado Odoo. Véase el [control posterior](preparacion-odoo.md).

## Cierre local · 15 de diciembre de 2026, 23:33:43 de Santo Domingo

Por decisión expresa del operador, `ticket aceptar` revalidó la entrega `da939941ac83d7adeac8bfb31995d13fa1b349a5` y registró su aceptación. Otra consulta devolvió «aceptado · Cerrado». Se preservan ambas entregas. El destino sigue en `6038b77`. Sin integración, publicación ni nuevas llamadas a los participantes.

Huellas SHA-256 del expediente privado al cerrar, para cotejo local.

| Artefacto | SHA-256 |
|---|---|
| ticket.json | `33b70395890b7131fec9adba4f163c7e5e260dec4f83ff8d5fb72996259e705e` |
| entrega-2.patch | `8ba845c49d5f473e3fea4588ab6effbdf0a17925b7f14f9a39f7bc74db8a86f9` |
