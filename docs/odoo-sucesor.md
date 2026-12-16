# Inventario · sucesor preparado, sin inferencia

16 de diciembre de 2026. El operador autorizó preparar el expediente y las pruebas. La ejecución requiere una decisión posterior. [Diagnóstico del problema](odoo-nombres.md) y [entrega pendiente](odoo-devolucion.md).

## Separación del encargo

Desde el repositorio original se ejecutó `agent-bus ticket preparar-sucesor` con la CLI de la rama de trabajo. Repetir la preparación devuelve la ruta existente. El expediente anterior sigue pendiente. Su archivo de estado conserva la huella anterior al ensayo. No se acepta, rechaza, publica ni modifica la entrega. La copia desechable sin remoto parte de `345a17708d03a92451025825e6a3695c931567ed`. Conserva la base histórica `bfa6455b17f7ae3571f3d4364f9a3adc524ae7f0` para actualizar desde la versión original.

En la copia se puede consultar `agent-bus ticket` y `agent-bus ticket detalle`. El reloj comienza solo al despachar. El inicio es una acción distinta que requiere autorización explícita. Se comprueban el expediente previo, revisiones, limpieza, alcance, modelo y perfil. El perfil es local y específico de estas revisiones. No habilita sucesores generales ni transfiere los 3.512 tokens anteriores.

- Saldo inicial de 80.000 tokens nominales. Productor y revisor Claude, dos invocaciones como máximo y una entrega, 30 minutos nominales. Si el productor deja menos de 20.000, se bloquea la revisión. Se registran los excesos antes de procesar la respuesta. Una llamada puede sobrepasar el saldo. No hay reintento automático ni devolución adicional.
- Solo el asistente y su archivo de pruebas. Contexto inicial reducido de 58.381 a 49.796 bytes antes de serializar, omitiendo la generación de plantillas. El revisor conserva el diff íntegro. Las reglas se conservan. Un exceso de contexto bloquea la operación. Las pruebas independientes se ejecutan en Odoo y su código no se incluye en el encargo.
- Si hay aprobación, exigir Git, revisión vigente, Ruff, instalación, actualización, pruebas originales y controles independientes. La aceptación sigue siendo humana.

## Controles previos

Se empleó Odoo 18 en un clúster efímero sin red, con datos ficticios. El oráculo enumera productos visibles mediante ORM y calcula la clave independientemente del candidato. Contrasta los IDs y la ambigüedad esperados con las decisiones observables del asistente. No requiere que el módulo implemente una estructura de datos concreta.

Se ejercitan variantes de apóstrofos en ambos sentidos, acento grave, mayúsculas Unicode, comillas mezcladas, espacios, comodines literales y distinción de acentos. Se comprueban códigos ausentes, desconocidos y compartidos, colisiones, productos archivados, dos compañías, un usuario de inventario restringido y nombres inglés/español. En ajustes único y múltiple se usa un XLSX mixto con una línea válida, una conflictiva, una reactivación por código y otro conflicto tras reactivar. Se exigen las líneas y los mensajes correspondientes. La comprobación no cubre todas las políticas de acceso ni todos los idiomas.

Como control del instrumento se sustituyeron únicamente en un ensayo efímero las entradas equivalentes por sus formas literales y los duplicados por dos nombres idénticos. Pasó el escenario de control. No se aplicó una solución al módulo. Las pruebas simuladas de Agent Bus ejercitan aprobación, solicitud de cambios, bloqueo de una llamada adicional, prevención de reinicio, falta de saldo, exceso registrado y preservación del expediente anterior.

## Coste de la alternativa en memoria

Se amplió el experimento previo a 10.000 productos activos. Cada valor es la mediana de tres repeticiones del método por nombre, invalidando la caché ORM y reconstruyendo la tabla por serie. El orden fue siempre original y luego variante. La instalación y lectura de XLSX quedan fuera de los tiempos.

| Consultas | Actual, ms | Tabla temporal, ms | SQL actual → tabla |
|---:|---:|---:|---:|
| 1 | 8,60 | 282,77 | 4 → 43 |
| 10 | 73,90 | 291,94 | 40 → 61 |
| 100 | 730,05 | 453,01 | 400 → 241 |

Una construcción adicional con tracemalloc registró un pico de 20.972.665 bytes de asignaciones Python, incluida actividad del ORM. El máximo residente del proceso completo fue 244.092 KiB. No se puede atribuir ese máximo a la tabla. La carga inicial perjudica consultas escasas. Se recomienda construirla solo si resulta necesaria, evitar reconstruir por fila y verificar el rendimiento de la entrega futura antes de generalizar.

## Resultado sobre la base pendiente

En la ejecución integrada se superaron 55 casos en instalación y 55 en actualización, además de los 52 casos de bfa6455 restaurados sobre el código de 345a177 y Ruff. La verificación independiente rechazó el conjunto por las discrepancias conocidas. La salida de diagnóstico por separado mostró fallos de equivalencia, colisiones con código compartido y ambos modos de Excel. El expediente preparado sigue sin informes de participantes ni reloj iniciado. El guion de verificación integrado tiene SHA-256 `45f9873f1f695d3117a08525a0f7865614fd72254e5662977f675b161f18da1d`.

Evidencia local privada en la carpeta personal `sucesor-inventario.ucFToD72`. Incluye el resultado de la base, el control con nombres literales, el ensayo de 10.000 productos y la vista del expediente preparado.
