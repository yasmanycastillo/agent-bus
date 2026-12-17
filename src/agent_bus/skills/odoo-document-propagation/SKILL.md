---
name: odoo-document-propagation
description: "Cuando un dato deba conservarse o mostrarse en documentos derivados, comprueba sus relaciones y reglas de vigencia."
---

# odoo-document-propagation

## Cuándo usarla

Cuando un dato deba conservarse o mostrarse en documentos derivados, comprueba sus relaciones y reglas de vigencia.

## Rol y contexto mínimo

Productor, revisor y verificador. Necesitas origen, destinos, enlaces por línea, cardinalidad y política histórica.

## Procedimiento

1. Traza cada relación desde las líneas reales. Comprueba en la versión instalada los enlaces entre compras, movimientos, recepciones y líneas de factura. Evita deducir identidad desde referencias libres o el primer resultado.
2. Define si se requiere copia histórica, valor calculado o bloqueo del origen. Identifica el evento exacto que impide cambiarlo. Comprueba por separado generación del documento, cantidades procesadas y estado final.
3. Cubre un origen con varios destinos, varios orígenes con un destino, parciales, pendientes posteriores y mezcla de valores vacíos. Conserva la correspondencia sin duplicar importes ni inventar una categoría para líneas sin vínculo.
4. Prueba rutas alternativas, incluidos servicios sin movimientos físicos. Comprueba cancelaciones, devoluciones y eliminación permitida. Un enlace que desaparece puede borrar la evidencia de un evento histórico.
5. Verifica permisos ordinarios, escrituras directas y vista de usuario. Un cambio efectivo y una repetición del mismo valor pueden tener reglas distintas.

## Entrega y límites

Presenta mapa de relaciones, política temporal, matriz de casos y evidencia por destino. Si una consolidación requiere elegir entre valores diferentes sin regla, escala.
