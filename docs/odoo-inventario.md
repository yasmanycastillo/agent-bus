# Inventario Odoo 18 · línea base y encargo

Control del 15 de diciembre de 2026 en Santo Domingo. El operador indicó proceder tras la propuesta de bloquear conflictos inequívocos. Se interpretó como selección del módulo y regla. Continúa la pausa de inferencia. No se ha delegado, aprobado ni aplicado ninguna corrección.

## Defecto reproducido

En una base sin datos de clientes se crearon dos productos almacenables activos con códigos únicos y nombres diferentes. El asistente real recibió un libro XLSX en modo de ajuste único, una fila de datos y conteo físico 17. Cada control se ejecutó con un ajuste nuevo. Se inspeccionaron las líneas del ajuste antes de hacer rollback.

| Código | Nombre | Resultado observado | Requisito |
|---|---|---|---|
| CODEC-A | Prueba Codec A | A recibió 17 | Mantener |
| CODEC-A | Prueba  Codec A (doble espacio) | A recibió 17 | Mantener |
| CODEC-A | Prueba Codec B | A recibió 17 y el ajuste informó éxito | Ninguna línea y explicación del conflicto |

Esto demuestra imputación incorrecta en el ajuste. No se validó el ajuste ni se modificaron existencias reales. El asistente da preferencia al código único tras fallar la coincidencia conjunta. La advertencia de esta rama queda en el registro técnico. El caso existente de nombre distinto sin otro producto identificable debe seguir funcionando. Quedan fuera las reglas de archivados, códigos ausentes, marcas y valoración.

## Línea base verificable

- Repositorio de inventario en 18.0, `bfa6455b17f7ae3571f3d4364f9a3adc524ae7f0`. Odoo Community `4261775dbea1789feb0b57b7505b40a3852733ad`. Python 3.12.4, PostgreSQL 16.3, pandas 2.2.3, openpyxl 3.1.2. Sin red, HTTP, cron, demo ni conexiones a servicios empresariales.
- Inicialmente falló `TestInventoryDispatches.test_detect_excludes_internal_destination` al instalar y al actualizar. Había cero destinos internos alternativos de la compañía. La prueba busca uno y su auxiliar usa el cliente cuando la búsqueda queda vacía. Crear una segunda ubicación interna ficticia antes de instalar restituyó el escenario previsto. No se editaron ni omitieron pruebas.
- Se instalaron las dependencias y se duplicó la base de preparación con su filestore. Una copia instaló el módulo y la otra instaló el original antes de actualizar. Cada una pasó los mismos 52 casos. En la segunda, el control independiente del Excel devolvió `AssertionError: Conflicting row imported`. El adaptador devolvió `insufficient`, código 1. PostgreSQL se detuvo. La salida combinada tuvo SHA-256 `bf7e84fc35daa3a0dfd57f2260618146cab85466e2eba2a1a826f18f83e4d39e`. Es una huella de esa ejecución con marcas temporales. Se conserva este resumen, no el registro bruto del entorno efímero. Persistieron diagnósticos RST de docutils.
- El control del Excel se ejecuta en un proceso nuevo sobre la base actualizada. Exige los dos casos válidos, ninguna línea en el conflicto, aviso y detalle con fila, código y nombre. El mínimo de 52 es el recuento observado. No demuestra por sí solo identidad de las pruebas ni resistencia frente a código malicioso. Se confía en las instalaciones locales de Community y del entorno Python. El perfil está limitado a esta base y este equipo.

## Preparación del recorrido ordinario

Desde el repositorio elegido, con el ejecutable de la rama de trabajo, esta vista previa no llama a ningún modelo.

```bash
agent-bus resolver --inventario18 --plan 'Bloquea una fila cuando el código único y el nombre inequívoco identifican productos activos distintos. Explica el conflicto en el ajuste incluyendo fila, código y nombre. Conserva diferencias de formato y reglas preexistentes. Añade una prueba de regresión.'
```

El adaptador limita la edición al asistente y permite añadir pruebas al final del archivo original de coincidencias. Usa la misma verificación Odoo para la vista previa del revisor y la recomposición Git. En la verificación final, si cambian las pruebas, se vuelve a ejecutar con las originales. Cada ejecución usa un clúster efímero con límite de 240 s. La primera ejecución contra la base defectuosa comprobó el rechazo. Queda validar una entrega corregida, su revisión y el control de aceptación.

Antes de despachar se necesita autorización específica de envío a Anthropic de esos dos archivos, encargo, diff y resultados. Propuesta de Claude como productor y revisor, misma cuenta en sesiones separadas, 120.000 tokens nominales y 30 minutos. Una llamada puede exceder el saldo. Aplicar el [protocolo de salida del coordinador](preparacion-odoo.md) con un cliente dedicado, observación externa y recuperación desde otro cliente. La terminal del lanzador no acredita la desaparición del coordinador. Sin publicación.

## Ejecución posterior autorizada

[Salida del cliente, resultados y contraejemplo](odoo-salida.md). La entrega queda pendiente de decisión humana.
