# Inventario Odoo 18 · sucesor bloqueado

16 de diciembre de 2026. Se despachó una vez el [expediente preparado](odoo-sucesor.md) desde Agent Bus 05f1ff3, con autorización de una entrega, dos llamadas como máximo, 80.000 tokens nominales y 30 minutos. El productor Claude Code, modelo claude-opus-5-5, generó el único commit privado `5ffb9cb3d0395148efc8098fc500604bbc974a94`. Su padre es `345a17708d03a92451025825e6a3695c931567ed`, que sigue pendiente de aceptación. Se comprobó que su expediente permanece idéntico. Los dos repositorios de partida permanecen limpios. Sin integración, aceptación ni publicación del candidato.

## Ejecución registrada

El supervisor terminó en 267,51 s. La llamada de producción duró 234,78 s y declaró 2 tokens de entrada, 29.002 de salida, 19.521 de creación de caché y 2.414 de lectura. Total conciliado de 50.939 tokens y 0,7366988 USD de estimación del cliente. Saldo aritmético de 29.061. No se reutilizó el saldo previo.

El cambio afecta solo al asistente y su archivo de pruebas, conservando el contenido de las pruebas anteriores. Ruff pasó. El proceso de Odoo terminó con código 1. El resumen automático registra cero pruebas contabilizadas porque solo suma series completas sin errores. El preparador de la revisión encontró 60.850 bytes de archivos frente al límite de 60.000, incluso omitiendo las plantillas. La comprobación ocurrió antes de invocar al revisor y antes de evaluar el tope global del mensaje. No hubo segunda llamada, dictamen ni verificación Git final. El saldo superaba la reserva de revisión. Se agotó la única entrega permitida.

## Diagnóstico local posterior sin inferencia

- En una base efímera nueva, repitiendo la instalación con más detalle de registro, Odoo comunicó 67 pruebas, cero fallos de aserción y un error. La prueba nueva de invalidación tras reactivar, línea 284 de test_inventory_import_match.py, desempaqueta tres valores de _find_product, que devuelve dos. Las advertencias se pasan por argumento. La actualización y la suite histórica no se completaron en la corrida.
- Se ejecutó por separado el control independiente sobre el mismo SHA instalado sin lanzar la suite del candidato. Dos comprobaciones collision-SHARED fallaron. Con código compartido y nombres Clave D'Art y Clave D’Art, cada grafía literal elige un ID aunque ambos nombres tienen la misma clave normalizada. La ruta rápida en inventory_import_wizard.py, línea 1005, acepta la coincidencia literal antes de resolver la ambigüedad. El resto de los controles independientes no reportó errores, incluidos los XLSX mixtos. Este diagnóstico no sustituye una revisión.
- Próximo cambio recomendado antes de otra ejecución: comprobar todos los candidatos del código compartido con la misma normalización, corregir la prueba, conservar los errores de Odoo en el resumen y reservar espacio para la revisión antes de delegar. El candidato también amplía equivalencias mediante NFKC. Conviene revisar esa decisión de negocio. No se modificó la entrega ni se reintentó.

Evidencia privada en la carpeta personal `sucesor-real.egvjRzJj`. Huella SHA-256 del manifiesto de nueve artefactos comprobados `edc2dfb012365c37f4ec14e974f79a7ec80afc906c1ce6f78ed9c771122a4593`.
