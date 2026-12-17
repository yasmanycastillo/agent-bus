---
name: odoo-views-reports
description: "Cuando cambien formularios, XML, informes QWeb o análisis pivot, comprueba la vista efectiva y los resultados visibles."
---

# odoo-views-reports

## Cuándo usarla

Cuando cambien formularios, XML, informes QWeb o análisis pivot, comprueba la vista efectiva y los resultados visibles.

## Rol y contexto mínimo

Productor, revisor o verificador. Obtén versión, XML IDs reales, herencias activas, perfil de usuario y datos de contraste.

## Procedimiento

1. Localiza la vista o plantilla efectivamente usada. Comprueba en la base objetivo el punto de herencia, el XPath y la sintaxis admitida por esa versión. Revisa tanto instalación como actualización.
2. Comprueba visibilidad y edición con usuarios ordinarios. Contrasta el formulario con una escritura directa al servidor. Evita que una condición visual oculte un incumplimiento.
3. Para QWeb prueba un documento individual, uno consolidado y uno sin valor. Valida condiciones por tipo de operación, etiquetas y salidas no afectadas. Distingue HTML, PDF de previsualización y PDF final con activos reales.
4. Para pivot identifica el modelo analítico y la precisión de los datos. Contrasta el total sin agrupar con la suma de grupos, incluidos valores vacíos. Comprueba filtros, cantidades, importes y conteos contra los documentos originales. Vigila duplicaciones por uniones.
5. Conserva evidencia anonimizada y detalla qué comprobación fue visual y cuál automatizada.

## Entrega y límites

Entrega vistas afectadas, roles, pruebas y discrepancias. Si falta el formato real del cliente, marca esa validación pendiente.
