# Inventario · búsqueda y normalización de nombres

16 de diciembre de 2026. [Entrega 345a177](odoo-devolucion.md) pendiente de decisión. Investigación local sobre el SHA privado 345a17708d03a92451025825e6a3695c931567ed, sin delegación ni inferencia de participantes. No se editaron el módulo ni el expediente. Las pruebas usaron el ORM de Odoo 18, datos ficticios, PostgreSQL efímero sin red y un usuario administrador. El índice se ensayó en memoria y se descartó al terminar.

## Causa y criterio de corrección

En el asistente, ambos modos de importación pasan por `_parse_sheet` y `_find_product`. Definamos N como la función existente `_normalize_loose`. Para un nombre no vacío, la búsqueda debe devolver **todos y solo** los productos visibles en el conjunto pertinente para los que N(nombre de producto) = N(nombre de fila). La unicidad se determina después de formar ese conjunto. Una búsqueda previa solo es válida si conserva todas esas coincidencias.

La rama activa busca variantes de comillas con comodines entre caracteres y luego filtra en Python. La rama archivada busca variantes literales. El filtro descarta falsos positivos pero nunca recupera un ID omitido. Las equivalencias de apóstrofos y mayúsculas Unicode no se reproducen en esas consultas. Hay además una ruta rápida de código y nombre literales antes del desempate de códigos compartidos. Se debe verificar que no convierta en único un resultado ambiguo según N. La normalización actual no elimina acentos. No ampliar equivalencias de negocio en este incremento.

## Alternativas y recomendación

1. Añadir sustituciones o comodines SQL para cada fallo mantiene dos definiciones de igualdad y multiplica las combinaciones. Descartado.
2. **Construir bajo demanda una tabla local por importación** con el ORM, en páginas ordenadas por ID, guardando N(nombre) → todos los IDs. Es la opción propuesta. Reutilizar la tabla entre filas y hojas del mismo contexto. Evitar construirla cuando el código basta. No usar sudo ni compartir entre transacciones, idiomas, compañías o usuarios. No incluir archivados en la decisión sobre activos. Una vez reactivado un producto o su plantilla, invalidar las tablas afectadas antes de la siguiente fila. La paginación limita cada lectura, pero la memoria total sigue creciendo con el catálogo.
3. Un campo persistente con índice permitiría consultas puntuales. Exige resolver traducciones, recomputación ante cambios y permisos, migración y mantenimiento. Reservarlo para cuando el catálogo y las mediciones lo justifiquen.

Separar la búsqueda de la decisión. Conservar las reglas documentadas de código único, código compartido, solo nombre, código desconocido y ambigüedad. Si A y B son identificaciones únicas incompatibles, bloquear y explicar fila, código y nombre. Sin código y con varios IDs equivalentes, no elegir el primero. Para archivados, una búsqueda más amplia puede reactivar productos antes ignorados. No autorizar nuevas reactivaciones implícitas por ampliar la equivalencia. Conservar la regla de autorización anterior y derivar los casos nuevos a revisión. No cambiar la política de ambigüedad con código único sin decisión explícita.

## Ensayo de diagnóstico

Se compararon el método original y una copia en memoria donde solo se reemplazó la función local de búsqueda por nombre activo. La variante usó `search_read` de ID y nombre, páginas de 500 y la misma N para ambas entradas. La tabla se reconstruyó en cada repetición. El resto del método, incluido el registro de mensajes, siguió en ejecución. Se midieron consultas por nombre sin código, con caché ORM invalidada, original primero y variante después. Medianas de tres repeticiones. Son tiempos del método, sin carga completa de Excel ni concurrencia.

En ocho pares equivalentes, cinco no bloquearon el conflicto en la versión original. Fallaron el apóstrofo recto frente al tipográfico en ambas direcciones, el acento grave, Straße frente a STRASSE y las comillas simples dobles mezcladas con comillas dobles. Pasaron el doble espacio, las comillas dobles simples en un solo lugar y los comodines literales. Un noveno control mantuvo distintos árido y arido. La variante coincidió con N en los nueve casos. Dos productos llamados `Clave D'Art` y `Clave D’Art` se resolvían como únicos por separado. La variante detectó dos IDs y rechazó elegir sin código.

| Activos | Consultas por nombre | Actual, ms | Tabla, ms | Consultas SQL actual → tabla |
|---:|---:|---:|---:|---:|
| 112 | 1 | 2,40 | 4,01 | 4 → 4 |
| 112 | 10 | 19,74 | 13,03 | 40 → 22 |
| 112 | 100 | 199,97 | 116,53 | 400 → 202 |
| 1.012 | 1 | 2,71 | 20,67 | 4 → 8 |
| 1.012 | 10 | 22,73 | 29,35 | 40 → 26 |
| 1.012 | 100 | 253,96 | 142,72 | 400 → 206 |

Se comprobó que la tabla anterior a una reactivación omitía el producto y que reconstruirla recuperaba su ID. Una primera prueba de reactivación usó por error un código ya asignado. Se repitió con código único y se conservan ambas ejecuciones. El resultado final terminó en rollback y cierre del clúster. Los diagnósticos de presentación RST persistieron. Evidencia privada en la carpeta personal `diagnostico-nombres.7PH3cM0s`. SHA-256 de final.sh `0ca5051cc79dcf58eb297679fd9c8e505e427d8ea1465d42612a3a31eae9698a` y de final.txt `3d402594a82611b21d68d17fd9f161724d18aeff16579849bd66a471ed266f67`.

## Incremento propuesto, sin autorización de ejecución

1. Fijar los casos independientes antes de delegar. Usar como referencia una búsqueda exhaustiva en catálogos pequeños y comparar conjuntos completos de IDs. Incluir equivalencias en ambos sentidos, colisiones, comodines, nombres no equivalentes, códigos compartidos, permisos, idiomas y dos compañías. Probar XLSX real con filas válidas y conflictivas en ambas modalidades y reactivación entre filas. Repetir instalación y actualización, pruebas originales y añadidas, Ruff y revisión del SHA. Medir consultas, memoria y duración con 10.000 productos antes de generalizar.
2. Abrir un expediente sucesor explícitamente vinculado en una copia desechable desde 345a177. Conservar sin decidir el expediente anterior y verificar también contra la base original bfa6455. Hoy el lanzador impide un segundo ticket pendiente en la misma copia y el perfil fija la base original. Incorporar la continuidad de forma explícita, preservando esas protecciones. Los dos archivos ocupan 58.381 de 60.000 bytes. Antes del envío, acotar el contexto a las funciones y pruebas pertinentes para que quepan cambios y revisión. No truncar diffs ni omitir reglas.
3. Propuesta de **80.000 tokens nominales nuevos** para un productor y un revisor Claude, dos llamadas en total, una entrega y 30 minutos. Las dos rondas anteriores costaron 57.367 y 59.121 tokens y unos 0,50 USD estimados por ronda. El margen sobre la mayor es de 20.879 tokens (35 %). Referencia proporcional a igual mezcla de caché y salida, unos 0,68 USD para 80.000 tokens. No es una tarifa ni factura. No reutilizar los 3.512 anteriores. Preservar los 20.000 preventivos para revisión. El cliente informa consumo al retorno y puede exceder el saldo. Si se necesita un tope estricto, no iniciar sin un mecanismo que lo garantice.
4. El producto actual fija 120.000 y admite dos entregas. Antes de consumir, incorporar y probar sin modelos el límite específico de este sucesor, el rechazo de una segunda entrega y la preservación del ticket previo. Si queda bloqueado o el revisor pide cambios, conservar evidencia y detenerse. Sin aceptación automática, publicación ni cambios de infraestructura.
