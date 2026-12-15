# Lo que aporta el manuscrito al diseño

**Control 2 · Investigación.** Jesús Rafael Sánchez, *Construir un cerebro operativo: skills, subagentes, niveles de modelo y la economía de tokens del trabajo delegado con IA*. Preprint en español fechado el 27 de noviembre de 2026, archivo v1.2. Véase la [ficha de procedencia](README.md). Páginas físicas del PDF. Leí las 38 páginas, incluidas las declaraciones, las 18 tablas y la bibliografía, e inspeccioné visualmente las doce figuras. La numeración que sigue es la del pie «Figura», que a veces incluye una segunda numeración interna.

## Qué clase de evidencia tenemos

El autor estudia **la configuración de trabajo** de un operador. Propone cómo combinar procedimientos, fuentes, permisos y verificaciones que sobrevivan a una sesión. Ofrece observaciones de un despliegue propio y una revisión dirigida de literatura. Distingue lo documentado, medido por otros, observado en su operación, derivado por aritmética, propuesto y pendiente. La evaluación comparativa, la replicación externa y la prueba de los controles siguen abiertas (pp. 1–7, 31–36).

**Lectura para el proyecto.** Hay que poder reemplazar a un ejecutor conservando el encargo y su evidencia. La equivalencia del sustituto depende de lo que pueda leer, hacer y demostrar. El proyecto debe medirla. El artículo estudia una configuración más amplia que el bus. No prescribe una base SQLite, el uso de Git, una herramienta MCP, un coordinador central inteligente ni la adopción del repositorio llamado Ops Brain.

## Recorrido crítico

| Páginas y figuras | Afirmación o propuesta del autor | Consecuencia que proponemos evaluar |
|---|---|---|
| 1–6, tabla 1 | Un prompt puede omitir el conocimiento compartido necesario. La disciplina se concreta en artefactos inspeccionables. La brecha bibliográfica se limita al corpus revisado. | Medir si otra persona o agente puede continuar desde el expediente del trabajo. Evitar reivindicar novedad universal. |
| 7–9, figs. 1–2, tablas 2–3 | Escala, especialización y anclaje a un corpus son ejes diferentes. Filtrar candidatos por restricciones antes de optimizar coste esperado, con salida por escalamiento o aborto. | Conservar el filtro determinista actual. Registrar por qué se excluyó a alguien. Cuando falte fiabilidad medida, restringirse a participantes autorizados. Evitar un optimizador o un catálogo comercial en el núcleo. |
| 9–13, figs. 3–4, tablas 4–5 | Contexto, alcance, reglas y propósito permiten contrastar una petición con lo que cuenta como éxito. La alucinación, la desviación del objetivo y la pérdida de contexto admiten explicaciones alternativas. | Si falla una entrega, clasificar antes de repetir. Una fuente inaccesible requiere recuperar acceso o detenerse. Un criterio ambiguo requiere al operador. Una prueba fallida requiere corrección. |
| 13–17, figs. 5–6, tablas 6–7 | Seis componentes y dos controles transversales. La figura 6 dibuja una ruta directa de evidencia del sistema externo al verificador, además del informe del agente. El operador mantiene la autoridad. | Es la separación más útil para Agent Bus. El verificador debe consultar la salida original. Ser otro agente solo da separación de identidad. Identificar quién controla credenciales, entrada de datos, recursos y efecto final. |
| 18–19, fig. 7, tabla 8 | Las instrucciones, las habilidades, los roles, los conectores y las intenciones de permiso se pueden trasladar. Su aplicación depende de cada entorno. | Probar cada adaptador con una acción admitida y una denegada. Una herramienta disponible puede ofrecer operaciones con riesgos distintos. Las instrucciones de rol ayudan a trabajar, sin conferir permisos. |
| 19–23, figs. 8–9, tabla 9 | Una unidad delegable especifica objetivo y revisión, límites, dependencias, autoridad, presupuesto, evidencia, aceptación, parada, idempotencia, efectos, verificación y procedencia. La máquina distingue aceptación, reespecificación, escalamiento, aborto y cierre. | Aprovechar la tarea existente. Pedir siempre un criterio observable y especificar controles adicionales según riesgo. Mantener el intento separado de la tarea. Un resultado exterior incierto exige conciliación antes de repetir. |
| 23–27, fig. 10, tablas 10–13 | Compara agregados de distinta naturaleza. La vigencia y el valor de la caché son condicionales. La unidad económica propuesta es el resultado aceptado. | Conservar desconocidos, procedencia, moneda y fecha. Contar costes de fallos y revisión. No importar tarifas históricas ni usar una sesión como denominador de calidad. |
| 27–31, figs. 11–12, tablas 14–15 | Tablero, procedimientos y grafo son vistas con finalidades distintas. Una lección pasa por revisión, prueba, promoción, vigilancia y retiro. Una repetición desencadena investigación. | Separar estado operativo, referencias de contexto y conocimiento aprobado. Registrar propietario, diferencias, alcance, vigencia y versión a la cual volver. Una lección copiada varias veces sigue siendo una sola observación. |
| 31–35, tablas 16–18 | Hay tareas para las que preparar un procedimiento cuesta más de lo que aporta. Las condiciones A–D y las ablaciones D1–D5 son prospectivas. D2–D4 mezclan factores. | Usar un flujo mínimo para trabajo individual. Comparar escenarios emparejados, aislar un control por vez y mantener el mismo límite de seguridad. Predefinir calidad y reglas de parada. |
| 35–38 | El autor declara las limitaciones de reproducción, el uso de asistencia de IA y su responsabilidad. Presenta 76 referencias. | Tratar el PDF como fuente conceptual. No afirmar conformidad jurídica, auditoría de facturación ni una validación reproducible de todo el despliegue. |

Las figuras 8 y 9 convergen en una condición importante. El bucle solo está acotado si alguien fuera del modelo aplica plazos y contadores. El diagrama llega al cierre tanto por aceptación como por aborto. Copiar su último estado en un único indicador de éxito perdería información.

### Qué pertenece al bus en la arquitectura del autor

| Componente | En Agent Bus, como propuesta | Fuera de Agent Bus |
|---|---|---|
| O, orquestación | Validar restricciones, dependencias y transiciones. | Elaborar el plan y resolver ambigüedad mediante una persona, reglas o un modelo. |
| K, conocimiento | Mantener el estado de trabajo, su procedencia y los enlaces verificables. | Mantener los procedimientos y el corpus autorizados. |
| S, habilidades | Identificar la versión usada si cambia el resultado. | Redactar, probar, cargar y aprobar instrucciones. |
| A, agentes | Identificar al participante y su responsabilidad por tarea e intento. | Ejecutar, razonar y operar herramientas. |
| C, conectores | Registrar el alcance solicitado y el resultado observado. | Mediar credenciales, operación, recurso y acceso en destino. |
| M, modelos y selección | Filtrar por requerimientos aprobados y conservar el motivo. | Proveer inferencia, precios y estadísticas de rendimiento. |
| V, verificación | Asociar cada criterio con resultado, método y evidencia. | Realizar la comprobación independiente y controlar el destino. |
| F, retroalimentación | Enlazar la lección propuesta con el trabajo y su decisión. | Promover o retirar conocimiento en el sistema autorizado. |

## Comprobaciones numéricas

Recalculadas a partir de las cantidades impresas, **sin acceso al conjunto crudo**.

| Cálculo | Lectura defendible |
|---|---|
| 126 + 841 + 4 = 971 sesiones. 24 / 126 = 19,05 %. Un padre concentra 736 / 845 = 87,10 % de sesiones hijas. | No hay 971 tareas independientes. Las 1.611 llamadas a la herramienta de delegación tampoco equivalen a sesiones hijas. |
| 126 × 6.462.971 + 845 × 79.942 = 881.885.336. Restar 861.960.831 deja **19.924.505 tokens**. | La discrepancia excede ampliamente el margen de redondeo de 485,5. Faltan denominadores y datos por sesión. No estimar una ganancia de 80 veces a partir de la fig. 10. |
| 13.035.677.600 / (13.035.677.600 + 861.960.831) = 93,7978 %. La suma aditiva de las cinco columnas es 13.940.879.054. | La fracción mide tokens de entrada reutilizados. Pueden solaparse salida y razonamiento. No contar automáticamente dos veces los 14.660.787 tokens de razonamiento. |
| 21,47 + 382,34 = 403,81 USD de valoración mixta. 2.049,84 − 403,81 = 1.646,03 USD, un centavo más que la diferencia fuente. | Los 282,95 USD de cargos registrados son otra serie. La diferencia con el contrafactual sin caché no demuestra ahorro realizado. La cobertura de precios 99,6 % frente a 99,7 % requiere resolver alcance y redondeo. |

El autor reporta conciliación de doce totales, ocho recomputables con componentes y cuatro dependientes de fuente. No repetimos esa auditoría. El PDF termina con las referencias. No trae un anexo independiente, el CSV de 125 filas, los scripts, los esquemas externos ni el registro de verificación al que remite. Las pp. 6 y 35–36 aclaran además qué datos originales faltan incluso en el depósito. El plan local debe medir aceptación, reintentos, tiempo humano y costes con fuentes propias.

## Contraste puntual con referencias primarias

- [MAST, ref. 63](https://arxiv.org/abs/2503.13657) distingue fallos de diseño, coordinación y verificación. El corpus supera las 1.600 trazas en siete marcos. La inducción de la taxonomía se describe sobre 150 trazas. Las tres categorías prácticas de Sánchez tienen otra finalidad.
- [Lost in the Middle, ref. 42](https://aclanthology.org/2024.tacl-1.9/) estudia la posición de la información relevante. Justifica probar si el criterio sobrevive a la compactación. [MemGPT, ref. 67](https://arxiv.org/abs/2310.08560) aborda movimiento entre niveles de memoria, una cuestión distinta de autorizar un cambio de estado.
- [RouteLLM, ref. 48](https://arxiv.org/abs/2406.18665) evalúa selección entre modelos con datos de preferencias. Habría que demostrar que esa señal predice aceptación en nuestros trabajos antes de adoptarla.
- [Flujos y agentes, ref. 64](https://www.anthropic.com/research/building-effective-agents), [contexto, ref. 65](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) y [herramientas, ref. 66](https://www.anthropic.com/engineering/writing-tools-for-agents) son guías de ingeniería. Orientan la comparación entre coordinación programada y dinámica, la selección de información y la prueba de interfaces.
- [NIST SP 800-207, ref. 68](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf) ayuda a distinguir ubicación de confianza y autorización de recursos. La arquitectura local debe documentar explícitamente su supuesto de operador y sistema operativo confiables.

El contraste se limita a estos mecanismos y a los textos o resúmenes primarios accesibles. No revalidamos las 76 referencias una por una ni extrapolamos precios, certificaciones o obligaciones legales. La [comparación técnica](04-contraste.md) y el [plan de validación](07-validacion.md) traducen esta lectura a decisiones contrastables.
