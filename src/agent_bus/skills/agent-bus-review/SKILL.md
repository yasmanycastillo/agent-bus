---
name: agent-bus-review
description: "Cuando se solicite un dictamen independiente, contrasta el candidato exacto con los criterios vigentes y busca fallos que las pruebas puedan omitir."
---

# agent-bus-review

## Cuándo usarla

Cuando se solicite un dictamen independiente, contrasta el candidato exacto con los criterios vigentes y busca fallos que las pruebas puedan omitir.

## Rol y contexto mínimo

Revisor elegible. Usa encargo original, base, entrega, diff íntegro relevante, evidencia y restricciones del proyecto.

## Procedimiento

1. Antes de adoptar la explicación del productor, deriva de cada criterio una condición que invalidaría la solución. Verifica que estás revisando la ronda y entrega correctas.
2. Contrasta código y pruebas con cada condición. Inspecciona auxiliares, precondiciones, permisos, transiciones, operaciones parciales y efectos secundarios. Busca al menos un contraejemplo propio para cada regla crítica.
3. Separa ejecución observada, lectura del código e información recibida. Una suite verde solo acredita los casos que contiene. Comprueba que el diagnóstico describe correctamente el comportamiento anterior.
4. Si hay incumplimiento, informa estado inicial, acción, resultado observado, esperado y evidencia. Si falta información, usa el estado de insuficiencia disponible o escala sin aprobar. No atribuyas un fallo de infraestructura al productor.
5. Emite un único dictamen conforme al protocolo del rol. No edites el candidato ni conviertas tu dictamen en aceptación humana.

## Entrega y límites

Devuelve criterios acreditados, contradicciones, comprobaciones pendientes y dictamen atribuible a la entrega. No apruebes si un criterio obligatorio está refutado.
