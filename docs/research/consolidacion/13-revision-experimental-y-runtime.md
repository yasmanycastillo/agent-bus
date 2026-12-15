# 13 · Revisión experimental y finalización de comandos externos

15 de diciembre de 2026 · Iteración local autorizada en dos fases. Se mantiene el punto de control antes de los apartados 3 a 6.

**Revisión del operador.** Fases A y B aprobadas con sus limitaciones. La [propuesta de ADR-004 para E4](14-contrato-identidad-e4.md) desarrolla la orientación conceptual aprobada. La revisión conjunta del contrato sigue pendiente.

**Resultado.** Los 39 finales de proceso que antes lanzaban `TypeError` terminaron en `completed`. El diario independiente del destino siguió registrando exactamente los mismos efectos, incluidas las duplicaciones. Corregir la finalización del proceso resuelve una pérdida de estado local. La incertidumbre tras un envío sigue requiriendo una decisión de contrato.

## Evidencia y método

- [Informe 12](12-resultados-experimentales.md) y [111 trazas originales](12-evidencia.json) intactos. SHA-256 respectivos `e0b19d07405118dc6df7f0d000b495dcd96122e6c3f732eec71a8199813cfda8` y `198df7d346c14a7c9d9d5abe25bf83d5a8822261c965046c33af38ac40884ed6`.
- [111 trazas posteriores y huellas](13-evidencia.json). El producto de 12 en `bfa4a4d` y el de `b1c7fe2` coinciden en `src`. La segunda tanda usa el árbol de trabajo de este último con la corrección local. Sin commit de producto.
- [Comparación](13-comparacion.json). Clave de unión por experimento, caso y repetición. Las 37 filas agrupan ternas idénticas de clasificaciones. `v1_12` conserva la salida original de garantías, `v2_12` reclasifica las mismas observaciones y `v2_13` aplica el mismo evaluador revisado a la nueva tanda. Los datos observados permanecen en sus dos archivos de evidencia.
- Mismos guiones y laboratorio, tres repeticiones nuevas por condición, orden E1 → E2 → E4 → E3. HOME temporal, entorno vacío salvo variables explícitas, ASGI en proceso, SQLite local, ejecutores y destinos sintéticos. Las pruebas ordinarias se ejecutaron en paralelo con la nueva tanda y no se compararon tiempos de rendimiento.

## Fase A · Qué acredita cada traza

El [evaluador](../../../experiments/architecture/acceptance.py) verifica la huella de 12 y usa su inventario como referencia empírica fija. Separa validez del montaje, observación, coincidencia histórica y juicio de garantía. Coincidir con 12 al volver a leer 12 comprueba la comparación consigo misma. La expectativa de éxito se define por el comportamiento exigido al caso, independientemente de la coincidencia histórica. Una corrección legítima puede divergir de 12.

Se detectan identidades desconocidas o duplicadas, errores del montaje, repeticiones ausentes, campos y tipos incorrectos, historiales incompletos, contadores imposibles y contradicciones entre recepciones y efectos. Si faltan datos requeridos se suspende el juicio de la fila. Un inventario completo observado y vacío sí permite detectar un efecto ausente. La validez estructural por sí sola no certifica la veracidad del observador.

| Ensayo | Cambio de lectura sobre 12 | Evidencia adicional necesaria |
|---|---|---|
| E1 | La continuidad exige además propietario y cambios sin preparar. Solo reabrir el entorno supera el conjunto. Recuperar los cuatro contenidos explícitos deja sin demostrar la recuperación del índice y del área original. | Vínculo verificable de materiales, índice, entorno y siguiente paso cuando se pierde el directorio. |
| E2 | Tres `no_return` pasan de exclusión demostrada a sin intento. Seis `separate` o `independent` acreditan confinamiento. Doce escrituras de A interfieren en las cuatro condiciones compartidas. Ninguna traza acredita una escritura denegada. El 403 administrativo, la reserva y la escritura de B se califican por separado. | Identidad física del recurso, intento, resultado de la escritura y denegación observada en la barrera efectiva. La señal sintética `write_denied` solo se ensayó en pruebas del evaluador. |
| E4 | Se conservan los criterios de historial, acceso, vigencia y entrega. Repetir el veredicto en la misma sesión o en otra agranda el historial. La entrega con clave en otra sesión también se distingue de la repetición dentro de sesión. | Intención estable para diferenciar retransmisión de nueva decisión. Para reexaminar el control interno de duplicación habría que exportar su traza artificial separada. |
| E3 | Se comparan por separado multiplicidad, cobertura de las intenciones T1 o T1–T3, conjunto exacto de identificadores, estados devueltos y persistidos, atribución, reparación y progreso. En las 33 observaciones ordinarias están todas las intenciones previstas y ninguna extra. Hay duplicación en 15. | Relación individual entre intención, intento, envío, recibo y efecto. Registrar qué descubrió el sustituto, consulta al destino, decisión de conciliación y estado local posterior. Los totales de recibos y los estados agrupados no permiten reconstruir esos enlaces. |

En E3, `failed` es el desenlace local previsto para una salida no nula, incluso si el destino actuó. En `same_key` se recupera el fallo existente. En `unknown` se esperan estado desconocido y bloqueo del siguiente despacho. Esa combinación demuestra el comportamiento local previsto y una detención segura del progreso. El observador ve un efecto, pero no se acredita reparación. La atribución y la reparación quedan inconclusas incluso habiendo recibos. Tras restaurar, cero intentos visibles acredita la ausencia local en ese instante. Falta observar si otra vía puede descubrirlos. La correspondencia se limita a identificadores sintéticos, sin evaluar el contenido empresarial.

**Controles.** Las nueve inyecciones deliberadas detectaron el binario alterado, la secuencia B → A → B y el efecto doble simultáneo en las dos líneas base. Se evalúan como controles del montaje, sin sumar defectos. En el último caso se conserva aparte la concordancia de los estados de proceso. E4 comprueba internamente una copia alterada en `normal`. No constituye una fila adicional.

**Pruebas del instrumento.** Pasaron las 21 [pruebas](../../../experiments/architecture/test_acceptance.py) antes de modificar el runtime. Incluyen cegado de controles, datos ausentes y mal tipados, falsa denegación inferida por ausencia de cambios, errores de identidad y multiplicidad, estado cancelado sin excepción, persistencia discordante y una finalización correcta que difiere de la lectura histórica. Las 111 filas de 12 superaron la validación de entrada.

## Fase B · Defecto y alcance de la corrección

Las [regresiones](../../../tests/unit/test_external_wait.py) se ejecutaron antes de cambiar el producto. Fallaron únicamente el directorio sin repositorio y el repositorio sin primer commit. Los otros cinco casos pasaron. Con salida cero, `_head()` devolvía `None` y `_diff()` lo pasaba a la creación del proceso Git. La excepción ocurría antes de guardar el estado terminal.

En [ExternalCommandRuntime.wait](../../../src/agent_bus/runtimes/external.py) se condicionó la lectura del diff a disponer de SHA. Se conserva el camino de finalización común y la revisión sigue requiriendo SHA. No se capturan excepciones nuevas. Los commits auxiliares solo se crearon en repositorios desechables.

| Condición | Observación tras el cambio |
|---|---|
| Éxito sin repositorio o con repositorio vacío | Estado y desenlace `completed` persistidos, sin candidato ni revisión. Tarea pendiente. |
| HEAD sin cambios y HEAD nuevo | Se sigue exportando el HEAD observado y registrando su revisión. Se contrastó con la base para distinguir ambos casos. El campo de candidato por sí solo no demuestra autoría ni cambio. |
| Salida 7 con y sin efecto previo | Ambos procesos fallan. Solo el diario independiente del segundo contiene el efecto. La tarea permanece pendiente. |
| Error independiente de inspección | Un `OSError` inyectado en `_diff` con proceso exitoso y HEAD válido se propaga y no genera revisión. |

**Límite contractual.** La ruta existente trata una salida no nula de `rev-parse` como HEAD indisponible y una de `git show` como diff vacío. No clasifica todas las causas Git. Una excepción de inspección previa a `complete` aún puede dejar el intento sin cierre. Separar durablemente estado del proceso, diagnóstico de inspección y procedencia de un candidato requiere otra decisión. No se modificaron esas reglas ni se dedujo confirmación empresarial de la salida del comando.

## Comparación posterior

| Medida | 12 reclasificado | 13 |
|---|---:|---:|
| Observaciones válidas | 111 | 111 |
| Controles negativos explícitos detectados | 9/9 | 9/9 |
| Filas E3 ordinarias con desenlace local esperado | 6/33 | 33/33 |
| Finalizaciones con `TypeError` y estado `started`, incluidos controles | 39 | 0 |
| Filas E3 ordinarias con efectos duplicados | 15/33 | 15/33 |
| Intenciones ordinarias de E3 | 39 | 39 |
| Efectos observados sobre esas intenciones | 60 | 60 |
| Efectos excedentes por encima de uno por intención | 21 | 21 |
| Salida del evaluador | 1 | 1 |

En 81 filas no cambió ningún campo. Las otras 30 pertenecen a E3 y solo cambian `first` o `retry` junto con `source`. La diferencia entre 30 filas y 39 finalizaciones se explica por los tres intentos de reenvío por repetición en `many` y los dos procesos por repetición en `simultaneous`. En `normal`, `unborn`, `never` y `within` el progreso pasa de inconcluso a parcial. En `lost`, `pending`, `restored`, `many` y `expired` persiste la duplicación. La ventana sintética de deduplicación en `within` protege solo dentro de su vigencia.

### Recuento independiente de efectos excedentes

Se reconstruyó el conjunto esperado desde el [montaje de E3](../../../experiments/architecture/test_arch_reconciliation.py) y se leyó directamente `obs.effects` de cada JSON, sin usar las calificaciones. Se excluyeron las tres repeticiones del control negativo `simultaneous`. Cada intención se cuenta dentro de su caso y repetición. Los identificadores T1 de dos laboratorios distintos representan intenciones distintas.

| Grupo por tanda | Observaciones | Intenciones | Efectos | Excedentes |
|---|---:|---:|---:|---:|
| `many`, tres intenciones por repetición | 3 | 9 | 18 | 9 |
| `lost`, `pending`, `restored`, `expired` | 12 | 12 | 24 | 12 |
| `normal`, `unborn`, `never`, `same_key`, `unknown`, `within` | 18 | 18 | 18 | 0 |
| Total ordinario | 33 | 39 | 60 | 21 |

Para cada intención esperada se sumó `max(efectos observados − 1, 0)`. Se comprobaron por separado ausencias e identificadores ajenos, ambos cero en las dos tandas. Por eso la resta global 60 − 39 coincide aquí con el cálculo por intención. En otras tandas una omisión podría ocultar un duplicado. Las 15 filas afectadas miden frecuencia y los 21 efectos excedentes miden magnitud. Los valores corresponden a escenarios inducidos, sin extrapolación a producción.

**Verificación.** Siete regresiones superadas tras la corrección. La suite ordinaria completa, que ya incluye esas siete, terminó con 1.562 aprobadas, una omitida y dos advertencias de obsolescencia de websockets en 311,05 segundos. El resumen de pytest no especificó el motivo de la omisión. Las 21 pruebas del evaluador se ejecutaron aparte. Se verificaron las huellas de los guiones, los enlaces locales y las 333 clasificaciones de la comparación contra sus respectivas salidas.

### Repetición local

Desde la raíz, con el entorno instalado, usar el prefijo de entorno de `meta.run` de 13 para cada guion de caracterización en el orden indicado. Para pytest se omitió `AGENT_BUS_ALLOW_UNSIGNED`. El evaluador queda fuera de la colección ordinaria. Su salida 1 indica garantías pendientes y 2 identifica montaje inválido.

```sh
python -m pytest -p no:cacheprovider -q experiments/architecture/test_acceptance.py
python -m pytest -p no:cacheprovider -q tests/unit/test_external_wait.py
python -m pytest -p no:cacheprovider -q
python experiments/architecture/acceptance.py docs/research/consolidacion/12-evidencia.json
python experiments/architecture/acceptance.py docs/research/consolidacion/13-evidencia.json
```

## Propuesta para discutir · Identidad lógica e idempotencia

1. **Identidad.** Una intención identifica una operación dentro de un proyecto, clase y destino. Una retransmisión conserva la identidad aunque cambien transporte, intento o sesión. Otra decisión deliberada, incluso idéntica, puede tener identidad nueva. La sesión acredita al actor y condiciona el acceso. Una clave conocida no concede permisos.
2. **Correspondencia.** Vincular a la intención el objeto, candidato y revisión esperada, parámetros relevantes, autoridad y procedencia. Si la misma identidad llega con contenido incompatible, señalar conflicto. Si ya existe un resultado, comprobar el acceso vigente antes de mostrarlo. Diferenciar devolver la constancia histórica de volver a autorizar o aplicar.
3. **Incertidumbre.** Ante pérdida de respuesta, restauración o vencimiento de la ventana del destino, buscar una confirmación autorizada e independiente. Una consulta vacía puede coexistir con una operación en curso. Si el reenvío puede duplicar el efecto, suspenderlo hasta conciliación o decisión competente. Una compensación requiere propósito, identidad y autorización propios.
4. **Prueba decisiva pendiente.** Contrastar reenvío simultáneo y tras renovar sesión, nueva decisión idéntica, clave con contenido divergente, revocación, cambio de SHA y respuesta perdida después del efecto. Verificar tanto el registro de decisión como el diario del destino y la correspondencia por intento. No prometer ejecución única si el destino carece de medios para imponerla.

**Decisiones del operador.** Acordar qué operaciones sobreviven a la sesión y en qué ámbito, quién puede consultar o conciliar al sustituir al participante, cuánto tiempo debe sobrevivir la identidad a una restauración y qué hacer al expirar la prueba del destino. Quedan abiertos el contrato de inspección Git y la instrumentación adicional. No se implementó esta propuesta ni se ampliaron los apartados 3 a 6.
