# Primer ticket Odoo propuesto y continuidad del coordinador

Preparación del 15 de diciembre de 2026. Pendiente de elegir conjuntamente repositorio, regla y alcance. No se lanzó el ticket. El permiso y el saldo del ticket YAML no se trasladan a este caso.

## Evitar asignar un conteo al producto equivocado

En el repositorio `sync_inventory_adjustment`, rama 18.0, base `bfa6455b17f7ae3571f3d4364f9a3adc524ae7f0`, el README del módulo homónimo exige que código y nombre correspondan al mismo producto. En `tests/test_inventory_import_match.py` se admite un código único con nombre distinto y advertencia. El ejemplo no demuestra que ese nombre identifique otro producto existente. Falta reproducirlo mediante el ORM.

Propuesta para decidir con el operador. Crear dos productos activos ficticios A y B. Importar una fila con el código único de A, el nombre inequívoco de B y un conteo conocido. Recomiendo bloquear la fila, explicar el conflicto y comprobar que ninguno recibió el conteo. Como controles, importar A con código y nombre de A, aceptar sus diferencias de formato ya cubiertas y mantener las pruebas originales. Dejar fuera códigos desconocidos, reactivación, marcas, valoración y cambios de política para nombres sin correspondencia. Si ya se bloquea, informar del resultado antes de pedir una corrección. Si se elige dar prioridad al código, revisar el contrato documental y la advertencia.

## Comprobado en preparación

- El comando `preparar-odoo` en la rama de trabajo encontró tres módulos en Git. El elegido provisionalmente tiene versión 18.0.1.5.0 y cinco archivos de prueba. Se inspeccionan literales del manifiesto y nombres de archivos en HEAD. Contar archivos no confirma descubrimiento ni ejecución de tests.
- Odoo Community 18.0 en `4261775dbea1789feb0b57b7505b40a3852733ad`, Python 3.12.4 y PostgreSQL 16.3. Con Bubblewrap, sin red, HOME vacío, almacenamiento temporal y código de Community en lectura, se creó un clúster con autenticación peer, sin escucha TCP y con socket privado 0700. Sin configuración del operador, HTTP, cron ni datos demo. Base efímera `codec_preparacion`.
- Se instalaron stock_account, mail y barcodes con sus dependencias, 50 módulos en total. Se confirmó la ausencia del módulo candidato. Se creó un producto ficticio mediante el ORM y se enviaron los cambios a PostgreSQL dentro de la transacción, se hizo rollback y se comprobó su ausencia tras invalidar la caché. PostgreSQL se detuvo y desaparecieron socket y archivo PID. Hubo diagnósticos de formato RST de docutils sin atribución confirmada. No impidieron la comprobación.
- Antes de delegar, congelar la base y revisar localmente manifiesto, modelos, asistentes, vistas y pruebas. Montar únicamente el módulo autorizado en un clon aislado. Comparar instalación limpia y actualización desde la base, pruebas originales y casos independientes en bases nuevas. Conservar versiones, árboles, recuentos, errores y resultado de cada fase. El verificador ordinario de pytest todavía no ejecuta estas comprobaciones Odoo. No presentar el ticket como verificado si falta alguna. Sin cambios en el repositorio original ni publicación.

## Instrumentación de la salida del coordinador

Complementa el [protocolo de recuperación](retrospectiva-ticket-yaml.md). Preparar un cliente A dedicado cuyo proceso pueda terminar realmente. Identificar el proceso propietario de esa sesión, registrar de forma privada su relación con el lanzamiento y el proyecto, y distinguirlo del lanzador breve y del supervisor. Si la aplicación comparte proceso entre chats o no permite identificar la sesión, usar un cliente dedicado o declarar la prueba inconclusa. No cerrar la aplicación compartida.

Antes del despacho, desde una terminal independiente en Linux, el responsable de la prueba fija PID_A al PID comprobado. El siguiente observador solo espera la salida. Se ensayó con un proceso sleep de un segundo. No consulta Agent Bus ni controla procesos.

```bash
umask 077
evidencia=$(mktemp -d "$HOME/salida-coordinador.XXXXXXXX") || exit 1
python3 - "${PID_A:?Falta identificar el cliente dedicado}" "$evidencia/salida.jsonl" <<'PY'
import json, os, select, sys, time

pid = int(sys.argv[1])
fd = os.pidfd_open(pid)
poller = select.poll()
poller.register(fd, select.POLLIN)
with open(sys.argv[2], "x", encoding="utf-8") as log:
    def record(event):
        row = dict(event=event, pid=pid, utc_ns=time.time_ns(),
                   monotonic_ns=time.monotonic_ns())
        print(json.dumps(row), file=log, flush=True)
        os.fsync(log.fileno())
        print(event, flush=True)

    if poller.poll(0):
        sys.exit("Cliente ya terminado")
    record("observando")
    events = poller.poll(35 * 60 * 1000)
    if not events or not events[0][1] & select.POLLIN:
        record("inconcluso")
        sys.exit(1)
    record("salida_observada")
PY
```

Esperar «observando». Tras autorización específica, A despacha una vez y termina al recibir el comprobante. Conservar dicho comprobante y el vínculo de A con el lanzador. El descriptor evita confundir una reutilización posterior del PID. La hora de observación es una cota superior de la salida. Un PID equivocado, reloj discontinuo, evidencia incompleta o cierre tardío impiden concluir.

Sin consultas intermedias, registrar por separado si el operador vio el aviso. Luego B, sin conversación previa y en la misma copia, ejecuta `agent-bus ticket`, `agent-bus ticket cambios` y `agent-bus ticket detalle`. Contrastar el expediente con el registro externo. Exigir despacho durante la observación, supervisor en sesión separada, inicio de revisión y fin de verificación posteriores a la salida observada, sin duplicados ni reintentos humanos. Comparar tiempos UTC en las mismas unidades. Registrar consumo y tiempo de recuperación, estado del destino y decisión pendiente. Separar solicitud de aviso y recepción visible. Si se pierde el supervisor, conservar el bloqueo y no repetir inferencia. La recuperación del expediente no demuestra reanudación de una llamada interrumpida. Solo el operador acepta.

## Control posterior

Se eligió el caso propuesto y se reprodujo la imputación incorrecta con XLSX. Se añadió un perfil local de verificación para esta base. Véanse [la línea base, los controles y las limitaciones](odoo-inventario.md). La prueba de desaparición sigue sin ejecutar.
