# 17 · Contención experimental ante retroceso

ADR-004 Proposed · perfil optativo de un hub local, sin escritores ajenos. [Código](../../../src/agent_bus/core/continuity.py) y [observaciones nuevas](17-evidencia.json).

## Elección

Un recibo retenido por cliente permite contrastar una confirmación, pero puede perderse junto con el emisor. Un diario independiente permitiría reconstruir más información a cambio de sincronizar dos historiales. El aislamiento manual de restauraciones conocidas no descubre una copia silenciosamente antigua. Elegimos un punto de control independiente con una huella de los hechos E4 y suspensión explícita del proyecto. Su directorio debe quedar fuera del conjunto restaurado. En la prueba son directorios separados en el mismo host, sin redundancia frente a pérdida física.

La base conserva un emparejamiento aleatorio. El operador configura por separado la ubicación obligatoria. Con el escritor reservado se verifica la huella previa y se realizan los cambios SQL sin confirmar. El hub exige después la nueva huella mediante archivo temporal, sincronización, reemplazo atómico y sincronización del directorio. Sólo entonces confirma SQLite y puede responder. El archivo expresa un requisito, nunca una segunda confirmación. No hay dos autoridades de éxito. Una interrupción tras reemplazar el archivo pero antes del commit sacrifica disponibilidad. Se bloquea incluso si no hubo respuesta. El operador no puede rebajar el requisito con resume.

Se comprueban la pareja y el proyecto, cada resolución con contenido y recibo, auditoría del acto y aviso de corrección. La admisión HTTP toma una reserva de escritor para no interpretar un commit en curso como restauración. La escritura decisoria vuelve a verificar bajo su propia reserva. Con una copia antigua, emparejamiento ausente bajo configuración activa, testigo ilegible o hold, se responde 503 incluso en health. El modo ordinario sin emparejar conserva la brecha del informe 15.

## Operación y pruebas

Usar una base ya inicializada y vinculada al proyecto. Detener todos los procesos escritores antes de administrar. DB y W son rutas absolutas. El directorio privado de W debe existir y conservarse aparte. Sólo el operador del sistema operativo, con acceso a ambos almacenes, ejecuta estos comandos. Una sesión del hub restaurado no es suficiente.

```sh
uv run python -m agent_bus.core.continuity enroll "$DB" "$W"
export AGENT_BUS_E4_WITNESS="$W"
uv run python -m agent_bus.core.continuity check "$DB" "$W"
# Arrancar el hub con esa variable. Antes de una restauración conocida, detenerlo.
uv run python -m agent_bus.core.continuity hold "$DB" "$W"
# Contrastar la copia recuperada. Resume sólo levanta la suspensión si coincide.
uv run python -m agent_bus.core.continuity resume "$COPIA" "$W"
uv run python -m agent_bus.core.continuity check "$COPIA" "$W"
uv run pytest -qs tests/integration/test_e4.py -k checkpoint
```

No reinscribir para resolver un incidente. Mantener las copias aisladas, preservar el testigo y contrastar respaldos consistentes con la huella. Si falta el testigo, recuperar su última versión auténtica de custodia independiente. Si no existe copia concordante, permanecer suspendido. Tras verificar, reanudar sobre la copia correcta, conservando la configuración independiente.

| Capacidad | Observación |
|---|---|
| Detección | Copia anterior al rechazo, aviso ausente, testigo eliminado, JSON corrupto o configuración omitida con emparejamiento devolvieron 503. El fallo de consecuencia se inyectó en una copia. No hay instantánea SQLite legítima entre la resolución y el depósito de la misma transacción. |
| Contención | Fallaron la decisión incompatible y el cierre alternativo. El control sin protección del informe 15 admite otra resolución. |
| Corte de proceso | Antes de la auditoría, cero actos y arranque normal. Antes del commit, cero actos y suspensión. Tras el commit sin respuesta, un acto y aviso recuperables desde otra identidad autorizada. Se cortó Uvicorn en procesos desechables. |
| Pérdida del emisor | El verificador funciona sin archivo del cliente ni petición del revisor. Se retiró su sesión del cliente de prueba. No se destruyó el registro histórico de autoría. |
| Continuidad | Reinicio ordinario correcto. La copia antigua no levanta hold. La copia concordante reanuda mediante el operador y admite otra entrega. |
| Reconstrucción | No implementada. Una huella no restaura datos. El corte con requisito adelantado puede exigir investigación manual sin salida automática. |

Los tiempos miden reinicialización de Database, creación de la aplicación y sondeo en proceso, más consulta en el caso confirmado. No incluyen recuperación de respaldos. No se ha probado pérdida de energía ni manipulación maliciosa. No se detectan retrocesos simultáneos de ambos almacenes, una copia previa al emparejamiento junto con pérdida de configuración, ni cambios de datos fuera de la proyección, como sesiones, permisos, estado mutable de tareas o entregas posteriores aún sin decidir. La purga de avisos archivados puede causar suspensión conservadora. No activar en proyectos con purga automática. No cubre conexiones WebSocket, acceso directo a SQLite, operaciones externas ni reemplazos de archivo en caliente. El coste de recalcular el historial y reservar escritor en lecturas debe medirse antes de ampliar el perfil.
