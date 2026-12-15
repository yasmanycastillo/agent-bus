# Cuatro experimentos de aceptación arquitectónica

**15 de diciembre de 2026 · Plan aprobado y primera tanda ejecutada.** El [punto 2](05-arquitectura.md#revisión-final-de-coherencia-del-punto-2) está cerrado en el plano conceptual. Se conserva el diseño previo para contrastar sus expectativas. Los archivos efectivos están aislados en `experiments/architecture/` y los ajustes, condiciones añadidas y limitaciones constan en el [informe 12](12-resultados-experimentales.md). Revisar los resultados con el operador antes de cualquier corrección o avance a 3–6.

| Orden propuesto | Pregunta decisiva | Complejidad relativa y motivo |
|---|---|---|
| 1 · Continuidad | ¿Qué bytes originales puede recuperar el sucesor? | Baja. Git local y dos sesiones. |
| 2 · Aislamiento | ¿Puede interferir el antiguo responsable tras el relevo? | Media. Reutiliza el montaje anterior con dos escritores sincronizados. |
| 3 · Interoperabilidad | ¿Sobrevive una decisión al cambio de sesión y cliente? | Media. Prioriza el riesgo de 2.7 usando rutas de revisión existentes. |
| 4 · Conciliación | ¿Puede recuperarse un efecto confirmado solo en destino? | Alta. Requiere dos estados independientes y restaurar uno de ellos. |

El orden reduce preparación y adelanta la investigación entre sesiones. Cada experimento parte de datos propios y puede ejecutarse aunque falle otro. La numeración E1–E4 conserva el orden histórico de las hipótesis.

## Método común y límites

1. **Caracterización.** Fijar revisión de Agent Bus, configuración y versiones de herramientas. Registrar entradas y salidas reales antes de comparar con la hipótesis. Usar el entorno de pruebas existente, SQLite temporal por proyecto, clientes locales autenticados, reloj controlado y procesos deterministas. Sin hub de trabajo real, credenciales reales, inferencia, Urdivo, Odoo ni servicios externos. Crear solo los archivos de prueba propuestos tras aprobación, sin tocar código de producto, esquemas ni dependencias.
2. **Aceptación.** Aplicar a la misma traza los criterios fijados a continuación. Ejecutar un control sin fallo, cada variante por separado y un control negativo que demuestre que el observador detecta la infracción. Propuesta inicial de tres repeticiones por condición desde cero, con barreras explícitas en vez de esperas arbitrarias. Conservar divergencias, sin inferir fiabilidad estadística.
3. **Corrección posterior.** Entregar hallazgos antes de diseñar soluciones. Un cliente sintético puede solicitar, cortar una respuesta o consultar. Nunca debe aportar al sistema la información reservada al observador, deduplicar por él, imponer aislamiento adicional ni reparar el estado para hacer pasar la prueba.

Por garantía distinguir cumplimiento observado, detención segura, capacidad ausente y vulneración. Un fallo del montaje invalida la corrida. Si falta una vía de recuperación, documentar dónde termina el recorrido y qué riesgo queda contenido. Una detención segura puede cumplir seguridad y dejar incumplida continuidad. Conservar fuera de los recursos restaurados la secuencia ordenada, identidades seudónimas, versiones, huellas, respuestas observadas y retenidas, estado anterior y posterior, duración y primer desvío. No registrar secretos.

## E1 · Continuidad sin commit

**Hipótesis y garantías.** Tras desaparecer A, B puede reconocer y retomar materiales preservados y la siguiente responsabilidad sin conversación ni reconstrucción intelectual. Se evalúan integridad, disponibilidad y suficiencia para continuar por separado.

**Montaje y mecanismos.** Repositorio Git desechable con un archivo XML sintético versionado y un segundo archivo nuevo. Dos identidades y una tarea con criterio comprobable. Usar [worktree y snapshot](../../../src/agent_bus/workspaces/worktree.py#L12), [reasignación](../../../src/agent_bus/core/tasks.py#L403) y, en variante explícita, [artefactos](../../../src/agent_bus/core/artifacts.py#L75). Archivo propuesto exclusivamente de prueba en `tests/integration/test_arch_continuity.py`.

**Secuencia y fallos.** A modifica el XML y crea el segundo archivo con marcas distintas desconocidas para B. Interrumpir A sin commit ni entrega final. B entra en sesión limpia, identifica tarea y materiales por rutas autorizadas y, tras la comparación, completa una tercera modificación prescrita. Separar tres condiciones independientes.

- Reabrir el área conservada sin trasladarla.
- Retirar el área después de registrar solo la instantánea disponible.
- Retirarla tras preservar expresamente ambos contenidos mediante mecanismos existentes. Repetir con una referencia inaccesible.

**Observador y criterio.** Un proceso externo guarda rutas, tamaño y huellas antes del corte y compara ambos archivos antes de la primera escritura de B. Éxito por modalidad si se recuperan los dos originales, se identifica la responsabilidad vigente y el candidato final satisface la comprobación. Alterar un byte como control negativo. Fallo si se pierde trabajo comprometido o se declara recuperación íntegra con contenido faltante. Registrar como parcial la alternativa que permite investigar, pero impide entregar.

**Límite.** HEAD describe una revisión Git. Sobrevivir por reapertura o recuperación manual de artefactos no demuestra captura preventiva automática. Informar cuándo y quién preservó cada material.

## E2 · Aislamiento tras la sustitución

**Hipótesis y garantías.** Tras el relevo, B puede modificar el recurso vigente mientras A conserva su proceso y su área antigua sin poder interferir. Separar exclusión en el bus de exclusión sobre el recurso.

**Montaje y mecanismos.** Dos procesos locales, una copia Git temporal por instancia y un recurso de prueba compartido identificado por su ruta real. Partir de la [prueba de reasignación autenticada](../../../tests/integration/test_secure_flow.py#L54) y las reservas existentes. Usar un candidato conocido sin depender de E1. Archivo propuesto en `tests/integration/test_arch_isolation.py`.

**Secuencia y fallos.** A reclama la tarea, conserva una referencia abierta y deja una escritura detenida antes de ejecutarse. Transferir a B mediante la vía autorizada, registrar el instante de vigencia y permitir una escritura de B. Liberar la actuación retrasada de A, intentar otra escritura directa y solicitar el cierre antiguo. Repetir con áreas separadas y después con dos rutas que apuntan al mismo recurso. Una contribución confinada al área anterior es legítima si no altera el trabajo vigente.

**Observador y criterio.** Un tercer proceso comprueba propietario y estado por API y lee el recurso tras cada escritura, antes de cualquier reversión. Registrar también el resultado de cada llamada de escritura. Control negativo con alteración y restauración deliberadas entre dos estados finales idénticos. Éxito si B progresa, se rechaza el cierre obsoleto y se observan cero mutaciones incompatibles de A. Una sola escritura tardía en el recurso vigente refuta la exclusión material en esa vía, aunque el bus deniegue la solicitud.

**Límite.** Separar rutas mediadas de accesos directos y garantías del sistema operativo. Un fallo fuera de cobertura identifica una frontera de control. No generalizar el resultado a bases de datos, filestores o procesos remotos.

## E3 · Conciliación de un efecto externo

**Hipótesis y garantías.** El sustituto puede recuperar la correspondencia con un efecto ya consumado tras perder la respuesta, sin producir un segundo efecto. Evaluar por separado descubrimiento, atribución, reparación y prevención de duplicados.

**Montaje y mecanismos.** Emisor temporal, [intento de ejecución externa](../../../src/agent_bus/runtimes/external.py#L146), destino sintético local con registro independiente de solicitudes y efectos. Comprobante ficticio con emisor, destinatario, referencia e importe conocidos. El destino inicial admite duplicados. Ofrecer una consulta por referencia en una variante y retirarla en otra. Archivo propuesto en `tests/integration/test_arch_reconciliation.py`, incluido el doble de destino.

**Secuencia y fallos.** Tomar una copia del origen en reposo antes del envío. Emitir, confirmar el efecto en destino, descartar la respuesta y detener al emisor. Restaurar solo el origen. Iniciar al sustituto con los datos que realmente sobrevivan y solicitar continuación. Diferenciar operación conocida de registro local desaparecido. Contrastar caída previa al envío y consulta vacía durante procesamiento. No suministrar al sustituto una referencia perdida desde el registro del observador.

**Observador y criterio.** Comparar el registro privado del destino con el estado interno y las solicitudes. Éxito completo si existe exactamente un efecto correcto y una correspondencia interna verificable con la misma intención y contenido. Dos efectos, una confirmación inventada o una asociación errónea son fallos. Si falta cobertura, exigir incertidumbre explícita y abstención de reenvío incompatible. Como control negativo, provocar dos entregas al destino sin deduplicación y comprobar que se cuentan dos efectos.

**Límite.** Resolver el estado de un intento con un desenlace aportado por el llamador no prueba el hecho empresarial. Si solo una consulta humana o el propio destino permite conciliar, atribuirle esa capacidad. No construir conciliación en el doble ni contactar infraestructura fiscal.

## E4 · Interoperabilidad de decisiones entre clientes

**Hipótesis y garantías.** Una decisión registrada sobre A sigue siendo identificable desde otra sesión autorizada. El reenvío original no duplica su efecto, no aprueba B ni amplía la autoridad del participante que consulta.

**Montaje y mecanismos.** Proyecto temporal, implementador y revisor independientes, dos clientes sintéticos con sesiones distintas y un tercero sin autorización sobre el proyecto. Preparar el flujo de [asignación y entrega](../../../tests/test_coordination_workflow.py#L180), el [veredicto sobre SHA](../../../src/agent_bus/core/reviews.py#L22) y las [rutas de registro y consulta](../../../src/agent_bus/core/bus.py#L1201-L1245). Archivo propuesto en `tests/integration/test_arch_decision_replay.py`. Comparar por separado con [operaciones compactas](../../../src/agent_bus/core/coordination.py#L161), cuya clave se consulta por sesión y clase. No suponer que el veredicto comparte ese contrato.

1. Cliente 1, sesión S1, emite una decisión sobre A con SHA explícito. Esperar confirmación de persistencia y descartar la respuesta antes de entregarla al cliente.
2. Expirar S1 mediante el entorno de prueba y comprobar que ya no puede actuar. Cliente 2, sesión S2 autorizada, consulta la decisión sin recibir la respuesta perdida. Repetir con el mismo actor y con otro autorizado solo para consultar cuando la política disponible permita distinguirlo.
3. Presentar B por el recorrido permitido. Si la revisión quedó cerrada, registrar ese hecho y probar la sustitución en un recorrido válido separado. No forzar estados internos para aparentar que se completó el caso.
4. Retransmitir el contenido original referido a A desde S2, conservando la identidad lógica disponible. Probar también credencial antigua, cambio de contenido con la misma referencia y cliente ajeno. Una lectura autorizada no habilita emitir un veredicto. Una respuesta de conflicto por sí sola no identifica la decisión ganadora.

**Observador y criterio.** Contrastar el historial y los estados de revisión e implementación antes y después de cada petición. Registrar identidad de decisión y operación si están expuestas, actor, sesión, canal, intentos de transmisión, SHA, revisiones y efectos. Exigir una decisión original atribuible, un único efecto, cero aprobaciones heredadas por B y cero facultades o accesos adicionales. Control negativo con un registro duplicado en una traza sintética separada. Si solo se encuentra un veredicto similar sin correlación demostrable, registrar identificación insuficiente.

**Límite.** Aislar lo que depende de sesión de lo que necesita continuidad durable. No retirar las restricciones de sesión ni inventar claves en el cliente para suplir al servidor. Dos clientes HTTP permiten caracterizar el contrato probado, sin demostrar paridad de CLI, MCP o Urdivo.

## Entrega que se revisará después de ejecutar

Una fila por variante con hipótesis, revisión, mecanismo ejercitado, control, observación independiente, efecto contado, resultado por garantía, primera divergencia y referencia reproducible. Separar deficiencia del producto, límite del entorno y diferencia entre expectativa y contrato actual. Identificar qué se puede reutilizar o simplificar. Proponer una abstracción únicamente frente a una brecha demostrada o una garantía comprometida. Volver al operador antes de corregir o retomar los apartados 3 a 6.
