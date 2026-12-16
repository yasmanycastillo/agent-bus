# Identificación en inventario · relevo del 16 de diciembre de 2026

Estado de preparación. El encargo empresarial sigue abierto. Sin nuevas llamadas, aceptación, integración ni despliegue. [Productor](odoo-productor.md) y [revisor](odoo-revisor.md) reciben instrucciones separadas. Este informe y los controles reservados quedan fuera de ambos mensajes.

## Qué tiene que decidir el importador

El objetivo es preservar cada cantidad contada en Excel sin imputarla a una variante equivocada. La fila aporta referencia interna y nombre de producto. Ubicación determina dónde contar. Marca, coste y cantidad teórica no identifican la variante. El importador no utiliza código de barras ni atributos para desempatar. No añadirlos. Usar los ID de product.product visibles para usuario, compañía e idioma. No confundir plantilla y variante.

| Datos | Regla del encargo y pruebas |
|---|---|
| Ningún identificador | Omitir fila con incidencia |
| Solo referencia | Requerir un activo único o aplicar la vía histórica de archivados si no hay activos |
| Referencia activa única y nombre de otro activo único | Bloquear y explicar fila, código y nombre |
| Referencia única y nombre ausente, equivalente, desconocido o ambiguo | Prevalece referencia. Avisar si difiere. La advertencia de una fila aceptada solo va al log |
| Referencia compartida | Un único ID del grupo tras normalizar ambos lados. Cero o varios impiden asignación |
| Sin referencia o referencia desconocida | Solo nombre activo inequívoco. Con referencia desconocida, advertir. Si no hay activos aplicables conservar reglas de archivados |
| Archivados | Existe reactivación por código o nombre en casos únicos. No ampliar su alcance. Invalidar el índice tras reactivar |

**Discrepancia contractual.** El README de 5ffb9cb exige concordancia cuando vienen ambos datos, nombre exacto con referencia compartida y activo único si solo viene uno. Las pruebas y el mandato posterior permiten alternativas, incluso reactivar. Con código de A y nombre ambiguo de B y C se conserva A aunque A no esté entre los dos. Es una excepción explícita al principio de dejar pendiente lo dudoso. También existe riesgo si se acepta una referencia inexistente por nombre o se reactiva un archivado. Propuesta acotada para esta iteración, mantener el encargo probado y exigir bloqueo en las colisiones del grupo compartido. Cambiar precedencias o reactivaciones requiere decisión empresarial. Una fila pendiente significa omisión con incidencia, no una cola nueva.

**Igualdad y búsqueda.** La normalización histórica compacta espacios, unifica algunas comillas y convierte a mayúsculas sin quitar acentos. 5ffb9cb agrega traducciones de signos y NFKC, incluyendo formas compuestas y de ancho completo. NFKC puede equiparar también símbolos como ² y 2. Esa equivalencia general no está validada por negocio. No extenderla. Separar clave normalizada, conjunto exhaustivo de candidatos y cardinalidad de ID. La igualdad literal es insuficiente para certificar unicidad. No resolver por orden ni por el primer resultado. El índice en memoria es por importación, con coste de catálogo completo cuando se usa. No se ha demostrado rendimiento general ni cobertura universal de idiomas o permisos.

## Evidencia y diagnóstico reutilizables

- [Base y XLSX](odoo-inventario.md), [4ddbe88](odoo-salida.md), [345a177](odoo-devolucion.md). Los 17 de A frente al nombre de B, incluido el doble espacio, siguen como regresiones. Una aprobación anterior cubre solo su SHA y sus comprobaciones.
- [Diagnóstico de nombres](odoo-nombres.md) y [preparación](odoo-sucesor.md). No volver a probar más comodines SQL. El prefiltro perdía candidatos antes de la igualdad Python. Conservar apóstrofos en ambos sentidos, grave, comillas mezcladas, Straße, espacios especiales, comodines literales y acentos distintos. El ensayo a 10.000 productos evaluó un prototipo, no la entrega.
- [5ffb9cb](odoo-sucesor-resultado.md) y [recuperación](recuperacion-revision.md). El índice activo ya existe. El atajo literal en la rama de código y nombre lo evita. La prueba de tres espacios no detecta que una grafía literal entre dos equivalentes sí se acepta.
- Se reprodujo en Odoo 18 aislado el error de instalación de la línea 284, 67 casos y un error. La llamada directa devuelve ID y error. Las advertencias son un argumento mutable. Solo el auxiliar devuelve tres valores. En una copia privada se corrigió el desempaquetado y se añadió una aserción de ausencia de error conservando las de ID e invalidación. Ningún cambio de implementación. Con ese único parche pasaron 67 casos de instalación, 67 de actualización y los 52 originales.
- El evaluador anterior se conserva en 5b7fc9d. La ampliación mantiene los XLSX previos y añade órdenes inversos de creación, grafías literales, espacios especiales, duplicados, cantidades válidas acumuladas y comparación de existencias antes y después. En la copia corregida fallaron ocho comprobaciones de identificación y dos de líneas XLSX, una por modo. No falló la comparación de existencias de los productos observados. Una línea de ajuste incorrecta sigue siendo peligrosa aunque el ajuste aún no se haya aplicado. Como control del instrumento se sustituyeron las parejas conflictivas por duplicados idénticos solo en memoria. El control pasó y no acredita solución. No hay prueba exhaustiva de permutaciones.
- Evidencia privada en la carpeta personal continuidad-odoo.B91sNqeA. Verificar con `sha256sum -c SHA256SUMS` y `sha256sum -c antes.sha256` desde esa carpeta. Manifiesto SHA-256 bcbb487d0bc3095ae53cca8492f7288c3da1f4bd558e8b85dc5271e22f86b585. Incluye el parche reactivacion.patch, diagnósticos original, corregida y control, y borradores privados por rol. Se verificaron también los nueve artefactos de sucesor-real.egvjRzJj y las huellas de los dos expedientes, base del bus y parche anterior.

## Economía real

Cinco informes de un turno cada uno de claude-opus-5-5. Se deduplicó el primer expediente incluido en la devolución. Archivos en bytes antes de serializar, reconstruidos desde Git. Entrada, creación, lectura y salida en tokens del cliente.

| Actuación | Archivos | Entrada | Creación | Lectura | Salida | Total | USD estimados | s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Productor bfa6455 → 4ddbe88 | 55.070 | 2 | 21.418 | 2.414 | 4.496 | 28.330 | 0,261755 | 38,89 |
| Revisor 4ddbe88 | 57.964 | 2 | 24.673 | 2.414 | 1.948 | 29.037 | 0,236835 | 20,38 |
| Productor 4ddbe88 → 345a177 | 57.964 | 2 | 23.109 | 2.414 | 2.659 | 28.184 | 0,238543 | 26,09 |
| Revisor 345a177 | 58.381 | 2 | 25.942 | 2.414 | 2.579 | 30.937 | 0,259607 | 26,29 |
| Productor 345a177 → 5ffb9cb | 49.796 | 2 | 19.521 | 2.414 | 29.002 | 50.939 | 0,736699 | 234,78 |
| Total | | 10 | 114.663 | 12.070 | 40.684 | 167.427 | 1,733438 | 346,43 |

El total temporal suma llamadas, no atención humana ni duración del proyecto. Siempre se adjuntaron el asistente y sus pruebas. El revisor recibía además diff y verificación. Los tres resultados de pruebas serializados miden aproximadamente 397, 659 y 841 bytes. En el último archivo privado, log Odoo 2.689 bytes, salida independiente 1.008, parche 20.398 y detalle 29.145. No reenviar logs, conversación ni expedientes. El adaptador deshabilita herramientas y persistencia. No hay desglose por fragmento de prompt, evidencia de qué prefijo reutilizó la caché ni medición del tiempo humano de coordinación. Los dos revisores sumaron 59.974 tokens. Preparar localmente la revisión bloqueada consumió cero tokens de Claude.

## Continuación sin redescubrimiento

El coordinador preparó una copia privada y midió fuera de línea el serializador de Agent Bus sustituyendo solo la selección de archivos. No se ha delegado ni creado un ticket ejecutable. Extractos de la fuente 5ffb9cb por líneas inclusivas 1–91, 177–179, 501–588, 636–637, 664–716, 800–844 y 851–1185. Conservar las pruebas completas corregidas y verificar sus bytes antes de enviar. Fuente seleccionada 26.844 bytes y pruebas 15.173 frente a 69.435 originales. No editar fragmentos omitidos. Productor 46.309 bytes. Revisor 45.714 antes de diff y verificación, 67.611 en una simulación con el parche anterior y diagnóstico ampliado. El SHA provisional de ceros y diff vacío del borrador de revisión deben sustituirse por los reales. El revisor no recibe hipótesis del productor, dictámenes anteriores ni el oráculo. Independencia de sesión y rol, mismo modelo y proveedor.

Estimación por analogía con la última entrada de 21.937 tokens incluyendo caché para 49.796 bytes más instrucciones. Prever 19–23 mil de entrada para producir y 20–30 mil para revisar según diff. El ahorro de texto fuente ronda el 39 %, no se garantiza ahorro proporcional de tokens. La última salida por sí sola fue de 29.002 tokens.

**Presupuesto nuevo y nominal de 100.000.** Objetivos de 52.000 productor, 32.000 revisión, 12.000 contingencia de corrección y 4.000 margen de cierre. Git, persistencia y notificación son locales. La reserva no financia por sí sola una segunda ronda con revisión. No iniciar corrección sin saldo para ambas llamadas según medición actualizada. Sin arrastre de saldos. Estimación proporcional de 1,04 USD a mezcla histórica o 1,45 USD con la mezcla del último productor para 100.000. No son cargos de Max. La CLI instalada ofrece un límite monetario de API, sin tope agregado de tokens garantizado por este recorrido. El adaptador concilia al retorno. El tiempo de espera por llamada se limita a 300 s y el plazo propuesto a 30 minutos.

Antes de iniciar, validar base, corrección de prueba, archivos, modelo, cuota y autorización. Exigir espacio para diff y verificación de al menos 30.000 bytes y comprobar el mensaje completo contra 90.000. Reservar revisión y cierre antes de producir. Detener ante consumo incierto, plazo insuficiente, exceso, falta de saldo o discrepancia de evidencia. No repetir producción tras una interrupción. Conservar y conciliar. Sin interrupción provocada.

**Límite de producto.** El perfil existente fija 345a177, 80.000 tokens, una entrega y solo añade pruebas. La recuperación de 5ffb9cb ya mostró 75.335 bytes y el error correcto, pero el plazo expiró. Antes de cualquier llamada hay que vincular un expediente nuevo, fijar como base la copia con la corrección comprobada, integrar la selección por rol y validar las reservas en el recorrido ordinario. Conservar el control histórico desde bfa6455 y verificar el SHA con E4, Git, Ruff, instalación, actualización y oráculo. No saltar las protecciones mediante una invocación directa. Mantener aprobación humana y notificación. La prueba de interrupción real queda aparte.
