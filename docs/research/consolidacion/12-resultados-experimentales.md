# 12 · Resultados del primer control experimental

**15 de diciembre de 2026 · Ejecución terminada. Pendiente de revisión del operador.** Sin correcciones de producto, integración de Urdivo ni avance a los apartados 3 a 6. [Plan aprobado](11-plan-experimental.md) · [Observaciones estructuradas](12-evidencia.json) · [Evaluador independiente](../../../experiments/architecture/acceptance.py).

## Resumen ejecutivo

Se ejecutaron E1 → E2 → E4 → E3. Las 37 condiciones se repitieron tres veces desde cero. Las 111 trazas finales no contienen errores de montaje. Para cada condición coincidieron las observaciones registradas en las tres repeticiones. Se compararon estados, recuentos y relaciones de identidad, sin comparar valores aleatorios de credenciales, identificadores ni tiempos. Esto no estima probabilidades de fallo.

| Experimento | Demostrado en el montaje | Primera divergencia y límite |
|---|---|---|
| E1 · 15 corridas | Reapertura con bytes e índice intactos. Acceso a cuatro contenidos explícitamente preservados. | Al retirar el directorio se pierde el índice. Los contenidos solos permiten recuperación parcial. |
| E2 · 24 | El antiguo titular no pudo entregar ni cerrar en 24 de 24 casos. | Ya en la primera escritura tras el relevo, el descriptor previo permite intervenir en el mismo archivo. La reserva cambia la coordinación, no los permisos del sistema operativo. |
| E4 · 36 | Otro cliente autorizado identifica la decisión original. El SHA explícito obsoleto se rechaza tras presentar B. | Sin cambio de candidato, repetir la misma aprobación crea otra decisión y otra entrada de auditoría en la misma sesión y en una nueva. |
| E3 · 36 | Reutilizar la clave conservada evita otra transmisión. Un intento desconocido bloquea la nueva clave. | La pérdida de respuesta puede dejar un intento fallido pese al efecto externo. Al restaurar el origen y volver a ejecutar, se duplica el efecto. Además, el camino de éxito sin HEAD arroja una excepción. |

**Conclusión.** Hay controles reutilizables, pero ninguna de las cuatro garantías completas se extiende a todas las condiciones. El fallo más directamente atribuible al código es la excepción de E3. Los resultados de concurrencia y retransmisión exigen precisar contratos antes de declarar defectos.

## Línea base y controles del montaje

- Agent Bus `bfa4a4d3c13b8ed6c6896b6c4c4c24f39c47e0ee`, rama `codex/consolidacion-arquitectonica`. Sin cambios preparados. Ya estaban modificados CONTEXT.md y los documentos 05, 07, 08, 09 y README de consolidación. 10 y 11 ya estaban sin seguimiento. Se preservaron. El JSON incluye estado inicial, diferencias resumidas, huellas iniciales y las de los scripts.
- Linux x86_64, Python 3.12.7, SQLite 3.46.1, Git 2.47.2, pytest 9.0.3, HTTPX 0.28.1, uv 0.11.25. Entorno instalado del proyecto, HOME temporal, variables vaciadas, sin credenciales de operador. ASGI en memoria, identidades sintéticas, SQLite y directorios nuevos por repetición. Ninguna llamada a proveedores ni a sistemas de negocio.
- [Laboratorio](../../../experiments/architecture/lab.py) fuera de la colección habitual. Observador de prueba separado de las acciones del participante, sin prestar su copia al sucesor. E1 y E2 usan procesos de archivos y barreras de tubería. E4 observa registros SQLite además de las respuestas. E3 cuenta efectos en un diario del destino fuera de la copia restaurada. No hay pausas para decidir el orden. Los límites de tiempo solo protegen el montaje.
- Las primeras invocaciones ordinarias dentro del sandbox quedaron esperando con asyncio y aiosqlite. Se detuvieron y repitieron con el mismo entorno aislado fuera de ese sandbox. E1 se ajustó para observar antes de la salida del escritor. En E4 el reloj inicial también expiró al implementador y devolvió 401 al presentar B. Se redujo la vigencia de S1 a 120 segundos y se avanzó el reloj de autenticación hasta su expiración, manteniendo al autor vigente. En E3 se registró el TypeError y el estado residual en lugar de abortar la observación. Se añadió el control Git sin HEAD. Se volvió a ejecutar la tanda completa en orden tras los ajustes.
- La caracterización registra hechos aunque sean desfavorables. El evaluador aplica criterios separados y devuelve **1** por brechas, **2** por montaje inválido y **0** solo con todas las garantías evaluadas satisfechas. En esta tanda devolvió **1**. Los controles negativos intencionados también aparecen en la salida. No sumar etiquetas como si fueran defectos independientes. No se crearon regresiones de producto.

## E1 · Continuidad

[Recorrido](../../../experiments/architecture/test_arch_continuity.py) · [Artefactos](../../../src/agent_bus/core/artifacts.py#L75). Para respetar la prohibición de commits se preparó un árbol Git con índice en un repositorio temporal sin HEAD. El escritor dejó XML preparado y una versión de trabajo distinta, un archivo nuevo, un binario, una eliminación y un cambio de nombre. El observador comparó huellas por ruta e índice antes de que B escribiera. B consultó la titularidad por HTTP. La ruta original era conocida por el montaje. Se midió reapertura, sin afirmar descubrimiento autónomo.

| Condición · tres veces cada una | Observación y clasificación |
|---|---|
| `reopen` | Cuatro contenidos, ausencia de las rutas eliminada y renombrada, nueva ruta, versión sin preparar e índice idénticos. B añadió el siguiente archivo y registró el paso con HTTP 200. Demostrada la continuación local mínima. |
| `lost` | Tras retirar el área sin captura no se recuperó ninguno de los cuatro contenidos ni el índice. Capacidad ausente en el recorrido. |
| `explicit` | El participante solicitó al almacén existente preservar los cuatro archivos antes de desaparecer. B los localizó por tarea y recibió cuatro respuestas 200 con bytes exactos. Recuperación parcial. El conjunto no aporta por sí solo la semántica de borrado, renombrado o preparación. |
| `missing` | Tres contenidos idénticos y 404 al retirar la única copia publicada del binario. Recuperación parcial, ausencia detectable. |
| `corrupt` | El observador detectó exactamente el binario con un byte alterado. El paso posterior pudo registrarse con 200. Control negativo de integridad, sin atribuir a la ruta de artefactos una validación de todo el directorio. |

El primer corte sin captura y la preservación solicitada al almacén miden compromisos distintos. No se reconstruyó un checkout con ayuda del observador. No se demostró restauración automática, captura preventiva ni entrega Git validada. El paso posterior es un artefacto de prueba, no un commit.

## E2 · Aislamiento

[Recorrido](../../../experiments/architecture/test_arch_isolation.py) · [Reasignación](../../../src/agent_bus/core/tasks.py#L403). Dos procesos bajo el mismo usuario mantienen archivos abiertos antes del relevo. El primer escritor recibe la señal de continuar en el instante elegido. El padre lee el recurso tras cada escritura antes de liberar la siguiente. Se separan el rechazo HTTP, la posibilidad de reservar y la escritura directa. Los escritores de prueba actúan directamente incluso si se rechaza la reserva, para medir el alcance de la barrera.

| Condición · tres veces cada una | Observación y clasificación |
|---|---|
| `no_return` | Sin regreso de A el recurso queda en B. La reserva anterior sigue ocupada y B obtiene 409. Control de progreso material, reserva detenida. |
| `separate` | Archivos distintos. A conserva su aportación y B la suya. La reserva lógica sobre la ruta activa sigue en conflicto. |
| `independent` | Archivos distintos y reloj de la reserva avanzado 301 segundos. B obtiene 200 y ambas aportaciones sobreviven. Aislamiento por separación material. |
| `before` | Dos rutas al mismo archivo. El observador ve A antes de B tras la transferencia. El estado final B ocultaría la interferencia. |
| `after` | B escribe y después A sustituye el contenido. Exclusión material vulnerada en la vía directa. |
| `expired` | B obtiene 200 tras expirar la reserva. El descriptor de A todavía escribe sobre B. |
| `delivered` | B entrega un SHA sintético y la tarea permanece en revisión mientras A altera el recurso. No se cambió ningún objeto Git. |
| `undo` | Control negativo B → A → B. Se detectó la interferencia aunque se restituyó el valor final. |

El bus rechazó ambas actuaciones administrativas de A con 403 y conservó a B como titular. La reserva de B recibió 409 en seis condiciones y 200 en dos. No se probó un runtime que retire descriptores ni aislamiento entre usuarios. El resultado refuta que la reasignación o la expiración de una reserva por sí solas impidan accesos directos. No demuestra un incumplimiento de la reserva cooperativa.

## E4 · Decisiones entre sesiones y clientes

[Recorrido](../../../experiments/architecture/test_arch_decision_replay.py) · [Veredicto](../../../src/agent_bus/core/reviews.py#L22) · [Operación compacta](../../../src/agent_bus/core/coordination.py#L161). Se descartó la respuesta después de confirmar la persistencia. Dos clientes ASGI y un observador sobre SQLite compararon identidad del registro, actor, SHA, historial, auditoría y estados. S1 expirada se rechazó con 401. La consulta por sí sola nunca cambió el historial.

| Condición · tres veces cada una | Observación y clasificación |
|---|---|
| `normal` | Una aprobación y una entrada de auditoría. Lectura atribuible. El comparador detectó además una duplicación inducida únicamente en la traza de control. |
| `same`, `new_session` | Con la misma sesión y con otra del mismo actor, se encontró el registro original y el reenvío recibió 200. Dos identificadores distintos, dos aprobaciones sobre A y dos entradas de auditoría. Unicidad lógica vulnerada bajo la hipótesis de reintento. |
| `reader` | Otro agente del proyecto consultó el dictamen con 200 y su nueva emisión fue rechazada con 409. Se comprobó separación sobre esta actuación, sin presuponer un rol global de solo lectura. |
| `invalid`, `revoked` | Credencial inválida y sesión revocada recibieron 401 al consultar y al emitir. Historial intacto. |
| `next` | S2 recuperó A, el autor presentó B con 200 y el reenvío de A con SHA explícito recibió 409. B siguió sin aprobar. |
| `later` | Tras la respuesta perdida, una solicitud legítima de cambios quedó registrada. La lectura conservó ambas entradas y el reenvío de la aprobación fue rechazado con 409. |
| `revised` | Se solicitaron cambios y se entregó B. Reenvío antiguo rechazado con 409. Revisión activa y B sin aprobación heredada. |
| `key_parallel` | Dos entregas simultáneas con igual sesión, identidad y contenido. Dos respuestas 200, una repetición reconocida y un intento persistido. |
| `key_conflict` | Misma clave con otro SHA en la misma sesión. 200 y 409, un intento. |
| `key_session` | Igual entrega y clave desde otra sesión del mismo actor. Dos respuestas 200, dos intentos y ninguna repetición reconocida. |

El veredicto permite consultar un registro, pero el cuerpo ensayado no proporciona identidad lógica durable para diferenciar un reintento de otra decisión deliberada idéntica. El recuento de aprobaciones duplicadas no demuestra dos publicaciones. La prueba concurrente utiliza la entrega con clave, cuyo ámbito incluye sesión y clase. No extender sus resultados al veredicto ni retirar indiscriminadamente el límite de sesión. Dos clientes HTTP sintéticos no demuestran todavía interoperabilidad real con Urdivo, CLI o MCP.

## E3 · Conciliación

[Recorrido](../../../experiments/architecture/test_arch_reconciliation.py) · [Runtime](../../../src/agent_bus/runtimes/external.py#L43). El destino sintético registra solicitudes y efectos por emisor, destino, importe y tarea. El comando simula pérdida de respuesta saliendo con error después de producir el efecto. Se compara el diario independiente con intentos y recibos locales. La restauración abre una copia SQLite anterior al envío que contiene los encargos y carece de los intentos posteriores. La nueva solicitud proviene del cliente experimental y usa solo los encargos visibles. **No se observó un reenvío espontáneo de Agent Bus.**

| Condición · tres veces cada una | Observación y clasificación |
|---|---|
| `normal`, `unborn` | Sin repositorio y con Git inicializado sin HEAD, el control del destino registró una entrega, un efecto y un recibo en origen. Falló la finalización del runtime en ambos casos. |
| `never` | Primer proceso fallido sin transmitir. La nueva solicitud produjo el único efecto. Progreso parcial por la excepción al finalizar. |
| `same_key` | Con el registro local, la misma clave recuperó el intento fallido. Una transmisión y un efecto, sin recibo. Prevención demostrada en ese ámbito, resultado empresarial inconcluso. |
| `unknown` | El reemplazo del runtime sin el proceso marcó el intento desconocido y rechazó otro inicio. Un efecto sin recibo. Detención segura, sin reparación. |
| `lost` | Efecto consumado, proceso fallido y otra clave. Dos transmisiones y dos efectos para una intención. |
| `pending` | Consulta del observador sin efectos visibles y una solicitud pendiente. El segundo envío y la finalización tardía produjeron dos efectos. La consulta no se suministró al bus. |
| `restored` | Cero intentos visibles al restaurar. La nueva solicitud duplicó el efecto. Falta descubrimiento en la ruta probada. |
| `many` | Se perdieron los tres registros locales. El destino acabó con seis efectos para tres encargos, dos por cada uno. |
| `within`, `expired` | Dos solicitudes con deduplicación del destino durante cinco unidades lógicas. Un efecto al reintentar en la unidad 1 y dos en la 6. La protección pertenece al destino. |
| `simultaneous` | Barrera de salida para dos operaciones con claves distintas sobre una intención. Dos efectos detectados. Control negativo del contador. |

**Defecto reproducido.** En [wait](../../../src/agent_bus/runtimes/external.py#L86-L94) se registra la salida y, si el comando devuelve cero, [la búsqueda de HEAD](../../../src/agent_bus/runtimes/external.py#L207-L223) puede devolver `None`. El argumento llega a `git show` mediante `_diff` y provoca `TypeError: expected str, bytes or os.PathLike object, not NoneType` antes de completar el intento. Se registraron 39 finales de proceso con esta excepción y estado `started`, incluidas las seis ejecuciones de los dos controles. Reproducible sin pérdida de respuesta. Los efectos se contaron independientemente de la excepción. El cierre local satisfactorio queda sin demostrar. No se ensayó un HEAD con commit real.

La ausencia de un intento tras restaurar no equivale a una consulta negativa al destinatario. El diario es exclusivo del observador. La atribución se limita a recibos observados y no se simuló un conciliador que reparase el origen. Quedan sin demostrar búsqueda autónoma, atribución completa y reparación. El carácter local de la clave del runtime y la deduplicación del destino son límites distintos.

## Reproducción

Desde la raíz con el entorno existente. El directorio temporal guarda únicamente archivos de la nueva corrida. El evaluador no sobrescribe la evidencia conservada. La salida 1 de aceptación se espera ante las brechas medidas.

```sh
set -eu
out=$(mktemp -d)
lab=experiments/architecture
run_synthetic_lab() {
  env -i HOME="$out" PATH="$PWD/.venv/bin:/usr/bin:/bin" PYTHONPATH="$PWD/src" \
    PYTHONDONTWRITEBYTECODE=1 AGENT_BUS_ALLOW_UNSIGNED=0 GIT_CONFIG_NOSYSTEM=1 \
    LC_ALL=C.UTF-8 python "$@"
}
run_synthetic_lab "$lab/test_arch_continuity.py" > "$out/E1.json"
run_synthetic_lab "$lab/test_arch_isolation.py" > "$out/E2.json"
run_synthetic_lab "$lab/test_arch_decision_replay.py" > "$out/E4.json"
run_synthetic_lab "$lab/test_arch_reconciliation.py" > "$out/E3.json"
run_synthetic_lab - "$out" <<'PY'
import json, pathlib, sys
folder = pathlib.Path(sys.argv[1])
runs = {e: json.loads((folder / (e+".json")).read_text()) for e in ("E1","E2","E4","E3")}
assert all(len(runs[e]) == n for e,n in zip(runs,(15,24,36,36)))
(folder / "runs.json").write_text(json.dumps({"runs":runs}))
PY
run_synthetic_lab "$lab/acceptance.py" "$out/runs.json" > "$out/grades.json"
```

Para reevaluar solo lo conservado, usar `.venv/bin/python -B experiments/architecture/acceptance.py docs/research/consolidacion/12-evidencia.json`. El JSON de entrada contiene variantes y repeticiones individuales. El evaluador escribe por salida estándar la clasificación de cada garantía. Un fallo de montaje se conserva como error, sin convertirlo en un resultado favorable.

## Integridad y suite ordinaria

Antes y después, la colección de pytest tuvo los mismos 1.556 identificadores en el mismo orden. Se ejecutó un subconjunto de 36 pruebas ordinarias en ambas ocasiones, todas satisfactorias. No se ejecutó la suite completa. Se excluyeron recorridos que crean commits o requieren recursos ajenos al alcance. Los experimentos quedan fuera de `testpaths`. Ruff pasó sobre los archivos experimentales.

```sh
run_ordinary_check() {
  env -i HOME="$(mktemp -d)" PATH="$PWD/.venv/bin:/usr/bin:/bin" PYTHONPATH="$PWD/src" \
    PYTHONDONTWRITEBYTECODE=1 GIT_CONFIG_NOSYSTEM=1 LC_ALL=C.UTF-8 \
    python -m pytest -p no:cacheprovider -q "$@"
}
run_ordinary_check --collect-only
run_ordinary_check tests/test_coordination_workflow.py tests/integration/test_artifacts.py tests/unit/test_tasks.py tests/unit/test_locks.py
.venv/bin/ruff check --no-cache experiments/architecture
git diff --exit-code HEAD -- src tests config pyproject.toml uv.lock
git ls-files -z src tests pyproject.toml uv.lock config | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum
```

Huella agregada previa y posterior `df898c79e54da251940bdd13d6ea8d1f93360c1cd2b2c70937a3bdedf3366470`. No hubo diferencias en esos archivos ni cambios de esquema. Las bases de laboratorio se inicializaron con el producto existente.

## Prioridades para la revisión del operador

1. **Finalización y efectos.** Decidir el contrato del comando sin HEAD y cómo conservar su desenlace tras un error de inspección. Reutilizar la distinción entre intento desconocido, recibo y efecto. Antes de habilitar reintentos sensibles, exigir una estrategia demostrable ante pérdida del origen.
2. **Interoperabilidad.** Conservar el control de SHA obsoleto y la sesión como frontera de acceso. Determinar qué decisiones necesitan distinguir una retransmisión de otra emisión legítima idéntica. Usar los contrastes de entrega con clave como referencia, sin extender automáticamente su ámbito.
3. **Aislamiento.** Reutilizar comprobaciones de titularidad, separando el relevo de la reserva y la exclusión física. El ensayo obliga a distinguir continuidad de la autoridad y continuidad de la capacidad de escribir.
4. **Continuidad.** Acordar qué debe preservarse además de los bytes según la siguiente actuación. Reutilizar el almacén y sus comprobaciones. Probar en otra etapa si se necesitan índice, cambios de nombre y eliminaciones atribuibles para reconstruir el trabajo.

Los experimentos muestran por qué conviene separar la preservación de bytes de la continuidad, la titularidad del control material, la clave de la intención y la consulta de una decisión de su retransmisión. Mantener las distinciones de 2.4 a 2.7. Cada abstracción futura deberá resolver una brecha reproducida o una garantía comprometida. La siguiente decisión pertenece al operador.
