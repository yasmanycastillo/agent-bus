# Agent Bus · Integración de E4 con Git y piloto comparativo para Codec

Codex, ejecuta este encargo en el repositorio local de Agent Bus. Acepto la iteración documentada en los informes 16 a 19 dentro de sus límites experimentales. Autorizo el siguiente incremento funcional y la preparación y ejecución del piloto comparativo en los términos indicados aquí.

**Objetivo de producto.** Demuestra desde terminal el recorrido de creación de un encargo, rechazo, corrección, aprobación E4 y verificación técnica de la combinación exacta con su base. La rama destino debe permanecer intacta.

**Objetivo de negocio.** Determina en qué condiciones Agent Bus reduce el tiempo humano y el coste por encargo que satisface criterios de calidad frente al trabajo con un asistente individual y a la coordinación manual de varios agentes. Acepta como resultado válido que alguna modalidad sea más conveniente según el tipo de tarea o que la evidencia sea insuficiente.

## 1. Punto de partida y autorizaciones

Lee AGENTS.md, CONTEXT.md, el ADR-004, los informes 16 a 19 de docs/research/consolidacion/ y sus evidencias. Consulta los apartados anteriores cuando hagan falta. Verifica el estado real del repositorio, la rama, el remoto, las instrucciones vigentes y los cambios locales. La última referencia comunicada es cab1d78 en codex/consolidacion-arquitectonica. Si hay avances posteriores, consérvalos y documenta la base utilizada.

- Conserva Python, FastAPI, Uvicorn y SQLite local por proyecto. Mantén el punto de control experimental como opción explícita. Evita dependencias nuevas salvo necesidad demostrada. No migres el motor ni incorpores servicios distribuidos en esta iteración.
- ADR-004 sigue en Proposed. Los apartados arquitectónicos 3 a 6 quedan pendientes. Preserva los informes y evidencias históricos. Documenta los nuevos resultados por separado.
- Puedes modificar el producto, CLI, HTTP, pruebas, documentación e instrumentación. Si hacen falta cambios de esquema, mantenlos compatibles y prueba actualización y vuelta atrás sobre copias desechables.
- Puedes crear commits auxiliares y combinaciones sintéticas en repositorios desechables. Autorizo commits coherentes de este incremento y push normal a la rama de trabajo indicada del repositorio de Agent Bus, tras revisar el diff y ejecutar los controles. Preserva cambios ajenos. No publiques datos privados, credenciales, conversaciones completas ni material de clientes.
- Quedan fuera de alcance los cambios en Urdivo, el merge a la rama principal, force push, despliegues, publicaciones automáticas, datos reales de clientes y acceso a producción. Mantén deshabilitadas la aplicación automática al destino del piloto y la aceptación automática del objetivo.
- Avanza desde la reproducción inicial hasta el código, las pruebas y la demostración. Resuelve las decisiones técnicas locales y reversibles dentro de este alcance. Si falta un recurso del piloto, continúa las tareas independientes y documenta exactamente qué queda pendiente.

## 2. Conectar la resolución E4 con la integración Git

Implementa los puntos 1 a 4 del incremento mínimo del informe 19. Empieza reproduciendo la brecha del flujo ordinario que informa `independent review is missing` pese a existir una resolución E4 válida. Conserva la prueba de regresión y muestra su resultado antes y después.

### Asociación y autoridad

1. Vincula explícitamente objetivo, implementación I, revisión exclusiva R y tarea de integración G bajo autoridad del coordinador. Identifica el repositorio permitido, destino, mandato y dependencia de G respecto de R. Impide que una tarea ajena reutilice la autorización mediante coincidencia de SHA.
2. Exige la resolución E4 vigente para el par inscrito. Comprueba la ronda, intento, entrega, candidato, independencia, titularidad, política y estados aplicables. Una nueva entrega debe invalidar la vigencia de la anterior incluso si repite el SHA.
3. Reconoce el dictamen original sin duplicarlo en el historial ordinario. Conserva el circuito previo para encargos ajenos a E4. Si el mandato E4 existe y la resolución falta, está desactualizada o no puede comprobarse, restringe la preparación afectada. Evita cualquier retorno silencioso al mecanismo anterior.

### Preparación y verificación

4. Implementa una operación explícita de solo verificación, accesible por CLI y HTTP. Antes de las pruebas, compara el estado de Git con la entrega y la base esperada. Trabaja en un entorno aislado. Reutiliza las capacidades de BranchIntegrator, el verificador técnico, las reservas y las comprobaciones de pruebas originales que resulten aplicables.
5. Registra sobre G la procedencia de la evidencia. Incluye resolución E4, I, R, G, intento, ronda, mandato y política, repositorio, rama, SHA candidato, SHA base, identidad exacta de la combinación probada, entorno, comandos, resultados y motivo de cualquier limitación. Si solo existe un árbol preparado, identifica ese árbol sin inventar un commit. Mantén explícitamente ausente el SHA publicado.
6. Revalida al concluir las pruebas y al recuperar su resultado. Si cambia una condición determinante, conserva el valor histórico de la evidencia y evita que habilite una actuación vigente. Diferencia fallo del candidato, conflicto de composición, fallo del entorno, evidencia insuficiente y cambio de condiciones. Un error de infraestructura no debe solicitar correcciones automáticas al productor.
7. Permite recuperar la misma evidencia tras perder la respuesta, renovar sesión o cambiar de cliente autorizado. Una retransmisión debe distinguirse de una nueva verificación deliberada. Preserva autoría y registra los eventos de auditoría correspondientes.
8. Mantén separados aprobación E4, resultado técnico, autorización de publicación, aplicación y aceptación. Comprueba que la ruta directa del integrador, el cierre administrativo y la detección de un candidato ya incorporado respeten los límites del modo de verificación. No habilites los puntos 5 y 6 de publicación y aceptación del informe 19.

## 3. Pruebas de aceptación del incremento

Utiliza repositorios desechables sin remotos de negocio, datos sintéticos, procesos y conexiones independientes. Fuerza los órdenes concurrentes mediante barreras reproducibles. Registra el estado inicial y final con un observador independiente de la respuesta de la API.

| Escenario | Resultado exigido |
|---|---|
| Rechazo, corrección, aprobación y preparación | Se verifica la entrega aprobada. El informe técnico queda en G sin duplicar el veredicto. |
| Nueva entrega con idéntico SHA o secuencia A → B → A | La resolución antigua no se hereda. |
| Cambio de candidato o de base durante las pruebas | La composición anterior no queda habilitada como vigente. |
| Cambio de mandato, política, titular o revocación | Se comprueban las facultades actuales y se preserva la atribución histórica. |
| G sin vínculo, otra revisión o mismo SHA en otro encargo | Se impide reutilizar autorizaciones y evidencias ajenas. |
| Dos preparaciones simultáneas de una operación | Un resultado lógico identificable, sin duplicación ni sobrescritura. |
| Corte antes y después de guardar la evidencia, pérdida de respuesta y sesión nueva | Se distingue lo confirmado de lo pendiente y se recupera el resultado sin duplicar decisiones. |
| Dependencia ausente o entorno defectuoso | Diagnóstico de infraestructura separado del resultado funcional. |
| Intento de cierre o aplicación sin evidencia válida | Se restringe la actuación incompatible. |
| Control negativo con evidencia alterada o destino modificado en un clon | El observador detecta la anomalía. |

En todas las ejecuciones ordinarias comprueba por separado la referencia destino, HEAD, índice y árbol de trabajo del destino. En las pruebas que inyectan una deriva legítima, verifica que solo ocurrió el cambio introducido por el ensayo. Distingue las escrituras auxiliares del entorno aislado de una publicación. Cero publicaciones por el integrador.

## 4. Continuidad y coste del perfil protegido

Mantén este trabajo acotado y evita que bloquee el recorrido funcional. Caracteriza primero los casos que afectan la validez de la evidencia de G.

- Testigo adelantado tras un corte anterior al commit, incluso cuando no exista respaldo coincidente.
- Retroceso de permisos, revocaciones, asignaciones y entregas posteriores aún sin resolución.
- Purga legítima de avisos y pérdida o retroceso simultáneo de ambos almacenes.
- Cambio de los datos protegidos durante una verificación y reanudación con una copia coherente.

Propón un procedimiento excepcional con alcance y autoridad definidos para preservar evidencias, suspender lo afectado, conciliar y documentar la reanudación. Evita rebajar la protección o reinscribir automáticamente un proyecto para ocultar la discrepancia.

Mide por separado, hasta donde permita la instrumentación, cálculo de huella, sincronización de archivos, espera del escritor, transacción y coste de las lecturas. Evalúa compromisos incrementales frente al recorrido completo con varios tamaños de historial. Identifica qué alteraciones podrían dejar de detectarse. No actives una optimización por defecto sin repetir los controles de interrupción, corrupción y retroceso. Distingue detección, contención, reconstrucción y continuidad.

## 5. Piloto de Odoo y comparación de tres modalidades

### 5.1. Preparar el encargo común

Selecciona un módulo pequeño de Odoo autorizado para pruebas y una copia aislada de su versión. Documenta dependencias, PostgreSQL, filestore, inicialización, limpieza y ejecución de pruebas. Utiliza datos sintéticos y deshabilita integraciones salientes.

Como candidato de piloto, considera validar líneas con precio cero o descuentos en facturas de proveedor E43. Usa esta regla únicamente como requisito funcional del encargo si está confirmado. No infieras su obligatoriedad fiscal. Define ejemplos válidos, inválidos y casos límite con resultados esperados. Si falta el módulo o la regla no está confirmada, usa un ejercicio sintético de redondeo con resultados explícitos para ensayar el protocolo y marca pendiente la validación real de Odoo.

Congela antes de empezar la especificación, versión inicial, datos, herramientas permitidas, presupuesto de tiempo y consumo, criterios de aceptación y pruebas independientes. Conserva un conjunto de comprobaciones reservado al evaluador. Las tres modalidades deben entregar el mismo tipo de resultado verificable sobre la misma base. La evaluación del piloto no implica publicación ni aceptación automática en Agent Bus.

### 5.2. Modalidades obligatorias

| Modalidad | Organización del trabajo | Qué se mide |
|---|---|---|
| A · Desarrollo tradicional con asistencia individual de IA | Una persona desarrolla y revisa con ayuda de un único asistente. Sin coordinación multiagente. | Esfuerzo humano y coste de referencia. |
| B · Varios agentes coordinados manualmente | La persona asigna productor y revisor, entrega contexto, transporta resultados, gestiona correcciones y reúne evidencias sin Agent Bus. | Coste y beneficio de incorporar participantes y coordinarlos manualmente. |
| C · Varios agentes coordinados mediante Agent Bus | El mismo equipo de B desempeña las mismas funciones mediante encargos, E4, relevos y preparación de G. La persona conserva las decisiones que le corresponden. | Efecto incremental de Agent Bus sobre coordinación, continuidad, coste y calidad. |

Mantén el mismo modelo productor entre modalidades cuando sea viable. En B y C conserva modelos, versiones, herramientas, acceso al repositorio, roles y presupuesto equivalentes. Registra cualquier diferencia. El evaluador final aplica los mismos criterios a las tres entregas y, cuando sea viable, desconoce su procedencia. La modalidad A no debe depender de producir internamente un recibo E4 para superar el examen común. Evalúa las garantías adicionales de coordinación por separado.

### 5.3. Diseño y ejecución

1. Prepara un bloque emparejado con tres copias limpias del mismo punto de partida. Usa sesiones nuevas y almacenamiento de contexto separado. Evita transferir parches, conversaciones o respuestas de una modalidad a otra. Registra el estado de las cachés controlables.
2. Ejecuta primero un bloque completo A/B/C si están disponibles el operador y las herramientas autorizadas. Si hay material y presupuesto, repite en tres bloques de dificultad comparable con orden rotado A/B/C, B/C/A y C/A/B. Declara el aprendizaje humano residual. Una ejecución por modalidad solo aporta evidencia exploratoria.
3. Mide una ronda ordinaria y, por separado, una variante de interrupción equivalente tras la primera entrega. Renueva la sesión y observa cómo se recuperan el contexto, la revisión y el próximo paso. Una prueba de sustitución de participante se informa aparte cuando no resulte comparable con A.
4. Mantén criterios de parada idénticos. Incluye fallos, intentos abandonados, correcciones y tiempo consumido hasta el límite acordado. Conserva cada ejecución individual. Separa las rondas de calibración de las medidas.
5. Usa únicamente participantes, credenciales, modelos y presupuestos ya autorizados. No contrates servicios ni envíes código privado a proveedores adicionales. Si falta participación humana real, deja listo un guion reproducible para el operador, captura de tiempos, plantillas y comandos. Ejecuta la parte automatizable y etiqueta una simulación como tal. No atribuyas a una persona tiempos estimados ni presentes una simulación como evidencia de ahorro humano.
6. Mantén separados el benchmark de infraestructura del informe 18 y el coste de resolver un encargo completo. Declara si C usó perfil base o protegido. Si puedes contrastarlos, registra la variante por separado.

### 5.4. Instrumentación mínima

Entrega un registro estructurado por corrida en JSONL o CSV y un resumen reproducible. Incluye identificador de bloque y caso, modalidad, orden, versiones, configuración, resultado y referencias a evidencia anonimizada. Evita persistir secretos o razonamientos privados.

| Dimensión | Datos que deben registrarse |
|---|---|
| Tiempo humano activo | Minutos de preparación, programación, revisión, coordinación, corrección, recuperación y aceptación. Evita contar dos veces intervalos solapados de la misma persona. |
| Tiempo total | Duración de inicio a resultado o abandono, espera, ejecución automática y camino crítico. No sumes duraciones paralelas como tiempo transcurrido. |
| Coordinación | Intervenciones humanas, transferencias manuales, solicitudes de aclaración, rondas, bloqueos, escaladas y trabajo repetido. |
| Uso de IA | Proveedor, modelo, llamadas, tokens de entrada, salida y caché por participante, coste facturado o estimado y fuente de tarifa. |
| Recursos | CPU, memoria, almacenamiento, preparación de entornos, coste de infraestructura atribuible y coste adicional de Agent Bus. |
| Calidad | Criterios satisfechos, pruebas independientes, regresiones, defectos por gravedad, primera entrega aceptable y retrabajo. |
| Continuidad | Tiempo y tokens hasta la primera acción útil tras el corte, información perdida, restricciones omitidas y necesidad de reconstrucción humana. |
| Garantías | Correspondencia entre candidato y resultado, trazabilidad, atribución, duplicaciones y cambios indebidos de destino. |

Registra los datos no disponibles como tales. No los conviertas en cero. Separa mediciones directas, declaraciones del operador y estimaciones. Conserva moneda, fecha, fuente y supuestos de cada precio. Distingue suscripciones, coste marginal y coste imputado. No sumes dos veces un mismo consumo.

### 5.5. Análisis económico para Codec

Usa una tarifa humana configurable por rol. Si no está disponible, entrega horas y fórmulas parametrizadas, con análisis de sensibilidad claramente identificado. No inventes una tarifa de Codec.

- Coste humano = suma de horas activas por persona multiplicadas por su tarifa.
- Coste operativo = coste humano + IA + infraestructura atribuible + otros costes variables sin solapamiento.
- Coste por encargo aceptado = coste de todas las corridas comparables, incluidos los fallos, dividido por el número de encargos aceptados. Si ninguno se acepta, informa que no puede calcularse.
- Ahorro de C frente a X = (coste por aceptado de X − coste por aceptado de C) / coste por aceptado de X × 100, con X igual a A y B y denominador positivo. Calcula también el ahorro de tiempo humano y el cambio de duración total.
- Separa el coste inicial de desarrollo, instalación y formación del coste recurrente. Si hay datos, calcula cuántos encargos aceptados compensarían esa inversión con el ahorro unitario frente a la alternativa viable. Si el ahorro unitario es nulo o negativo, indícalo.
- Compara A con B para estimar el efecto de cambiar la organización del trabajo. Usa B frente a C como comparación principal de la coordinación de Agent Bus y A frente a C para valorar el cambio completo. Expón las diferencias que impidan atribuir causalidad.

Presenta resultados por tarea y pares comparables, con valores individuales, mediana y rango cuando proceda. Evita inferencias estadísticas fuertes con pocas corridas. Informa por separado la tasa de aceptación y los defectos críticos. Un ahorro acompañado de una caída inaceptable de calidad debe quedar explícito.

Incluye esta tabla con valores observados, pendientes o no medibles.

| Indicador | A · Individual | B · Manual | C · Agent Bus |
|---|---:|---:|---:|
| Corridas y encargos aceptados | | | |
| Tiempo humano activo por aceptado | | | |
| Minutos humanos de coordinación | | | |
| Tiempo total hasta resultado | | | |
| Coste de IA e infraestructura | | | |
| Coste operativo por aceptado | | | |
| Intervenciones y rondas de corrección | | | |
| Defectos críticos y regresiones | | | |
| Tiempo y tokens para retomar tras interrupción | | | |

Concluye para qué tipo de ticket conviene cada modalidad, qué parte del coste explica la diferencia, dónde queda el cuello de botella y qué evidencia adicional hace falta antes de generalizar. Si aún faltan datos humanos, deja la tabla preparada y especifica cómo completarla en una sesión guiada.

## 6. Continuidad, controles y entrega

Conserva como observación informal la experiencia del operador que pudo iniciar una sesión nueva y continuar E4 desde la documentación del repositorio. Distingue esta experiencia del futuro ensayo entre modelos y proveedores. Actualiza CONTEXT.md en cada punto de control relevante con lo logrado, lo pendiente y el siguiente comando útil.

Ejecuta pruebas específicas, suite completa, pruebas del evaluador histórico, Ruff, control de regresiones de mypy y revisión del diff. Informa fallos, omisiones y limitaciones. Evita deuda nueva y conserva visibles las garantías históricas aún incumplidas.

Entrega en el repositorio, siguiendo su convención de nombres y sin sobrescribir informes anteriores:

1. Código, pruebas y demostración reproducible desde terminal, con instrucciones para observar la resolución E4, preparar G, recuperar su evidencia y verificar que el destino permanece intacto.
2. Informe de integración Git con matriz de garantías demostradas, refutadas, parciales y pendientes. Incluye comandos y evidencias estructuradas.
3. Resultados de continuidad y coste del perfil protegido, con límites de cobertura y siguientes decisiones.
4. Protocolo ejecutable A/B/C, instrumentación, datos disponibles, cálculo reproducible y resumen para Codec. Identifica qué se ejecutó realmente y qué requiere participación del operador.
5. Estado de la rama, commits, comprobación del remoto, cambios locales restantes y recomendación del siguiente incremento.

El criterio de cierre de ingeniería es demostrar de extremo a extremo la composición verificada y recuperable sin publicar. El criterio de cierre económico exige mediciones comparables de las tres modalidades. Si solo se alcanza el primero, entrega el producto funcional y conserva abierta la conclusión económica con el piloto listo para ejecutar.
