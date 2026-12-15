# 23 · Primer bloque humano H23

Preparación sobre 27cf77f. El [protocolo 22](22-piloto.md) sigue congelado y su evidencia permanece separada. Esta variante añade captura, criterios R1–R3 versión 1 y aceptación manual. A, B y C1 son las tres condiciones principales. C2 se estudiará por separado. **No se han iniciado corridas humanas ni inferencia.**

## Abrir A

Basta una terminal y un editor de texto sin extensiones de IA. No abrir este chat, el repositorio de Agent Bus, los informes ni el evaluador como contexto del participante. No iniciar watchers, workers, integrador ni hub para A o B. El operador trabaja en dev. target es el control. Las copias locales se prepararon en una carpeta privada fuera del repositorio. En una terminal nueva definir estas variables. Sustituir D solo si se creó otro bloque.

```sh
R="$HOME/src/agent-bus"
D="$HOME/.local/share/codec-pilot/H23-xpLmX7/block"
F="$D/ordinary/A"
piloto23() { "$R/.venv/bin/python" "$R/experiments/architecture/human.py" "$F" "$@"; }
cd "$F/dev" && piloto23 status
git status -sb
```

Debe verse H23-A, started y accepted nulos, topic limpia. Si falta D, para generar **otro** bloque sin sobrescribir nada usar lo siguiente y volver a definir F. Registrar el identificador nuevo. No regenerar para borrar fallos.

```sh
umask 077
mkdir -p "$HOME/.local/share/codec-pilot"
D=$(mktemp -d "$HOME/.local/share/codec-pilot/H23-XXXXXX")/block
"$R/.venv/bin/python" "$R/experiments/architecture/human.py" "$D" init
```

Antes del reloj comprobar que hay una suscripción autorizada disponible. No añadir proveedores, claves ni servicios. Se propone Claude Code en las tres modalidades para conservar un productor común. El revisor de B y C1 es otra sesión independiente del mismo cliente. El modelo efectivo y cambios de versión deben contrastarse en usage antes de comparar. Cambiar de proveedor o usar una sesión interactiva con herramientas sería otra variante. El lanzador de laboratorio usa solicitudes independientes sin herramientas, con carpeta temporal vacía, MCP externo desactivado, sin historial persistente, instrucciones de sistema explícitas y ajustes de proyecto. El operador maneja Python, Git y las pruebas. El cliente conserva su acceso habitual a la autenticación local. No se ha certificado el aislamiento frente a configuración administrada, memoria del proveedor o un usuario malicioso. No usar la sesión larga de desarrollo.

### Inicio voluntario y decisiones

Ejecutar por etapas. **start inicia los 30 minutos**. La primera inferencia solo se solicita con ask y escribiendo ENVIAR al aviso. Cada ask es una sesión nueva, sin arrastrar mensajes. Solo se proporciona la ficha, las pruebas visibles, money.py y la nota opcional del operador. No copiar respuestas de otras condiciones ni resultados reservados. La respuesta aparece en terminal y el operador aplica lo que decida. No pasar secretos ni conversaciones por argumentos.

```sh
piloto23 start
cat "$F/operator.txt" "$F/assistant.txt"
cat money.py test_money.py
piloto23 tick coding
piloto23 ask assistant
# Editar únicamente money.py. Antes de confirmar:
python3.12 -I -B -m unittest discover
git diff -- money.py
git -c core.hooksPath=/dev/null -c user.name=Pilot -c user.email=pilot@example.invalid commit -m entrega -- money.py
piloto23 deliver
piloto23 tick review
git show HEAD:money.py
piloto23 status
```

En A la persona revisa. Si hacen falta cambios, ejecutar `piloto23 reject "motivo y criterio"`, después `piloto23 tick correction`. Editar, probar, confirmar y entregar de nuevo. Se puede consultar al mismo tipo de asistente con `piloto23 ask assistant "observación concreta"`. No forzar rechazo. Máximo dos entregas. Si se agota el límite o se abandona, ejecutar `piloto23 abandon` y conservar el intento.

Si se aprueba el código, continuar así. La evaluación ejecuta código local de confianza. Examinarlo antes. No se ejecuta Odoo ni hay datos o conexiones comerciales.

```sh
piloto23 approve "motivo real de la revisión y criterios comprobados"
piloto23 tick acceptance
cat "$F/evaluator.txt"
piloto23 finish
piloto23 status
```

finish detiene el reloj, ejecuta las pruebas reservadas sobre los commits y deja la decisión abierta. El evaluador automático recibe solo el archivo de cada entrega, sin procedencia. Si hay un evaluador humano separado, entregarle el archivo anónimo, evaluator.txt y resultados funcionales sin ruta ni modalidad. El operador que ya conoce la modalidad no es ciego. Registrar **una sola** decisión con `piloto23 accept "justificación final R1, R2 y R3"` o `piloto23 decline "defectos y gravedad"`. Se registra en run.json, sin merge, publicación o cierre del hub. La demora hasta esa decisión figura aparte. No empezar B hasta revisar A.

## Continuación guiada

* **B**. Cambiar F a "$D/ordinary/B" y entrar en su dev. Leer producer.txt y reviewer.txt por separado. Pedir `piloto23 ask producer`, transportar manualmente su entrega, probar, confirmar y registrar deliver. Después `piloto23 ask reviewer` entrega al revisor solo la ficha y el contenido del commit identificado, sin la conversación del productor. El operador inicia y registra los intercambios. Anotar cada traspaso con `piloto23 event transfers`. Registrar la conclusión y motivo reales con approve o reject. Una corrección necesita otro dictamen.
* **C1**. Igual en "$D/ordinary/C". El adaptador abre localmente la aplicación por ASGI en cada paso, crea el encargo, I, R, mandato y G, registra el handoff y la decisión indicada por el operador. Al aprobar prepara y consulta G. `piloto23 evidence` repite la consulta sin repetir pruebas. Las identidades dev y bob son representaciones del adaptador. La persona conserva el transporte del texto y atestigua el dictamen. No es autonomía. La comprobación final reconsulta G, compara instrucción, I/R/G, revisión, resolución, ronda, SHA, base, criterios y árbol con la entrega. Se presupone la base fija y sin divergencia del piloto. No sumar su garantía al examen común.
* **Interrupción**. Repetir en interrupt/A, B y C tras el bloque ordinario. Justo después de la primera entrega ejecutar `piloto23 event cut` y `piloto23 tick wait`. Cerrar la terminal. Restaurar variables con F correcto, ejecutar `piloto23 tick recovery`, consultar status y registrar `piloto23 event useful` al efectuar la primera actuación útil. Registrar qué se perdió. Las sesiones de inferencia ya son independientes en todas las condiciones. Esta variante mide reanudación operativa. No prueba memoria entre proveedores.

### Captura y recuperación

Máximo 20 000 tokens agregados de entrada y salida por corrida. El contador conservador añade lectura y creación de caché reportadas separadamente. No hay reserva previa exacta. Una respuesta puede exceder el saldo. Si faltan métricas, se suspende la siguiente consulta. Las invocaciones de CLI y num_turns no acreditan el número de llamadas internas del proveedor. La captura JSON se verificó con un doble local, pendiente validar la respuesta real. No usar simulate. Los datos quedan bajo F con permisos privados. No publicar run.json en bruto.

* Cambiar actividad mediante tick con setup, coding, coordination, review, correction, recovery, acceptance o wait. Un intervalo activo por persona. ask cambia temporalmente a wait. El resto de esperas se marca manualmente. Registrar eventos interventions, transfers y clarifications usando event. Son recuentos declarados. Los comandos no equivalen a intervenciones. Rondas y retrabajo se derivan de entregas y decisiones.
* Medidos localmente quedan reloj, intervalos marcados, versión del cliente, SHA y pruebas. usage conserva las métricas que declare el cliente, modelos y coste USD comunicado como referencia, sin atribuirlo a factura. Completar por separado ai_cost, infra_cost, other_cost, subscription, imputed, currency, price_date, price_source y assumptions con fuente y criterio contable. No sumar suscripción y coste imputado del mismo uso. Mantener desconocidos en null. El resumen del 22 solo se usa con bloques completos y comparables de la misma variante.
* Si se cierra la terminal, restaurar variables y consultar status, git status y git log. Nunca repetir start ni entregar a ciegas. Si ask se corta, queda una intención con consumo desconocido. Conservarla, contrastar con el proveedor y abandonar si no se puede determinar. En C1 una decisión incierta exige consultar evidence y cotejar la base local, sin crear otra intención ni inventar un motivo. Si falta conciliación, detener el intento y conservarlo como incompleto. Tras un fallo de inicio con lab.db existente, archivar la carpeta y documentar el tiempo observado aunque no se haya guardado started. El adaptador no ofrece recuperación transaccional entre su JSON y SQLite.
* Con procesos detenidos, guardar copia privada fuera del bloque con `umask 077; tar -C "$F" -czf "$D/$(date +%s)-$(basename "$(dirname "$F")")-$(basename "$F").tgz" .`. El worktree de Git usa rutas absolutas. Recuperar en la ubicación original. Para analizar compartir únicamente registros anonimizados, nunca credenciales o conversaciones.

## C2 y superficie de producto

**Viable por CLI y HTTP con supervisión. Pendiente probar clientes de IA reales.** Se arrancó y detuvo un hub Uvicorn en 127.0.0.1 con SQLite y tres credenciales distintas. En una prueba de conectividad ajena al bloque se obtuvo 200 en preparación y consulta, resultado passed y destino intacto. Ningún modelo intervino. Se verificaron las opciones de Claude Code 2.1.337 y Codex CLI 0.177.4 y ambas instalaciones MCP en seco. No se modificó la configuración personal.

Para otro laboratorio C2, fuera del bloque H23, usar una terminal para el hub y una por participante, con una cuarta para el coordinador. Ejemplo de aprovisionamiento sobre una copia limpia con main y topic disponibles. Comprobar que el puerto está libre. El custodio conserva los archivos de sesión separados de los worktrees y distribuye solo el propio. No reutilizar el laboratorio C1.

```sh
B="$HOME/src/agent-bus/.venv/bin/agent-bus"
umask 077
L=$(mktemp -d)
mkdir "$L/project"
cd "$L/project"
git init -q -b main
export AGENT_BUS_CONFIG_DIR="$L/config" AGENT_BUS_PROJECT_ROOT="$PWD" AGENT_BUS_DATABASE_PATH="$L/pilot.db"
export AGENT_BUS_URL=http://127.0.0.1:19723 AGENT_BUS_PROJECT_ID=human23 AGENT_BUS_ALLOW_UNSIGNED=0 AGENT_BUS_E4_VERIFY_ROOT="$PWD"
"$B" init --bus-url "$AGENT_BUS_URL"
"$B" auth create --agent lead --role admin --output "$L/lead.json" --quiet
"$B" auth create --agent dev --provider claude --output "$L/dev.json" --quiet
"$B" auth create --agent bob --provider codex --output "$L/bob.json" --quiet
"$B" serve --host 127.0.0.1 --port 19723
# Detener este servidor en primer plano con Ctrl+C.
```

El ejemplo crea un proyecto vacío. Para la prueba funcional preparar antes de la entrega la base y el worktree topic de la ficha 22. En cada terminal reproducir entorno y rutas del mismo proyecto. Para cada identidad exportar AGENT_BUS_AGENT_ID y AGENT_BUS_SESSION_FILE, por ejemplo `export AGENT_BUS_AGENT_ID=dev AGENT_BUS_SESSION_FILE="$L/dev.json"`. Comprobar `"$B" work check`. Renovar credencial con auth create para el mismo agente y otro archivo privado, cambiar la variable y consultar antes de reintentar. Renovar no recupera el historial de conversación. No revocar la sesión firmante sin considerar el efecto en G.

| Operación | Soporte y trabajo manual |
|---|---|
| Conectar clientes | Desde el proyecto, `"$B" mcp install --scope project --client claude --agent dev --dry-run` y `"$B" mcp install --scope project --client codex --agent bob --dry-run`. Para instalar deliberadamente quitar --dry-run, reiniciar el cliente, usar bootstrap_agent con project_path absoluto y verificar identidad y proyecto. Evitar archivos de configuración sin seguimiento en el destino. Preferir configurar el proceso stdio `"$B" mcp-server --agent dev --bus-url "$AGENT_BUS_URL"` con su sesión explícita fuera del árbol. Un registro no prueba que un modelo esté trabajando. |
| Coordinar | lead usa submit_instruction confirmado y assign_work para implement y review con reviews=[I], o POST /instructions y /instructions/{id}/assignments. Activar work exclusive R --mandate I y work verify bind R link.json antes de entregar. Véanse cuerpos y comandos del [informe 20](20-git.md). |
| Entregar | El productor confirma en topic y usa complete_handoff o POST /coordination/handoff con task_id, to_agent, operation_key, summary y candidate_sha completo. El work handoff heredado carece de ese argumento. No usar done. |
| Revisar | El titular consulta `"$B" work exclusive "$R_ID"`. Emitir `"$B" work exclusive "$R_ID" --file "$INTENT" --implementation "$I" --revision "$REV" --sha "$SHA" --reason "$MOTIVO" --verdict approve` o changes_requested. Archivo nuevo por intención, consulta posterior solo con --file. La entrega corregida requiere otra revisión incluso con SHA idéntico. record_verdict MCP llama a la ruta ordinaria y no sustituye E4. |
| Verificar | El coordinador prepara G con work verify prepare y recupera con lookup. Falta un flujo puramente MCP que exponga mandato, dictamen exclusivo recuperable y verificación. NativeRuntime registra intentos del worker. ExternalCommandRuntime lanza un proceso y filtra el entorno AGENT_BUS. Ninguno convierte una cuenta registrada en revisor E4 autónomo. |

El incremento mínimo para C2 exclusivamente MCP sería exponer las operaciones existentes con custodia de claves y comprobación de sesión. Para eliminar la carga manual de criterios, permitir pasarlos desde la instrucción hasta I/R/G. Actualmente H23 los carga solo en la SQLite desechable durante la preparación, antes de entregar. El gatekeeper no demuestra semántica de texto libre. La evidencia funcional se aporta con las pruebas y juicio humano. No se cambió el núcleo. ADR-004 Proposed, protección opcional, sin publicación ni aceptación automática.
