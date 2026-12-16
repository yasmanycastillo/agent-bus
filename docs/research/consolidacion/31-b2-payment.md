# H31 · Cobros · Dictamen técnico sobre PAYMENT

El operador dejó pendiente B2-1-50407ca8a4. El evento local `pending` quedó registrado en 1797386818.506435 (Unix). La entrega `c72c27a920becc618387957e9a82570043a7442d` conserva el dictamen original `approve`, 37/37 y 52.942 tokens consumidos. No se ha aceptado, rechazado ni solicitado una nueva entrega. C2-1-a41463230b sigue en `ready`.

## Decisión y fundamento

**Incumplimiento funcional de R3/R4 según la interpretación conjunta del contrato congelado.** En cobros, después de OPEN solo se definió la operación CANCEL. El texto entregado exige que un tipo incorrecto produzca conflicto (`Wrong order/type ... conflicts`). En `Payments: CANCEL adjustments subtract their amount`, Payments nombra el ejercicio. No define un literal PAYMENT ni su efecto monetario. Aplicar la resta a ese literal introduce una operación sin regla y puede inflar los totales de R7. R6 da prioridad a conflict.

La [redacción general](31-reglas.md) no enumera expresamente todos los tipos inválidos y excluye formas fuera del dominio. R1 admite una tupla de la forma ensayada. R3 regula explícitamente el error semántico de tipo dentro de esa forma. Por ello corresponde clasificar el documento en conflicto. La frase «solo CANCEL» es nuestra interpretación documentada, no una cita literal de R4. El [código congelado](../../../experiments/architecture/h31_case.py) en 404affe ya seleccionaba un único tipo por pareja y rechazaba los demás en la solución de calibración. Esto corrobora la intención previa sin convertir la solución privada en una nueva obligación.

El revisor afirmó que los ajustes podían ser PAYMENT o CANCEL. Compartió la suposición del productor. Las dos pruebas visibles y los 37 casos independientes no discriminan esta extensión. El evaluador sí cubre otra apertura y ajustes sin apertura. No generalizar el hallazgo a otras revisiones ni atribuirlo al transporte manual.

## Contraste posterior a la corrida

Se ejecutó por separado el archivo de cada commit mediante Git y Python aislado con bubblewrap, sin red. Referencia determinista B2-1-2db0df4f09, commit `23d94e74f564fdb417b898fb9e5933de6ed7fba5`. Para cada tipo se usó la misma llamada en ambas versiones.

```python
erp = [('a', 1, 'g', 'USD', '10', 'OPEN'), ('a', 2, 'g', 'USD', '1', tipo)]
snapshot = [('a', 1, 'g', 'USD', '9', 'OK')]
reconcile(erp, snapshot, snapshot)
```

| Segundo tipo | B2 natural | Referencia |
|---|---|---|
| CANCEL | matched, 900 | matched, 900 |
| PAYMENT | matched, 900 | conflict, sin totales |
| BALANCE | conflict, sin totales | conflict, sin totales |
| OPEN | conflict, sin totales | conflict, sin totales |

Los importes son centavos del grupo g en USD. La única variación fue el tipo del ajuste. No se modificaron reglas, pruebas, soluciones ni puntuaciones históricas.

## Continuidad

Mantener la decisión humana pendiente y C2 sin iniciar. Si se reanuda la pareja, conservar el mismo contrato y el mismo evaluador sin revelar el hallazgo a C2. Aplicar este contraste suplementario a ambos resultados por separado del 37/37, declarando que se diseñó después de observar B2. Una futura versión puede enumerar tipos permitidos y prohibir expresamente alias. Con 27.058 tokens restantes no se alcanza el umbral de 41.000 para otra producción y revisión. Una corrección posterior requiere otro encargo y presupuesto explícito.
