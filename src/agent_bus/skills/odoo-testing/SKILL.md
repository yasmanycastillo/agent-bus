---
name: odoo-testing
description: "Al diseñar regresiones o verificar un módulo Odoo, demuestra qué condiciones se probaron y qué falló antes de corregir."
---

# odoo-testing

## Cuándo usarla

Al diseñar regresiones o verificar un módulo Odoo, demuestra qué condiciones se probaron y qué falló antes de corregir.

## Rol y contexto mínimo

Productor, revisor y verificador. Usa base, candidato, requisitos, módulo exacto, entorno desechable y conjunto de pruebas autorizado.

## Procedimiento

1. Congela los casos independientes antes de evaluar el candidato. Mantén reservado el evaluador. Distingue las pruebas originales, las del productor, las independientes y las de otros módulos.
2. Comprueba qué hace cada auxiliar. Antes de probar una transición afirma el estado del documento, la existencia o ausencia de vínculos y el usuario efectivo. Un nombre de prueba no demuestra su precondición.
3. Reproduce el fallo en la base y verifica el mismo caso sobre la corrección. Comprueba el tipo de fallo y los datos finales, incluidos efectos que no debieron producirse. Para rechazos verifica que la operación era válida salvo por la regla investigada.
4. Ejecuta instalación y actualización por separado. Confirma que se cargó el código previsto y se ejecutaron los casos esperados. Distingue pruebas omitidas, cero casos descubiertos y errores del entorno. Contrasta cada incidencia histórica por identidad y causa.
5. Incluye, según el cambio, usuarios sin privilegios, operaciones parciales y agrupadas, históricos, multiempresa e invariantes de cantidades e importes. No sumes como casos únicos dos ejecuciones de la misma suite.

## Entrega y límites

Devuelve base, candidato, entorno, pruebas ejecutadas, fallos reproducidos, cobertura pendiente y veredicto técnico. Un fallo de preparación se informa de manera independiente.
