# 21 · Vigencia y coste de comprobar el testigo

Perfil opcional sin cambios de formato. Ejecutar `uv run python experiments/architecture/e4_cost.py` y `uv run pytest -q tests/integration/test_e4.py -k 'checkpoint or verification_barrier'`. [Datos](21-mediciones.jsonl) de una serie local sin suite concurrente. Se descartó una calibración con pytest concurrente. Medianas en microsegundos de 25 repeticiones por base, con los historiales sintéticos del informe 18.

| Resoluciones | BEGIN IMMEDIATE | Leer R | Huella | Reemplazo y fsync | Transacción | Hash incremental | Verificar |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 5.94 | 16.62 | 4.75 | 10573 | 10679 | 11.87 | 113 |
| 32 | 5.94 | 11.87 | 289 | 10426 | 10807 | 9.50 | 425 |
| 128 | 8.31 | 13.06 | 1253 | 10546 | 11830 | 9.50 | 1397 |

BEGIN incluye reserva sin competencia. Leer R mide una consulta SQL. La transacción de sonda contiene ambas, huella, lectura del archivo, reescritura del mismo requisito con sincronización de archivo y directorio y commit sin mutación SQL. Verificar mide por separado el recorrido protegido sin HTTP. No sumar columnas ni equiparar a la latencia de un dictamen. Para contención ver 18. En este host domina la persistencia del archivo. Añadir un recibo a un digest previo mide solo el hash, sin validar el prefijo, leer auditoría ni sincronizar. No descubre por sí mismo la corrupción retrospectiva que el escaneo detectó. No se activa. Antes de optimizar comparar con revisiones completas periódicas y repetir cortes, corrupción y restauración.

## Límites y actuación excepcional

* La prueba fuerza un requisito adelantado y detecta el commit ausente. Al reponer también el testigo anterior pasa la comprobación. Si ambos se pierden no hay reconstrucción. El formato no incluye G ni las sesiones, asignaciones o intentos sin decidir. Cambiar rol, revocar, cambiar titular o agregar handoff y revertir pasó en ambos sentidos. La consulta de G revalida el presente, pero el retroceso conjunto puede hacer reaparecer una vigencia antigua.
* La barrera de G cambia contenido protegido durante la preparación. HTTP 503, copia coherente retenida, hold y resume verificados, operación pendiente. No inventar un resultado. La pérdida de un aviso requerido, incluso por purga legítima de archivados, deja la huella incompleta como en 17. Se ensayó eliminación SQL, no el calendario de mantenimiento.
* Ante discrepancia, el custodio del host detiene todos los escritores del proyecto y aísla DB con WAL, testigo, informes, recibos y referencias Git. Registrar hora, responsables, versiones, hashes y discrepancias. Si la pareja aún concuerda usar hold antes de una restauración prevista. Si diverge conservar el bloqueo sin reescribirla. Comparar respaldos offline con check o resume si están retenidos, contrastar también autorizaciones, revocaciones y entregas posteriores con fuentes independientes. Solo el custodio con conformidad del coordinador documenta la copia válida, operaciones pendientes y nueva comprobación de G antes de abrir el hub. Sin respaldo coincidente ni prueba suficiente se mantiene suspendido. No reinscribir, saltar el testigo ni repetir decisiones para ocultar el incidente.

No se resuelve continuidad distribuida, manipulación de ambos almacenes ni recuperación automática. ADR-004 Proposed.
