# Coste de coordinación por ticket

El indicador responde a una pregunta concreta. ¿Cuánto cuesta llevar una incidencia desde su recepción hasta una solución verificada y aceptada?

Abrir el registro al recibir el encargo. Actualizarlo con cada devolución, cambio de coordinador o decisión. Si el ticket sigue abierto, informar del acumulado hasta el último hito y dejar pendiente el cierre. Conservar también los intentos fallidos.

## Qué registrar

Usar [la plantilla por actividad](coste-coordinacion.csv) en el expediente privado. Registrar intervalos en UTC y fijar las unidades monetarias. Una fila por actividad y actor. Usar un identificador estable para evitar duplicar llamadas al reanudar.

| Fase | Evidencia de trabajo |
|---|---|
| Descubrir | Identificar proyecto, versión, módulo, reglas y dudas empresariales |
| Preparar | Aislar entorno, reproducir el problema, fijar contrato y pruebas |
| Supervisar | Despachar, vigilar, conciliar consumo y gestionar interrupciones |
| Investigar y verificar | Contrastar dictámenes, probar casos independientes y analizar regresiones |
| Cerrar | Documentar resultado, entregar evidencia y registrar la decisión humana |

Separar coordinador IA, productor, revisor, operador humano e infraestructura. Etiquetar cada actividad como directa, inversión reutilizable o mixta. Separar el tiempo humano efectivo de vigilancia, espera y tiempo transcurrido. La duración de un proceso no mide atención humana. Usar la unión de intervalos para tiempo de reloj y evitar sumar ejecuciones paralelas.

## Cómo calcularlo

- **Coordinación IA.** Sumar por modelo y tarifa la entrada sin caché, lectura y creación de caché y salida. Normalizar según el proveedor. En los registros de Codex la entrada incluye la parte en caché y la salida incluye el razonamiento. Conciliar respuestas únicas con el acumulado de cada turno. No sumar los acumulados sucesivos. Verificar el tramo de contexto por respuesta.
- **Coordinación humana.** Multiplicar minutos realmente dedicados por el coste laboral completo por hora y dividir por 60. Incluir intervención de otros empleados cuando proceda.
- **Coste directo.** Sumar coordinación directa, participantes, demás horas humanas e infraestructura atribuible. Elegir el cargo real o una cuota de suscripción imputada con criterio documentado. Mantener el equivalente API en una columna comparativa, sin cargarlo de nuevo.
- **Coste económico completo.** Añadir la parte asignada de mejoras reutilizables según uso justificado. Mostrar los trabajos mixtos sin reparto como pendientes. No repartir todo el desarrollo del producto al primer cliente por defecto.
- **Margen.** Restar el coste económico completo del ingreso neto atribuible. Dividir por el ingreso neto positivo para expresar el porcentaje. Si faltan datos, indicar cuáles. Una celda vacía significa desconocido.

Para evaluar aprendizaje comparar tickets de complejidad y calidad semejantes. Registrar qué antecedente se aplicó, si evitó una investigación o una devolución y cuánto costó validarlo. Ni un antecedente recuperado ni una entrega rechazada acreditan ahorro por sí solos.
