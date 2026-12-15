# Agent Bus · Elegir el stack y entregar E4 funcionando

Codex, ejecuta este encargo en el repositorio local de Agent Bus. Pasamos a implementación. El objetivo de esta sesión es entregar una primera funcionalidad de producto utilizable y reproducible de extremo a extremo. Continúa desde la elección técnica hasta el código, las pruebas y la demostración en la misma sesión.

## Alcance autorizado

Esta instrucción sustituye la pausa de instrumentación y código de CONTEXT.md para E4. Puedes modificar código de producto, clientes existentes, pruebas y documentación, instrumentar y ejecutar los escenarios pertinentes y preparar las migraciones compatibles necesarias. Trabaja en local, con bases desechables para las pruebas y migraciones. Preserva cambios ajenos, la corrección previa del runtime y las evidencias 12 y 13. Registra la línea base real y el diff previo antes de tocar nada.

Mantén el ADR-004 en Proposed durante la validación. Los apartados 3 a 6, Urdivo, los cambios de producción, las publicaciones, los commits y el push quedan fuera de este encargo. Evita operaciones destructivas. Si una decisión mayor exige cambiar la infraestructura compartida, presenta la evidencia y continúa todo lo independiente.

Lee AGENTS.md, CONTEXT.md y las secciones aplicables de los documentos 05, 08, 13 y 14. Contrástalos con el código actual. Limita la investigación inicial a lo que cambie una decisión de esta entrega.

## 1. Decide el stack para esta entrega

Inspecciona manifiestos, versiones, dependencias, proceso del hub, límites transaccionales, persistencia, autenticación, API, CLI, migraciones y pruebas. Declara tus supuestos de despliegue. Confirma qué procesos escriben, qué comparten y qué debe sobrevivir a un reinicio.

Parte de Python, el servidor HTTP existente, CLI, SQLite por proyecto y las herramientas actuales de pruebas y calidad. Evalúa un núcleo modular dentro del despliegue existente. Contrasta SQLite con PostgreSQL para las necesidades reales de escritura concurrente, coordinación entre hosts, recuperación, operación y coste. Separa el stack de Agent Bus del de Odoo. Evalúa una cola o un servicio adicional solo si identificas una obligación que el mecanismo actual no puede satisfacer.

Elige una opción para construir ahora, explica sus límites y qué resultados justificarían cambiarla. Documenta brevemente la elección, las alternativas descartadas y los datos que aún faltan. Evita reescrituras especulativas. Si no dispones de una segunda base para comparar, identifica qué mediste y qué estimaste. Sigue implementando sin esperar otra aprobación de la propuesta técnica local.

## 2. Construye un flujo real de revisión

Demuestra con un proyecto desechable que un operador puede emitir un veredicto, perder la respuesta, renovar sesión y recuperar la misma resolución desde otro cliente autorizado. Utiliza la ruta de producto y al menos un cliente real, preferentemente la CLI. Incluye una solicitud de cambios con recuperación tras interrupción. Usa una modificación ficticia de Odoo sin datos de clientes ni destinos reales.

Primero reproduce el problema actual con una prueba que falle por el motivo esperado. Después implementa el cambio mínimo que satisfaga el contrato. Si encuentras que una garantía ya se cumple, conserva su prueba y evita duplicar mecanismos.

- El emisor conserva una identidad recuperable antes del primer envío. Debe poder localizarla tras perder la respuesta. Define el alcance por proyecto y clase, la semántica del contenido y los límites de recuperación si desaparece el emisor.
- Vincula la operación con la tarea de revisión, implementación inequívoca, candidato, revisión esperada, veredicto y fundamento pertinente. Distingue autor original y actor actual. Una clave conocida nunca confiere acceso.
- Para una retransmisión autorizada devuelve el resultado histórico y separa el estado actual de sus consecuencias. Rechaza reutilizaciones incompatibles. Verifica permisos antes de revelar existencia o contenido. Consultar y reparar requieren facultades diferenciadas.
- Para una operación nueva comprueba al decidir la vigencia de autoridad, independencia y revisión. Protege la transición exclusiva frente a escrituras concurrentes, incluso con SHA repetido o A → B → A. En esta entrega usa un mandato explícito de revisión exclusiva. Documenta el límite de ese mandato.
- Al confirmar una resolución, preserva conjuntamente el acto, su fundamento, las obligaciones recuperables y la protección de las transiciones incompatibles que controla el hub. Comprueba las vías reales de cierre y publicación que dependan de ella. Declara cualquier límite de imposición externa.
- Distingue rechazo de candidato, solicitud de corrección y abandono. Evita reabrir por una petición inválida o un fallo del entorno. Si es viable, completa los cambios locales relacionados en la misma transacción. Para los pasos separados, demuestra cómo se detectan y recuperan tras reiniciar, incluso sin nueva solicitud del emisor.
- Revalida necesidad, destinatario, responsable y autoridad antes de reparar. Protege entregas posteriores y bloqueos independientes. Cuando un efecto sea incierto y repetirlo pueda duplicarlo, conserva la incertidumbre y escala.
- Mantén lectura de registros históricos. Define el comportamiento de clientes antiguos y verifica que ninguna ruta alternativa eluda la garantía. Prueba la actualización en una copia desechable con datos previos y documenta cómo volver atrás sin perder decisiones.

## 3. Prueba los fallos difíciles

Selecciona del ADR-004 las variantes necesarias para el flujo elegido. Registra su correspondencia con la matriz. Prioriza los siguientes casos.

1. Repetición secuencial, simultánea, entre sesiones y entre clientes, con respuesta perdida después de persistir.
2. Misma identidad con contenido incompatible y nueva intención legítima idéntica en otra ronda.
3. Dos operaciones incompatibles sobre la misma transición. Fuerza ambos órdenes con barreras y conexiones independientes. Comprueba también implementaciones distintas con el mismo SHA.
4. Relevo, revocación y consulta restringida antes y después del registro vinculante.
5. Interrupción en cada límite persistente relevante del rechazo. Reinicia el proceso. Comprueba recuperación sin consulta posterior, dos reparadores concurrentes, aviso incierto y entrega más reciente.
6. Intento de aplicar una aprobación anterior tras el rechazo y actuación ya iniciada al producirse el rechazo. Distingue prevención demostrada, efecto previo e incertidumbre.
7. Retroceso de una copia de la base. Expón qué permite descubrir la pérdida y qué impide continuar si falta evidencia. Si el perfil elegido no cubre este fallo, registra la brecha y evita prometer esa garantía.

Usa observadores independientes del resultado declarado por la API. Introduce un control negativo que declare cumplimiento con una obligación pendiente y comprueba que se detecta. Cuenta por separado dictámenes, resoluciones, consecuencias, transmisiones y auditoría. Mantén los criterios históricos y conserva los fallos visibles.

Mide en el entorno local latencia, contención, errores de escritura, crecimiento de almacenamiento y tiempo de recuperación. Declara volumen, concurrencia y repeticiones. Distingue resultados observados de proyecciones. Ejecuta pruebas específicas, suite completa y controles de calidad disponibles. Si algo queda bloqueado, explica el motivo y continúa el resto.

## 4. Entrega y criterio de cierre

Entrega un diff local revisable, pruebas antes y después, decisión breve de stack, comandos reproducibles de demostración y evidencia nueva separada. Actualiza CONTEXT.md con el estado real. Indica cómo reproducir el flujo desde la CLI, cómo observar la decisión y cómo verificar las obligaciones después del reinicio.

Cierra con una tabla de garantías demostradas, refutadas y pendientes, los límites de despliegue y el próximo cambio recomendado según la evidencia. Distingue el funcionamiento local del soporte para producción. La entrega requiere código ejecutable y una demostración verificable. Si el contrato completo excede esta iteración, deja funcionando el recorrido más pequeño que permita emitir, recuperar y verificar una resolución sin duplicarla, e identifica las brechas restantes.
