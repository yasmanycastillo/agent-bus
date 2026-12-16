# Tu primer ticket en Codec

Abre la copia Git limpia del proyecto. Describe qué falla, qué resultado esperas y qué debe conservarse. Para el primer caso de Agent Bus, desde la raíz de esta rama, usa el ejecutable del entorno preparado por Codec.

```sh
agent-bus resolver "Al cargar YAML, rechaza con ValueError las secciones reputation y weights que no sean mapas. Conserva los valores por defecto y añade pruebas de regresión."
```

Revisa qué se compartirá, qué se podrá cambiar, qué pruebas se ejecutarán y el presupuesto. Si la selección es incorrecta, responde que no. Puedes nombrar el archivo en la frase. Para una ruta ambigua existen las opciones repetibles `--archivo` y `--prueba` relativas a la raíz. Añadir `--plan` muestra la propuesta sin contactar con Claude. El texto del ticket puede quedar en el historial de la terminal. Nunca escribas secretos o datos de clientes.

Si autorizas, puedes cerrar la terminal y hacer otra cosa. Mantén el equipo encendido y esta copia limpia. Puedes trabajar en otra copia. La aplicación intenta avisarte en el escritorio. Al volver al mismo repositorio, incluso desde otra terminal, consulta lo que pasó.

```sh
agent-bus ticket
agent-bus ticket cambios
```

La primera consulta muestra el responsable, el estado, la explicación del productor, las observaciones del revisor, los riesgos, las pruebas, la duración y el consumo disponible. La segunda muestra el cambio completo. Comprueba si resuelve tu problema y si falta algún caso importante. Para posponer la decisión, deja el ticket abierto. Para decidir, ejecuta solo una de estas órdenes.

```sh
agent-bus ticket aceptar
agent-bus ticket rechazar
```

Si la primera entrega necesita ajustes, puedes devolverla con una observación en lenguaje natural. La solicitud conserva la primera aprobación y abre otra revisión sobre un commit nuevo. Por ejemplo, para limitar la operación al movimiento de un import existente en un archivo de pruebas se usa la opción siguiente.

```sh
agent-bus ticket corregir "Mueve el import tardío al bloque inicial de terceros" --solo-importaciones
```

En una devolución ordinaria omite la opción para permitir cambios de implementación dentro del alcance y nuevas pruebas al final. Se exige confirmación del envío. Se usa la segunda entrega disponible y el saldo original con el mismo plazo desde el lanzamiento, incluida la espera por la decisión. Para esta devolución se exigen pytest y Ruff sobre los archivos afectados. La primera aprobación permanece en `agent-bus ticket anterior`. Solo se puede decidir sobre la entrega actual. El rechazo cierra la solicitud sin reactivar al productor.

La aceptación registra tu decisión local y comprueba de nuevo que la entrega verificada sigue vigente. Tu rama permanece intacta. Para recuperar el parche y el historial, `agent-bus ticket detalle` muestra la carpeta privada del encargo y la evidencia técnica. El parche acumulado de la última entrega queda en esa carpeta. La integración requiere una actuación posterior por el proceso normal del equipo.

Si el estado es bloqueado, consulta el detalle. Comprueba el último paso y el consumo antes de cerrar con rechazo. La pérdida del supervisor se detecta al consultar el ticket. Nunca se repite automáticamente una llamada incierta. Un bloqueo por autenticación requiere revisar la sesión de Claude. Un bloqueo por deriva requiere comprobar si cambió la copia de origen. Un rechazo conserva el expediente y permite un nuevo encargo.

## Desde Codex o Claude Code

Con permiso para ejecutar la CLI local, puedes pedir al coordinador lo siguiente.

> Prepara con Agent Bus este ticket en el proyecto abierto. Enséñame primero los archivos, las pruebas y el gasto propuesto. Tras mi autorización, delega la implementación y la revisión. No publiques nada. Cuando regrese, muéstrame el resumen y los cambios para que yo decida.

El coordinador interpreta la petición y puede aclarar alcance o elegir archivos. Ejecuta `resolver --plan` y, solo tras autorización para ese alcance, `resolver --autorizar` con el mismo ticket y rutas. Para consultar usa `ticket`. No debe redactar un dictamen sustitutivo ni aceptar por su cuenta. Esta versión utiliza la terminal del cliente. El MCP existente conserva sus herramientas de coordinación y aún no expone una orden integral equivalente. El aviso local no despierta por sí mismo un chat.

## Preparación única a cargo de Codec

- Usa Linux con Git, Python 3.12, uv, bubblewrap funcional, Claude Code nativo y una cuenta de Anthropic autorizada para compartir el código. Las notificaciones gráficas requieren una sesión D-Bus y notify-send. El aviso también queda en disco.
- Instala esta revisión de Agent Bus desde el checkout de la rama de trabajo. Ejecuta `uv sync --extra dev` en ese checkout y pon su directorio `.venv/bin` en la ruta de comandos para la sesión. Comprueba `agent-bus resolver --help`. El paquete global anterior puede carecer de esta orden. No hace falta inicializar un hub ni configurar agentes por ticket.
- El desarrollador inicia sesión una vez con `claude auth login` si hace falta. El perfil usa las credenciales locales estándar de Claude Code en Linux, montadas en lectura para el cliente. La comprobación local no acredita cuota o acceso remoto al modelo. No se heredan proxies de proveedor ni secretos de la terminal.
- Usa repositorios de confianza, sin datos empresariales ni credenciales, con pruebas Python ejecutables en el entorno de Agent Bus. Este primer perfil admite hasta cinco fuentes Python y cinco archivos de pruebas existentes, sin submódulos ni enlaces, con 60 KB en total incluidas las instrucciones. Selecciona por ruta, nombre o coincidencia de identificadores. Si no puede acotar, pide rutas. No habilita un servidor Odoo ni usa bases de datos de clientes.

## Alcance comprobable y separación de funciones

| Situación previa | Qué requería |
|---|---|
| CLI guiada, workflows y runtimes | Elegir actores, capacidades, comandos y pruebas. El flujo de integración podía unir cambios. |
| MCP y bus | Identidades, asignaciones, buzones, bloqueos y entregas disponibles. El coordinador debía enlazar los pasos y vigilar la ejecución. |
| Laboratorio | Ya automatizaba correcciones y recuperación en casos prefijados con directorios, credenciales y evaluadores específicos. |
| Nuevo recorrido | Una orden prepara el alcance y solicita permiso. El supervisor opera en segundo plano y conserva un ticket activo por copia. |
| Pendiente | Ampliar a pruebas de Odoo sobre una copia desechable y mejorar la selección en repositorios ambiguos. |

El supervisor crea un clon local sin remoto y espacios Git separados. Usa el bus FastAPI dentro del proceso, con SQLite por encargo y sesiones autenticadas distintas para coordinación, implementación y revisión. Entrega la instrucción por buzón. Dos invocaciones independientes de Claude Code reciben solo el contexto preparado, sin herramientas de terminal. Comparten cuenta, modelo y proveedor. El productor propone ediciones literales. El adaptador valida rutas, conserva pruebas anteriores, aplica y confirma el cambio en privado. El revisor recibe el árbol pertinente, el diff y los resultados de pruebas. Sus observaciones viajan por el bus a una segunda entrega si corresponde. La decisión de revisión queda ligada al commit exacto.

El verificador Git recompone en un clon temporal, ejecuta pytest en lectura sin red y repite con las pruebas originales si se añadieron casos. Usa el entorno Python de Agent Bus y desactiva la carga automática de plugins. Una suite vacía, incompleta o fallida impide aceptar. Las explicaciones provienen de los participantes. La comprobación técnica no demuestra que el ticket esté completamente especificado. Se confía en el operador local y en el repositorio. Las restricciones de negocio en lenguaje natural requieren revisión humana.

El perfil propone 120.000 tokens nominales por ticket. Como referencia, una entrega anterior de otra tarea consumió 52.942 entre ambos roles. Dos rondas similares sumarían 105.884, con 14.116 de margen. Se exige saldo de 60.000 antes de producir y 20.000 antes de revisar. Máximo de cuatro invocaciones de cliente, 300 segundos por invocación y 30 minutos nominales por ticket. Una fase en curso puede rebasar el plazo. Se cuentan entrada, salida y caché al retorno. El coste comunicado por el cliente es una estimación, no una factura. El exceso de una llamada y el saldo desconocido tras una interrupción son riesgos abiertos.

## Caso real de validación YAML

En Agent Bus, `load_config` lanza AttributeError para `reputation: []` y acepta una cadena donde espera un objeto de pesos con `reputation: {weights: invalid}`. Se reprodujeron ambos comportamientos con YAML temporal. Las siete pruebas previas de configuración pasan. El encargo debe rechazar ambos casos con ValueError, conservar configuraciones válidas y valores por defecto y aportar pruebas específicas. La selección prevista comprende `src/agent_bus/config.py`, `tests/unit/test_config.py`, `AGENTS.md` y `CLAUDE.md`. El ticket ya se ejecutó y se devolvió una vez. El operador aceptó la entrega corregida da93994. El ticket está cerrado sin publicación. Véase la [retrospectiva y prueba de continuidad pendiente](retrospectiva-ticket-yaml.md).

## Preparar un repositorio Odoo

Desde el repositorio de módulos, ejecuta `agent-bus preparar-odoo --community /ruta/a/odoo`. Puedes omitir la opción si solo quieres ver módulos, pruebas y dependencias declaradas. Se examina el último commit. El comando no ejecuta los módulos ni consume inferencia. La [preparación del primer caso](preparacion-odoo.md) explica qué falta para verificarlo.
