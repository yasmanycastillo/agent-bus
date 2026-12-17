---
name: agent-bus-production
description: "Cuando debas implementar o corregir una entrega, conserva el trabajo anterior y demuestra el cambio mínimo requerido."
---

# agent-bus-production

## Cuándo usarla

Cuando debas implementar o corregir una entrega, conserva el trabajo anterior y demuestra el cambio mínimo requerido.

## Rol y contexto mínimo

Productor. Obtén el candidato de partida, archivos autorizados, requisitos, observaciones previas y contrato de entrega.

## Procedimiento

1. Comprueba la base y el alcance. Identifica qué comportamiento se conserva y cuál cambia. En una devolución parte del último candidato indicado, incluso si aún no está integrado.
2. Reproduce el defecto si dispones de ejecución. Escribe una regresión que distinga ambas versiones. Si solo recibes texto, propone la prueba y marca la ejecución como pendiente del verificador.
3. Modifica únicamente archivos autorizados. Respeta las convenciones existentes, evita refactorizaciones ajenas y documenta la intención de la lógica nueva cuando corresponda.
4. Revisa el diff por pérdida de datos, cambios colaterales y pruebas debilitadas. Conserva el significado de los criterios. Una regla empresarial nueva exige fundamento.
5. Entrega mediante el formato exigido por el adaptador. Si este crea el commit, proporciona los cambios sin inventar SHA. No apruebes tu trabajo.

## Entrega y límites

Comunica causa, cambios, criterios cubiertos, pruebas realmente ejecutadas y riesgos. Ante una fuente esencial ausente, pide esa referencia concreta antes de improvisar.
