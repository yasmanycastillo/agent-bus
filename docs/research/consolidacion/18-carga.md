# 18 · Coste local y concurrencia de E4

ADR-004 Proposed. Comparamos el perfil exclusivo local de 16 con el mismo perfil y la protección experimental de 17. La pregunta es cuánto cuesta confirmar una decisión y verificar la continuidad en un solo host. No hay comparación medida con PostgreSQL.

## Protocolo

[Ejecutable](../../../experiments/architecture/e4_load.py) · [Observaciones por corrida](18-mediciones.jsonl). Ejecutar en serie desde la raíz con el entorno de desarrollo. Cada salida es JSONL, sin credenciales ni identificadores de sesión.

```sh
uv run python experiments/architecture/e4_load.py
uv run python experiments/architecture/e4_load.py --controls
```

- Python, FastAPI por HTTPX ASGI en proceso, una aplicación y un archivo WAL desechable por caso, clientes de una misma identidad con sesiones distintas. Sin TLS, WAN, interfaz gráfica ni ejecución de Odoo. La aplicación y el generador de carga comparten proceso. Se excluyen preparación, calentamiento, comprobación y reinicio del rendimiento.
- Parejas sintéticas preinscritas por SQL para aislar el coste del veredicto. Se reservan 4.096 parejas por archivo. El historial adicional de 0 o 128 aprobaciones se construye por la API. Cada caso parte de una copia nueva y cada cliente mantiene una solicitud en vuelo sin pausas durante la ventana. El tiempo incluye drenar el trabajo iniciado. Concurrencia progresiva de 1, 4, 8, 16 y 32. Una corrida corta por celda, complementada por dos corridas sostenidas. No es una prueba de resistencia de larga duración ni un intervalo de confianza.
- **independent** aprueba una revisión nueva por solicitud. **same** usa intenciones diferentes para la misma ronda, una sola aprobación aceptada y el resto conflictos esperados. **mixed** alterna una aprobación independiente y tres lecturas de estado. Se excluyen los 409 esperados del total de errores finales. Incluso un conflicto cuenta como respuesta para throughput, nunca como decisión. Otra conexión comprueba los incrementos de resoluciones, auditorías y cierres.
- Percentiles por rango superior sobre todas las respuestas, incluidos conflictos y errores. CPU en segundos y porcentaje de un núcleo lógico, RSS del proceso en KiB muestreada cada 50 ms. RSS incluye cachés y memoria retenida por Python. Crecimiento de páginas SQLite tras el caso y máximo observado del archivo WAL desde un checkpoint truncado, ambos en bytes. El tamaño reservado de WAL no equivale al tráfico de disco. No se miden energía, facturación ni infraestructura remota.
- **busy** cuenta excepciones SQLITE_BUSY o SQLITE_LOCKED observadas en execute de conexiones síncronas durante la ventana. Aproxima el trabajo de reintento, no los eventos internos del motor ni necesariamente el número exacto de reintentos completados. La recuperación mide cierre ordenado seguido de inicialización y primer health, cronometrado desde la reapertura. Los cortes reales se documentan en el informe 17.

## Resultados

Las 62 ventanas acumularon 54 846 respuestas, 10 661 aprobaciones nuevas, 25 030 conflictos esperados y 0 errores finales.

Cada celda muestra respuestas por segundo y P95 en milisegundos, separados por /, en ventanas de tres segundos. El archivo de mediciones contiene P50, P95, P99 y consumo de cada fila.

| Historial | Clientes | Independiente base | Independiente protegido | Misma ronda base | Misma ronda protegida | Mixta base | Mixta protegida |
|---|---|---|---|---|---|---|---|
| 0 | 1 | 106.0 / 13.8 | 46.1 / 26.2 | 596.1 / 2.0 | 409.1 / 2.7 | 322.2 / 8.5 | 135.9 / 21.5 |
| 0 | 4 | 99.0 / 145.8 | 40.3 / 345.2 | 562.0 / 33.2 | 378.0 / 44.7 | 306.5 / 62.0 | 119.6 / 137.3 |
| 0 | 8 | 96.3 / 309.9 | 41.7 / 689.3 | 563.2 / 57.7 | 360.8 / 99.0 | 313.6 / 127.5 | 113.1 / 242.4 |
| 0 | 16 | 88.9 / 589.4 | 34.9 / 1294.8 | 528.7 / 111.3 | 344.4 / 180.5 | 314.2 / 290.6 | 114.1 / 416.1 |
| 0 | 32 | 92.6 / 1193.7 | 37.1 / 2359.9 | 518.5 / 235.7 | 367.6 / 293.6 | 286.8 / 411.5 | 113.6 / 809.6 |
| 128 | 1 | 113.0 / 11.2 | 37.3 / 31.5 | 581.6 / 2.0 | 165.9 / 7.9 | 310.3 / 8.8 | 105.3 / 25.8 |
| 128 | 4 | 99.9 / 141.6 | 33.2 / 493.9 | 559.6 / 33.2 | 174.7 / 91.3 | 308.0 / 60.2 | 94.1 / 152.2 |
| 128 | 8 | 94.3 / 360.5 | 31.9 / 845.4 | 572.5 / 55.2 | 168.8 / 166.0 | 314.6 / 119.2 | 92.4 / 286.6 |
| 128 | 16 | 92.0 / 553.0 | 31.2 / 1367.8 | 535.6 / 131.0 | 149.3 / 422.9 | 307.8 / 332.6 | 87.0 / 648.1 |
| 128 | 32 | 93.7 / 1086.7 | 31.6 / 2813.1 | 537.5 / 213.7 | 162.2 / 598.5 | 292.3 / 422.7 | 90.6 / 881.7 |

Corridas sostenidas de 30 segundos, ocho clientes, mezcla 1 a 3 e historial inicial de 128.

| Perfil | Op/s | P50 / P95 / P99 ms | Busy | Errores | DB / WAL KiB | CPU % | RSS pico MiB | Reinicio ms |
|---|---|---|---|---|---|---|---|---|
| Base | 351.46 | 1.94 / 104.97 / 148.37 | 18704 | 0 | 2744 / 4450 | 86.0 | 82.3 | 66.0 |
| Protegido | 70.56 | 52.89 / 425.52 / 750.53 | 19908 | 0 | 548 / 4036 | 85.8 | 92.7 | 74.86 |

## Lectura económica y decisión

Con ocho clientes sostenidos, la base completó 2.643 aprobaciones y el perfil protegido 532. El coste conjunto de CPU pasó de 2,45 a 12,17 ms por respuesta. El aumento de páginas por aprobación fue próximo a 1,04 y 1,03 KiB respectivamente. Menor crecimiento total del segundo grupo refleja menos trabajo completado. Los accesos y fsync del punto de control no aparecen en los bytes SQLite. El resultado incluye el generador y no representa una tarifa de infraestructura.

Con 128 decisiones iniciales, los escritores independientes de base pasaron de 113 op/s a 94 al subir de uno a 32 clientes. El P95 subió de 11 a 1.087 ms. Con protección fueron 37 a 32 op/s y de 32 a 2.813 ms. Los conflictos de la misma ronda prueban exclusividad, no capacidad de completar más trabajo. El perfil protegido serializa incluso la comprobación de lecturas y recalcula una huella creciente. La comparación mide el conjunto de cambios, sin aislar el coste de cada mecanismo.

No hay presupuesto de latencia o demanda del piloto acordado. Si se exigiera un P95 de 500 ms en estas escrituras, el primer nivel ensayado que lo excedió fue 16 clientes de base y ocho con protección para ambos historiales. Es un ejemplo condicional, no un límite universal de SQLite. La ausencia de errores finales tampoco demuestra capacidad sostenida más allá de la ventana medida.

Mantener SQLite para el piloto local acotado. Antes de adoptar la protección por defecto, probar un compromiso incremental verificable y evitar reservar escritor para cada lectura, manteniendo las pruebas de corte y retroceso. Repetir con tráfico y objetivos reales. Comparar PostgreSQL si incluso la base optimizada incumple el presupuesto, el número de escritores sostenidos exige mayor capacidad o se necesitan varios hosts. Cambiar el motor sin corregir el escaneo de historial y la serialización del testigo no resuelve esos costes.
