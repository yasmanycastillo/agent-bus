---
name: odoo-module-development
description: "Cuando debas crear o extender un addon de Odoo, implementa el alcance mínimo compatible con la versión y los datos existentes."
---

# odoo-module-development

## Cuándo usarla

Cuando debas crear o extender un addon de Odoo, implementa el alcance mínimo compatible con la versión y los datos existentes.

## Rol y contexto mínimo

Productor y revisor. Usa manifiesto, modelos, dependencias, permisos, vistas y contrato funcional.

## Procedimiento

1. Verifica si conviene extender un módulo autorizado o añadir uno. Reutiliza modelos y catálogos existentes cuando representen la misma identidad. Un nombre coincidente no basta para fusionar registros.
2. Comprueba imports, dependencias, orden de carga de seguridad, datos, vistas e informes. Conserva identificadores estables y demuestra que actualizar dos veces no duplica datos ni modifica registros ajenos.
3. Diseña campos y restricciones que respeten valores vacíos, datos históricos, compañía y permisos reales. Aplica las invariantes de escritura en servidor, contempla operaciones por lote y evita elevar permisos de forma general.
4. Comprueba dependencias de campos calculados, invalidación tras cambios relacionados y coste de consultas. Contrasta la política solicitada con los permisos efectivos de cada rol, incluidos permisos heredados.
5. Valida instalación limpia, actualización y compatibilidad con datos previos. Explica cualquier necesidad de migración antes de ampliar el alcance.

## Entrega y límites

Entrega cambios por archivo, efectos de datos, controles de acceso, pruebas y límites. Si aparecen cambios de esquema o permisos fuera del mandato, solicita decisión.
