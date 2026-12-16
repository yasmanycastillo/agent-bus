# Inventario Odoo 18 · devolución por nombre normalizado

16 de diciembre de 2026, Santo Domingo. El operador autorizó una devolución sobre la [primera entrega](odoo-salida.md) conservando presupuesto y plazo. Se usó el recorrido ordinario de corrección. La entrega privada `345a17708d03a92451025825e6a3695c931567ed` desciende directamente de `4ddbe887e5f1fcf28674049972ddee7cdc4a93a3`. Claude aprobó. La decisión humana está pendiente. Se recomienda no aceptar aún por el hallazgo posterior.

## Comprobación independiente

Antes del despacho se añadió un XLSX con código A y nombre de B con doble espacio al verificador de Agent Bus (ab369e0). Se exige ausencia de líneas, advertencia y detalle con fila, código y nombre. El registro antiguo de éxito por sí solo ya no basta. Con 4ddbe88 pasaron 54 casos en instalación y 54 en actualización, pero la prueba nueva detectó las 17 unidades asignadas a A. El expediente original y su dictamen permanecen intactos.

La devolución mantuvo los dos archivos autorizados. Claude amplió la consulta de nombres activos con comodines entre caracteres y conservó el filtro de igualdad normalizada en Python. Añadió una prueba al final del archivo original. Incremento neto de 417 bytes. En el árbol `8da633d84c64b3a7e58f36c2044611c5951a2111` pasaron 55 casos al instalar y 55 al actualizar. Al restaurar las pruebas originales pasaron 52 en cada fase. Excel y Ruff pasaron en ambos recorridos. Se revalidaron revisión, verificación, base y alcance sin decidir. El destino continúa limpio en bfa6455. Sin integración ni publicación.

## Consumo conciliado

| Claude Opus 5.5 | Entrada | Salida | Creación de caché | Lectura de caché | Total | Segundos | USD estimados |
|---|---:|---:|---:|---:|---:|---:|---:|
| Corrección | 2 | 2.659 | 23.109 | 2.414 | 28.184 | 26,09 | 0,2385428 |
| Revisión | 2 | 2.579 | 25.942 | 2.414 | 30.937 | 26,29 | 0,2596068 |

La devolución consumió 59.121 de los 62.633 tokens disponibles. Acumulado de 116.488 sobre 120.000 y 0,9967392 USD estimados por el cliente. Restan 3.512 tokens aritméticos. Las dos entregas se agotaron. Duración de la devolución 185,93 s, ejecución acumulada 390,50 s, tiempo transcurrido desde el despacho original 667,27 s con el intervalo entre entregas. Sin reiniciar el reloj ni ampliar el presupuesto.

## Control posterior en otra base efímera

Se usó el commit corregido, productos ficticios únicos A y B y un ajuste por archivo. Se inspeccionaron líneas y mensajes del asistente real. El código fue CODEC-A en todos los archivos.

| Nombre de Excel | Resultado |
|---|---|
| A exacto o con doble espacio | 17 unidades a A |
| B exacto, doble espacio o sin espacios | Sin líneas y advertencia |
| Dos comillas simples en lugar de comilla doble en B | Sin líneas y advertencia |
| `Prueba D'Art`, nombre literal de B | Sin líneas y advertencia |
| `Prueba D’Art`, apóstrofo tipográfico en el mismo nombre | 17 unidades a A y mensaje de éxito |

El normalizador equipara ambos apóstrofos pero la búsqueda previa puede omitir B. Este último hallazgo queda fuera del dictamen ya registrado. No se validó el ajuste. Se hizo rollback y se detuvo el clúster. Dos consultas directas al método de búsqueda también resolvieron B con doble espacio sin código o con código desconocido. La consulta se comparte entre estas rutas. Falta medir el coste de los comodines en catálogos grandes. La siguiente corrección debería comprobar la equivalencia entre la búsqueda y el normalizador, incluidas ambigüedades, y cubrir el apóstrofo con un XLSX independiente.

Evidencia privada en la carpeta personal `devolucion-inventario.IS1dJcwT`. SHA-256 del manifiesto de ocho artefactos verificados `a2f33247343f482fc71aa5ceff234d08aff7c678292ee94f119f99ee0d27a0bc`.
