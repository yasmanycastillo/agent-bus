# 22 · Protocolo congelado para Codec

Sin confirmación de la regla E43, usar exclusivamente redondeo sintético. Queda pendiente validar módulo, versión, requisitos y entorno Odoo, PostgreSQL y filestore en una copia autorizada sin salidas. Aquí no se necesitan esos servicios. No se infiere una obligación fiscal.

## Ficha previa al primer ensayo

Bloque 1, orden A/B/C. Repetir aparte con interrupción después de la primera entrega, antes de revisar. Un máximo por corrida de 30 minutos de reloj, 20 000 tokens de entrada y salida agregados y dos entregas. Parar ante agotamiento, abandono o evaluación final. Conservar fallos. Simulación sin llamadas a modelos. No autoriza gasto. Para bloques adicionales cambiar dificultad de forma emparejada y rotar B/C/A y C/A/B, declarando aprendizaje residual. Usar sesiones sin historial y directorios privados diferentes. Igual versión del productor, en B y C mismo revisor, herramientas Python 3.12 estándar, Git local y terminal sin acceso saliente. En C añadir el hub local base. Sin compartir respuestas, cachés deliberadas ni parches. Registrar cachés no controlables como desconocidas.

Entregar solo money.py en topic sobre la base común. Implementar rounded(text) para cadenas decimales finitas con signo opcional, hasta 12 enteros y 6 decimales, sin exponentes ni espacios. Devolver cadena con dos decimales, mitad alejándose de cero, cero sin signo. Ejemplos 1.235 → 1.24, -1.235 → -1.24, 0 → 0.00. Entradas fuera del dominio quedan excluidas. La base solo conserva el cero. Exigir todos los casos independientes y pruebas originales, ningún cambio en otros archivos ni destino. El evaluador guarda pilot_eval.py fuera de las copias y recibe solo la entrega anónima. El resultado funcional se separa del recibo de coordinación y de la aceptación humana.

## Ejecución

[Guion](../../../experiments/architecture/pilot.py), [evaluador](../../../experiments/architecture/pilot_eval.py), [resumen](../../../experiments/architecture/pilot_summary.py) y [seis observaciones](22-corridas.jsonl). Usar un directorio temporal privado por bloque y guardar solo los JSON anonimizados al terminar. No ejecutar sobre código no confiable. No hay sandbox de red. Las copias sintéticas no contienen integraciones, remotos, secretos ni datos reales. Entregar a cada participante solo su copia de trabajo y la ficha previa. El evaluador y la solución de simulación están fuera de las copias, visibles para quien tenga acceso a este repositorio.

```sh
P=experiments/architecture/pilot.py
S=experiments/architecture/pilot_summary.py
D=$(mktemp -d)/block
uv run python "$P" init "$D"
for caso in ordinary interrupt; do
  for modo in A B C; do
    uv run python "$P" simulate "$D/$caso/$modo" >> "$D/log"
  done
done
uv run python "$S" "$D/log"
uv run python "$S" docs/research/consolidacion/22-corridas.jsonl
```

Cada init crea seis copias independientes del mismo commit b2c3e88. Los tiempos de preparación de datos comunes quedan fuera del cronómetro. En simulación el guion genera las mismas dos respuestas prefijadas dentro de cada copia. No lee entregas previas de otra modalidad. Primera versión deliberadamente incompleta, rechazo, corrección y aprobación prefijados. A y B no tienen participantes reales. C recorre la API ASGI autenticada, con usuarios de laboratorio, nuevas sesiones locales, SQLite propio, dos handoffs, E4 y G recuperada. La etiqueta codex del padrón sintético satisface el contrato de la API. No hubo llamadas a proveedores. En calibración se descartó un bloque incompleto porque local no era un proveedor reconocido (HTTP 422 en C). No se incluyó en las seis observaciones. Se registró una corrida de cada variante por modalidad, sin rotación adicional. En interrupción se lanzó un proceso nuevo para la primera revisión. Se midió hasta registrar el rechazo, sin reproducir una recuperación cognitiva. RSS máxima del proceso padre en KiB, CPU de padre e hijos, bytes lógicos al final antes del último volcado. No sumar estos importes a una factura.

### Sesión guiada pendiente

Crear otro bloque con init, sin simulate. Congelar previamente modelos, herramientas y disponibilidad del operador. En A la persona programa y revisa con un asistente. En B asigna productor y revisor, entrega la ficha y traslada cada SHA, comentarios y evidencia a mano. En C repetir equipo y presupuesto. El operador usa el adaptador local para registrar la entrega del productor y el dictamen real del revisor. La identidad técnica de laboratorio no certifica identidad humana. Para medir clientes autónomos hará falta sustituir el adaptador por sesiones bajo custodia individual. Evaluar al final sin proporcionar la modalidad al evaluador. En interrupt cerrar la sesión tras deliver, abrir una nueva con las fuentes permitidas por modalidad y registrar la primera acción útil, restricciones omitidas y tokens consumidos. No mezclar con la observación informal de 1.3.

```sh
D=$(mktemp -d)/block
uv run python "$P" init "$D"
F="$D/ordinary/A"  # repetir con B y C, después interrupt/A, B, C
uv run python "$P" start "$F"
uv run python "$P" tick "$F" setup
uv run python "$P" tick "$F" coding
# Trabajar solo en $F/dev y confirmar money.py en topic.
uv run python "$P" deliver "$F"
uv run python "$P" tick "$F" review
# Si se requieren cambios, ejecutar reject, tick correction, corregir, commit y deliver.
uv run python "$P" approve "$F"
uv run python "$P" tick "$F" acceptance
uv run python "$P" finish "$F"
# Ante fallo o límite, usar abandon en lugar de finish.
```

Cada tick cambia de actividad del mismo operador y cierra el intervalo anterior, sin sumar tiempo paralelo. Usar también coordination, recovery o wait. Anotar tiempos externos no capturados y registrar el consumo al cambiar de etapa. El límite de tokens es manual, el tiempo se contrasta al finalizar. Si un proceso falla conservar run.json, diagnóstico sin secretos y tiempo hasta abandonar. Completar la plantilla run.json de cada copia. accepted requiere decisión expresa del evaluador y cumplimiento funcional, sin cerrar la tarea en el hub. Indicar si el dato es declaración o estimación en assumptions, declarar participantes, versiones, cachés, llamadas, tokens, tarifas, fecha, moneda y fuente, defectos por gravedad, intervenciones, esperas y pérdidas de contexto. null significa desconocido. Documentar cualquier diferencia y excluir bloques no comparables del análisis causal conservando sus datos. Conservar los seis registros, incluidos abandonos. Eliminar después solo el directorio desechable identificado al crear el bloque, incluidas las bases y sesiones locales.

```sh
uv run python -c 'import json,pathlib,sys
for p in sorted(pathlib.Path(sys.argv[1]).glob("*/*/run.json")):
 print(json.dumps(json.loads(p.read_text())))' "$D" > "$D/operator.jsonl"
uv run python "$S" "$D/operator.jsonl"
# Si están documentadas, RATES contiene JSON de tarifa por hora para las siete actividades del operador.
uv run python "$S" "$D/operator.jsonl" --rates "$RATES" --initial "$INVERSION"
```

## Resultados exploratorios

Cada par muestra ordinaria / interrupción. Los tiempos son segundos de automatización. Cada celda tiene un dato por variante, así que mediana, mínimo y máximo de cada variante coinciden. No mezclar variantes para aparentar réplicas.

| Indicador | A · Individual | B · Manual | C · Agent Bus |
|---|---:|---:|---:|
| Corridas y encargos aceptados | 2 simuladas, aceptación pendiente | 2 simuladas, pendiente | 2 simuladas, pendiente |
| Tiempo humano activo por aceptado | pendiente | pendiente | pendiente |
| Minutos humanos de coordinación | pendiente | pendiente | pendiente |
| Tiempo total hasta resultado | 0,1582 / 0,5196 | 0,1542 / 0,5325 | 1,1053 / 1,5605 |
| Coste de IA e infraestructura | sin tarifa | sin tarifa | sin tarifa |
| Coste operativo por aceptado | indeterminado | indeterminado | indeterminado |
| Intervenciones y rondas de corrección | sin operador, 1 por caso | igual | igual |
| Defectos críticos y regresiones | gravedad pendiente, 0 regresiones observadas | igual | igual |
| Tiempo y tokens para retomar tras interrupción | 0,3667 s, tokens pendientes | 0,3753 s, pendientes | 0,5306 s, pendientes |

En las seis corridas, 2/8 al primer intento y 8/8 tras corrección, pruebas visibles verdes en ambos y destino intacto. Solo se observa la regresión del cero y los ejemplos ensayados. La verificación técnica de C sobre el árbol 4824373 fue recuperable en ambas variantes, sin publicación. El tiempo de B menos A fue −0,0040 / +0,0129 s. C menos B fue +0,9511 / +1,0280 s y C menos A +0,9471 / +1,0409 s. El guion añade en C arranques repetidos del hub, persistencia, control de autoridad, clon y pruebas. A y B omiten el transporte y revisión reales. No se estima ahorro humano o monetario con esas diferencias.

Para un operador, sumar horas por actividad multiplicadas por tarifa del rol correspondiente. Sumar IA, infraestructura atribuible y otros variables una sola vez. El coste del bus se desglosa dentro de infraestructura, suscripción e imputación van por separado. Dividir costes y horas de todas las corridas comparables, incluidos fallos, entre aceptados. Sin aceptados o sin datos suficientes el indicador queda nulo. El resumen contrasta B frente a A, C frente a B y C frente a A. Ahorro porcentual igual a 100 por la diferencia respecto de la alternativa dividida por su valor positivo. Inversión inicial separada de desarrollo, instalación y formación. Solo si hay ahorro unitario positivo se redondea hacia arriba inversión dividida por ahorro. Sensibilidad para una tarifa común h y sobrecoste recurrente k de C, se requieren más de 60k/h minutos humanos ahorrados por aceptado si h es positiva, manteniendo calidad. No hay tarifa de Codec ni base para valorar deterioro crítico.

Hipótesis para seleccionar tickets. A para cambios breves de una persona, B si basta una segunda opinión ocasional, C para correcciones, relevos o exigencias de procedencia donde el transporte manual tenga peso. El cuello de botella de esta prueba de negocio es la ausencia de tiempos humanos y consumo comparable. Antes de recomendar adopción medir al menos un bloque humano completo, verificar la calidad por separado y repetir con orden rotado. El informe 18 mide solicitudes de infraestructura y no resuelve esta comparación.
