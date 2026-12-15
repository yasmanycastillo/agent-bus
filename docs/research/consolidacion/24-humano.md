# 24 · Primer bloque humano ordinario H23

El operador aceptó A, B (B1 en las comparaciones posteriores) y C1 en calidad funcional. [Observaciones por corrida](24-mediciones.jsonl) extraídas de los registros privados. El custodio conservó archivos completos antes y después del cierre con SHA-256. En el cierre solo cambió el registro de C1 por la reconsulta de G, decisión y demora final. Se conservaron todos los intervalos, incluidos aprendizaje e inspección guiada. No se ejecutaron las variantes de interrupción.

| Indicador | A individual | B1 manual | C1 adaptador |
|---|---:|---:|---:|
| Aceptados / corridas | 1/1 | 1/1 | 1/1 |
| Primera entrega, pruebas independientes | 8/8 | 8/8 | 8/8 |
| Regresiones observadas / correcciones | 0 / 0 | 0 / 0 | 0 / 0 |
| Duración hasta evaluación, s | 933,33 | 347,96 | 931,25 |
| Activo registrado, s | 770,06 | 318,94 | 902,63 |
| Coordinación registrada, s | 0 | 257,12 | 795,27 |
| Espera registrada, s | 163,26 | 29,01 | 28,16 |
| Transferencias declaradas | 0 | 2 | 2 |
| Tokens incluidos los de caché | 2.308 | 5.103 | 5.133 |
| USD comunicados por cliente | 0,034092 | 0,073988 | 0,0692642 |
| Atención efectiva y coste marginal real por aceptado | desconocidos | desconocidos | desconocidos |

Se recalcularon duraciones desde inicio y fin, actividad sumando las fases y consumo sumando llamadas, sin repartir el tiempo retrospectivamente. El reloj incluye pequeñas transiciones fuera de las fases y se detiene antes de la decisión final. La proporción de coordinación dentro del activo de C1 es 795,2721 / 902,6305 = **88,11 %**. El incremento de coordinación fue 538,1556 segundos sobre 583,2925 segundos adicionales de reloj, **92,26 %**. Es una descomposición descriptiva. Reproducir desde la raíz con:

```sh
python3 - <<'PY'
import json
_, b, c = map(json.loads, open('docs/research/consolidacion/24-mediciones.jsonl'))
def coord(row):
    return row['active_s']['coordination']
print(100*coord(c)/sum(c['active_s'].values()))
print(100*(coord(c)-coord(b))/(c['elapsed_s']-b['elapsed_s']))
PY
```

C1 no demostró ahorro humano. Claude Opus 5.5 consumió 30 tokens adicionales frente a B1 (+0,59 %), con tiempos de cliente similares (28,12 frente a 28,98 s). La diferencia de importes comunicados no acredita facturación ni ahorro marginal. Se desconocen el coste de supervisión externa, infraestructura, imputación de suscripción y tarifas humanas. El coste operativo por aceptado y el retorno siguen abiertos.

Hubo un fallo OAuth en A y asistencia operativa de Codex. En B1 y C1 hubo que copiar código, resolver dificultades del editor y transportar decisiones. El contador de transferencias no separaba el tipo, ni los ceros acreditan ausencia de ayuda. El revisor no podía comprobar directamente el repositorio. Se inspeccionaron juntos las transiciones y evidencias de C1. El orden fijo, el aprendizaje, los tiempos entre mensajes y una observación por modalidad impiden atribuir el diferencial al producto. C1 añadió resolución vinculada al intento, prueba del árbol y recuperación sin publicación. Permaneció la mediación humana. No generalizar desde este ejercicio.

## Propuestas para el manifiesto

> La autonomía del sistema debe medirse también por el trabajo humano que consigue liberar, conservando la capacidad de supervisar e intervenir.

> Una organización debe poder delegar trabajo sin delegar inadvertidamente el control sobre sus compromisos.

Siguen siendo propuestas. ADR-004 Proposed.
