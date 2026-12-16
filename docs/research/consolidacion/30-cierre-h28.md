# 30 · Cierre funcional de H28 y propuesta para el siguiente incremento

## Decisión y custodia

El 15 de diciembre de 2026, hora de Santo Domingo, el operador aceptó expresamente los resultados funcionales de B2 y C2 y autorizó cerrar H28. Codex registró la decisión comunicada en el chat mediante la operación local de aceptación de cada modalidad. Ambas quedaron en `closed` con `accepted=true`. La aceptación cubre las entregas experimentales. No autoriza publicación, despliegue ni nuevos consumos. ADR-004 sigue en Proposed.

Se cotejaron main, topic y el árbol de cada candidato con los [resultados previos a la decisión](29-h28.md). Los dos destinos quedaron limpios en `520022edd23b6613a07e3cf54539bf5571f683c1`. En C2 se recuperó G para la resolución `1941a3ca80ff4a50801ac24b861e0b37`. Seguían vigentes el contexto y el resultado aprobado, sin publicación autorizada ni SHA publicado. Los únicos cambios en los registros de corrida fueron el cierre, su contabilidad local y la reconsulta de G en C2. No se repitieron los ensayos ni se llamó a los modelos. El intervalo hasta la aceptación incluye la conversación posterior y queda fuera de los tiempos operativos.

Las copias privadas del bloque H28-zjJlYm se conservan fuera de Git. El archivo previo `predecision-encYqq/pair.tgz` conserva el hash del informe 29. La copia `closed-JI0ubs/pair.tgz` incluye también las aclaraciones del operador y ambas decisiones. Se cotejó con los directorios y se verificó su SHA-256 `b2c356f82bacb764f2f10c8b35b575bc96a04c8bdf21d220a3043d426d14ac39`.

## Conclusiones consolidadas

| Evidencia | Resultado | Límite |
|---|---|---|
| [H23](24-humano.md) | A, B1 y C1 aceptadas con 8/8. En B1 y C1 se copió código. | El aprendizaje y la inspección guiada impiden atribuir el tiempo a la herramienta. |
| [H25](27-h25.md) | Con edición directa, C2 trasladó la entrega automáticamente. Ambos brazos quedaron retenidos al superar 20.000 tokens. | No llegaron al dictamen ni a la evaluación independiente. Los excesos muestran que el presupuesto agregado se controla después de la llamada. |
| [H28](28-h28.md) | Con 80.000 tokens nominales por brazo, ambos candidatos superaron 129/129 en la primera entrega y fueron aceptados. B2 requirió trasladar una vez el SHA y una vez el dictamen. C2 llegó a G sin esos traspasos. | Una pareja con el mismo modelo, proveedor y cuenta. No se ejercitó una devolución real. La corrección solo se calibró con participantes deterministas. |

En H28, B2 tardó 86,91 s y C2 tardó 67,31 s hasta la evaluación. La diferencia fue de 19,60 s (22,55 %). Los clientes de C2 ocuparon en conjunto 4,62 s más. El tiempo fuera de ambos roles bajó de 25,23 s a 0,86 s, incluidos arranque y transiciones. El operador aclaró que copió ambos elementos en B2 y que C2 terminó solo. El resultado respalda la automatización del traspaso en esta corrida. La reducción de reloj no equivale a minutos de atención recuperados.

B2 consumió 35.803 tokens y C2 consumió 36.039. El cliente estimó respectivamente 0,193680 y 0,191889 USD. Quedan abiertos el cargo marginal de Max, la valoración de la supervisión y el coste por entrega aceptada incluyendo fallos. No se observó una preferencia clara. El operador habría hecho otra actividad con más tiempo, pero no se registró cuánto pudo aprovechar. No se calcula un porcentaje de autonomía con atención desconocida.

## Propuesta H31 · Delegar una corrección y volver para decidir

La siguiente pregunta es si una persona puede terminar otra actividad mientras el productor y el revisor resuelven una incidencia sin que deba vigilarlos. Antes de introducir otro proveedor, probar el recorrido completo con los mismos roles Claude y el stack actual. Sin nueva infraestructura, integrador automático ni datos de clientes.

1. **Experiencia mínima.** Dar al operador una única orden de inicio en C2 y un identificador de consulta que sobreviva al cierre de la terminal. Reutilizar el registro local para mostrar estado, responsable, presupuesto restante y motivo de espera. Emitir un aviso local al requerir decisión o intervención. Al volver, presentar cambios, pruebas, dictamen, resolución y vigencia de G antes de aceptar o rechazar. Si el supervisor se pierde, conservar el intento y señalarlo sin repetir llamadas.
2. **Corrección verificable.** Preparar un encargo sintético de conciliación de registros con duplicados, anulaciones y totales por grupo. Reservar desde el inicio un caso de frontera bajo un criterio comunicado. Si el primer candidato falla, entregar el contraejemplo al revisor en ambos brazos. Exigir nuevo SHA, revisión y verificación vigentes. Si ambos aciertan a la primera, registrar ese hecho. Ensayar por separado una entrega defectuosa prefijada para probar la devolución con agentes reales, sin mezclarla con el resultado natural.
3. **Comparación humana.** Usar dos parejas equivalentes con orden alterno, sesiones limpias y tareas nuevas por pareja. Preparar antes de cada brazo una actividad secundaria comparable de varios minutos con un resultado comprobable. Marcar inicio, interrupción, vuelta, bloqueo y decisión con acciones breves. No guardar el portapapeles ni el contenido de la tarea secundaria. Si el encargo termina demasiado pronto, declarar la medición inconclusa para tiempo útil. No añadir esperas artificiales.
4. **Presupuesto y parada.** Calibrar primero sin modelos. Proponer como referencia 80.000 tokens por brazo, dos entregas, 240 s por cliente y 30 min por recorrido. Cuatro brazos sumarían 320.000 tokens nominales, con posibles excesos al final de una llamada. Presupuestar y autorizar aparte cualquier ensayo de defecto prefijado. Confirmar límites y coste antes de inferencia. Mantener los fallos en el denominador.
5. **Criterio de decisión.** Exigir en cada C2 aceptado calidad independiente, destino intacto, cero transporte y cero intervención rutinaria entre roles, evidencia recuperable y aceptación explícita. Exigir una devolución real documentada antes de afirmar que se domina ese recorrido. Para avanzar a un piloto más amplio, buscar en ambas parejas menos atención efectiva con C2 y actividad secundaria completada antes del corte, sin pérdida de calidad. Comparar coste observado por aceptado y registrar resultados contrarios o incompletos. Dos parejas orientan el siguiente paso, sin demostrar rentabilidad general.

La propuesta queda pendiente de revisión. No se inició H31. La interoperabilidad Claude–Codex se mantiene como bloque independiente.
