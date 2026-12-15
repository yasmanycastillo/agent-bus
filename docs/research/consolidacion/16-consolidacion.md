# 16 · Consolidación de E4 exclusivo

ADR-004 permanece Proposed. La línea base fue `7796eaf` con los diez archivos del informe 15 pendientes. El parche completo se verificó en sentido inverso contra ese árbol y se archivó fuera del directorio temporal como `~/.local/share/agent-bus/patches/E4-7796eaf-e605c5c5.patch`. SHA-256 `e605c5c54d428932a6c4b4c99bb7fb7972fd904cd4104cafd5ea9435781ef9ef`. El primer commit conserva esa entrega y permite regenerarla desde Git.

## Revisión y pruebas

| Hallazgo | Antes | Después |
|---|---|---|
| El titular podía aceptar el trabajo propio ya aprobado por otro | HTTP 200 en done | La tarea inscrita exige administrador o coordinador. Se mantiene el veto SQL sin aprobación vigente. |
| Cambiar al revisor levantaba la espera de corrección | in_progress | Reasignación administrativa conserva el estado. Sólo la entrega posterior levanta la espera del rechazo. |
| El observador confiaba en el identificador de aviso del propio recibo | Un recibo manipulado con identificador nulo pasaba | Contrasta veredicto, entrega, productor, obligaciones, mensajes por revisión y auditoría ordenada. No es un testigo independiente del disco. |

Los tres fallos se reprodujeron juntos y las tres regresiones pasaron tras la corrección. Ejecutar `uv run pytest -q tests/integration/test_e4.py`. El control negativo altera únicamente una copia sintética. El administrador sigue siendo autoridad de asignación, la sesión se comprueba dentro del escritor y la consulta no otorga permiso para emitir. El perfil requiere autenticación y operadores locales de confianza. No usar con el modo de desarrollo sin firma.

El límite de decisión incluye el dictamen, la resolución, los cambios de tareas, el depósito y la auditoría. El recordatorio de retención es importante. El mantenimiento heredado puede purgar mensajes archivados y el perfil trata su ausencia como incertidumbre. No demuestra lectura ni debe repetir el aviso. La DDL exclusiva ahora agrupa sus objetos e índice de candidatos en una transacción explícita. Las migraciones generales mantienen sus snapshots y requieren exclusión operativa de otros escritores al actualizar. Las rutas antiguas siguen fuera del perfil salvo los vetos del informe 15. No usar versiones mezcladas.

El escritor dedicado reintenta BUSY/LOCKED con conexión nueva, espera de 10 ms y presupuesto de cinco segundos. Al agotarlo el hub devuelve 503 y Retry-After para esos códigos. No hay reintento ciego de otros errores. La latencia total puede incluir cola del ejecutor y autenticación. El índice parcial evita buscar el último intento entre todos los intentos de la base.

## Tipado

El inventario histórico admite 814 errores. El análisis sobre una extracción limpia de `7796eaf` encontró 813, igual que la entrega 15. Tras tipar la transacción genérica, el envío interno y el cliente quedan 765. Se eliminaron supresiones obsoletas sin modificar el inventario. El módulo nuevo de producto pasa `uv run mypy --strict --follow-imports=silent --ignore-missing-imports src/agent_bus/core/exclusive.py` sin supresiones. El control global se limita a src/agent_bus. Las pruebas conservan el estilo de fixtures del repositorio.

Resultado local de la consolidación con ocho procesos de pytest, 1.579 pruebas aprobadas, una omitida y 16 avisos de deprecación. Las 17 de E4 pasaron también por separado. Ruff y el control de deuda pasaron.
