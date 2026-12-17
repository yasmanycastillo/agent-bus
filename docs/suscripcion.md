# Un encargo con una sola suscripción

Estado del 16 de diciembre de 2026. La demostración usa procesos locales sin inferencia. El piloto real de compras requiere Claude Max, comprobación humana de créditos y autorización de ejecución. Sigue pendiente la primera corrida real.

## Uso

Desde una terminal normal con la instalación editable de este checkout y sus dependencias de desarrollo. Requiere Linux con bubblewrap, Git y Python 3.12. No necesita iniciar un hub. Una modalidad por vez. Cada orden crea una base nueva, imprime un ID y, al delegar, devuelve el control. Cerrar la terminal después de ver el mensaje de delegación. La autenticación de ningún proveedor se consulta al simular.

### Individual

```bash
agent-bus resolver 'Corrige la agrupación de líneas repetidas sin perder cantidades' --piloto compras --suscripcion claude --simular
```

Solo productor y controles locales. Sin dictamen IA ni G. El perfil está limitado al ejercicio de bajo riesgo sin mandato previo. No se puede degradar un ticket E4.

### Revisión secuencial

```bash
agent-bus resolver 'Corrige la agrupación de líneas repetidas sin perder cantidades' --piloto compras --suscripcion claude --modalidad revision-secuencial --simular
```

Una cuenta sintética, dos procesos limpios sin conversación compartida. El revisor recibe el contrato, los archivos del candidato, el diff y un resumen de pruebas. El perfil exige E4 y G vigentes. Dos sesiones de una cuenta no acreditan independencia institucional.

### Consulta y decisión

Sustituir ID por el identificador devuelto. La consulta funciona en otra terminal del mismo usuario. Elegir una sola decisión. Inspeccionar el diff antes de aceptar. Ninguna decisión mueve el destino.

```bash
agent-bus ticket --id ID
agent-bus ticket detalle --id ID
agent-bus ticket cambios --id ID
agent-bus ticket aceptar --id ID
```

Alternativas según el estado del expediente.

```bash
agent-bus ticket solicitar-cambios 'Falta evidencia del criterio indicado' --id ID
agent-bus ticket rechazar 'Fuera de alcance' --id ID
agent-bus ticket cancelar 'Detener el piloto' --id ID
agent-bus ticket reanudar --id ID
```

Solicitar cambios registra una decisión humana desfavorable y conserva el motivo. No abre otra autorización. Para permitir una segunda entrega automática por fallo o dictamen desfavorable, añadir `--devolucion` al iniciar. Se admite una entrega por defecto y dos como máximo. Cada una permite una producción y, en secuencial, hasta una revisión. Nunca se repite un despacho incierto. El máximo se refiere a procesos invocados, no a solicitudes internas del proveedor.

El límite total desde la reserva es de 30 minutos. Sin espera en cola. Cada proceso de participante tiene como máximo 420 segundos o el saldo temporal si es menor. El adaptador de respuesta única no mide avance intermedio, por lo que su límite de inactividad coincide con ese máximo. La cancelación es cooperativa. Un proceso ya iniciado puede terminar, pero su respuesta no autoriza un nuevo despacho. El aviso de escritorio es accesorio. El expediente se encuentra en `~/.local/share/agent-bus/pilots/ID`.

Cerrar la CLI conserva el supervisor. Si muere el supervisor o se reinicia el equipo, consultar por ID y reanudar explícitamente desde producción aún no iniciada, candidato confirmado o revisión pendiente. El bloqueo entre procesos evita dos reanudaciones simultáneas. El reloj y el consumo no se reinician. Si falta la respuesta o no consta su aplicación, se conserva la evidencia y se exige conciliación externa. Los cambios parciales pueden quedar en dev. No existe reconstrucción automática de una respuesta perdida ni garantía de ejecución exactamente una vez. No se probó apagar físicamente el equipo.

### Comprobación del acceso real

[Anthropic explica](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) que `claude -p` con la sesión del plan consume sus límites. Las claves API de Console siguen otra ruta y están excluidas. Si los [créditos de uso](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans) están habilitados, agotar el plan puede activar consumo de pago. Ni el saldo cero ni la recarga automática apagada prueban que estén desactivados. [La fila de /usage](https://code.claude.com/docs/en/costs) puede depender de la versión y de la actualización de datos.

1. Abre [Configuración → Uso](https://claude.ai/settings/usage) en la misma cuenta personal Max con la que iniciaste sesión en Claude Code. Si hay varias cuentas y no puedes identificarla, detente.
2. Comprueba que **Créditos de uso** (Usage credits) está desactivado o que la acción disponible es activar. Si está encendido, desactívalo y vuelve a cargar la página antes de continuar. Si falta el control o el estado es ambiguo, detente.
3. Guarda solo el nombre y el estado del control en una captura PNG propia de hasta 5 MB, sin información personal, en `~/Downloads/claude-max.png`. No la envíes al chat. Conserva el original local si quieres contrastar su huella.
4. En los cinco minutos siguientes ejecuta la comprobación desde la instalación editable. Confirma con `y` únicamente si has comprobado la misma cuenta y mantendrás el ajuste sin cambios. Se limpia el entorno de esta orden para excluir rutas alternativas. No se alteran los ajustes globales.

```bash
env -i HOME="$HOME" PATH="$PATH" .venv/bin/agent-bus resolver 'Corrige la agrupación de líneas repetidas sin perder cantidades' --piloto compras --suscripcion claude --modalidad individual --comprobar --acreditar "$HOME/Downloads/claude-max.png"
```

Esta orden prepara el expediente sin inferencia. Para el otro recorrido elige `--modalidad revision-secuencial` en una comprobación independiente. La prueba queda ligada al expediente y su mandato. El cliente aislado informa de la organización de inicio de sesión. Agent Bus conserva la huella de esa organización, la hora, la declaración del operador y el SHA-256 de la captura. Comprueba formato básico y antigüedad del archivo. No interpreta los píxeles, no coteja automáticamente la identidad web ni consulta el interruptor durante el trabajo. Un archivo manipulado, una declaración incorrecta o un cambio posterior del ajuste invalidan esta evidencia. No hay garantía técnica de gasto cero.

**Solo con autorización de inferencia**. Durante los cinco minutos posteriores a la confirmación, sustituye ID por el del expediente comprobado y ejecuta una vez.

```bash
env -i HOME="$HOME" PATH="$PATH" .venv/bin/agent-bus ticket iniciar --id ID --autorizar
```

La espera cuenta dentro de los 30 minutos desde la reserva. Se vuelve a comprobar Max, la ruta directa y la organización antes de cada despacho. Si caduca antes de iniciar, repite la comprobación. Como alternativa, sustituir `--comprobar` por `--ejecutar` autoriza iniciar inmediatamente tras la confirmación interactiva. Nunca encadenes ambas vías. La cuota restante y la disponibilidad efectiva del modelo son desconocidas.

| Cliente y versión local | Evidencia | Límite |
|---|---|---|
| Claude Code 2.1.337 | Ayuda y auth status en aislamiento, acceso original Max identificado. Doble de transporte probado. | El interruptor requiere verificación del operador. El adaptador previo utiliza modo de impresión, JSON, sin herramientas ni persistencia y un turno. No se invocó en vivo. |
| Codex CLI 0.177.4 | Ayuda de exec, JSON, sesión efímera y sandbox. Contrato simulado. | No se habilitó un transporte real. Falta acreditar cobro, aislamiento de cuenta, modelo y ausencia de rutas auxiliares. |
| agy 1.5.30 | Ayuda de impresión, JSON, modelo y usage. Contrato simulado. | No se habilitó un transporte real. No se comprobó la exclusión de créditos por exceso y el modelo efectivo. |

Fuentes oficiales consultadas el 16 de diciembre de 2026. [Claude Code y autenticación](https://code.claude.com/docs/en/authentication), [opciones CLI](https://code.claude.com/docs/en/cli-reference), [créditos de Claude](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans), [Codex no interactivo](https://developers.openai.com/codex/noninteractive/), [autenticación de Codex](https://developers.openai.com/codex/auth/) y [planes de Antigravity](https://antigravity.google/docs/plans/).

## Contrato del piloto

En importador.py, agrupar(lineas) recibe una lista de hasta 10.000 tuplas de tres textos (referencia, unidad, cantidad). Cantidad positiva en notación fija con hasta 12 enteros y 6 decimales. Devuelve una lista de tuplas de tres textos (referencia, unidad, suma). Una fila por pareja exacta, en orden de primera aparición, distinguiendo mayúsculas y ceros iniciales. Suma decimal exacta en notación fija sin ceros fraccionarios finales ni punto sobrante. No modificar la entrada. La lista vacía devuelve []. Solo biblioteca estándar. Las pruebas permanecen intactas.

La descripción breve complementa el contrato congelado. Este perfil solo acepta las tareas desechables definidas. No descubre por sí mismo reglas empresariales de cualquier repositorio. Si falta el perfil se pide identificarlo antes del despacho. El segundo ejercicio de orden estable solo está disponible con dobles. Cada copia usa la misma base determinista para el mismo ejercicio y antecedentes vacíos. La calibración usa una solución de control separada. Los procesos participantes no reciben el control, los vectores reservados ni las respuestas esperadas. Las pruebas se ejecutan en una copia sin red y sin el directorio personal. El verificador externo compara salidas fuera del proceso del candidato. El aislamiento no constituye una prueba frente a cualquier código hostil.

## Línea base y cambios

Base de trabajo b5e9dca más los cambios locales de entrada. Para reproducir la inspección inicial, aplicar el parche previo a esa base en una copia y revisar resolver, ticket, ticket_runtime y los informes 20, 25 y 30. El parche incremental requiere esa copia previa.

| Paso | Antes y evidencia disponible | Ahora |
|---|---|---|
| Descubrir y preparar | resolver y plan descubrían archivos. El coordinador elegía el perfil, construía el ejercicio y redactaba contrastes externos. | Perfil congelado, Git privado nuevo, pruebas visibles y reservadas, base defectuosa y control verificado antes de delegar. |
| Autorizar | La comprobación original aceptaba sesión firstParty. La cuenta y el coste exigían inspección humana. | Cliente único, rechazo de alternativas y bloqueo por cobro incierto. |
| Producir | start y supervise ya desacoplaban la CLI. El adaptador aplicaba cambios y creaba commits. | Mismos mecanismos, identidad, límites y contexto por intento. |
| Verificar y revisar | Canales locales, E4 y G existentes. El coordinador leía logs y ejecutaba contrastes específicos. H25 y H28 contenían recorridos experimentales. | Verificación reproducible por SHA y árbol, comparación de fallos, perfil individual o revisión secuencial. |
| Recuperar | Recuperación restringida a expedientes concretos y conciliación manual. | ID explícito, exclusión, control de titular, comprobación de reflogs, reanudación desde puntos conocidos y contención si hay incertidumbre. |
| Aprender y decidir | Diario e índice local de lecciones y aceptación del último expediente. | Hallazgos por fuente, criterio, resolución y prueba. Índice separado por ensayo, sin promoción editorial. La aceptación exige inspección de la versión exacta y nueva verificación. |

El acceso local confía en el usuario del sistema. El reflog permite detectar movimientos A–B–A con el registro conservado. No protege contra un administrador que reescriba todos los registros. No confundir la evidencia de verificación con autorización para publicar.

## Validación

```bash
pytest -q tests/integration/test_subscription.py
```

El observador de prueba lee el árbol de procesos en /proc y contrasta sesiones, operaciones, roles y huellas con registros emitidos por los dobles. Se introduce una entrada adicional para comprobar que rechaza desviaciones. El muestreo no garantiza observar procesos efímeros ni peticiones internas de clientes reales. El piloto sintético de Odoo 18 usa la preparación ordinaria de su propio perfil. Todavía requiere un módulo identificable, dependencias locales, pruebas y un contrato de negocio. No se transfieren sus resultados a este ejercicio.

La medición distingue construcción y operación. El piloto registra intervalos, consumos informados por rol y despachos. Los tokens artificiales de los dobles no tienen precio. Cuota, atención humana, coste imputado de suscripción e inferencia real quedan sin medir. Un ensayo satisfactorio sin intervenciones ordinarias no acredita rentabilidad frente al uso directo.
