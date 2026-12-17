# Antecedentes y devoluciones

Cambios locales de Agent Bus 0.3.1. El coordinador guarda eventos en la misma sustitución atómica del archivo del ticket. El índice SQLite en el directorio privado del proyecto se reconstruye desde esos eventos. La clave de proyecto es el hash de la ruta canónica del checkout. No se comparten antecedentes entre clones ni entre clientes. Copiar el repositorio no copia la biblioteca privada. El modelo de confianza es el usuario local que controla la CLI, su expediente y su entorno. No se incorpora una identidad editorial remota.

## Uso

- `agent-bus ticket aprendizaje` muestra cantidades y versiones pendientes. Para examinar evidencias y propuestas usar `agent-bus ticket aprendizaje detalle`. Consultar recupera las proyecciones interrumpidas. El armado de contexto pertinente también ejecuta la recuperación.
- El verificador autorizado entrega por entrada estándar a `agent-bus ticket contraste --autorizar` un objeto JSON con digest SHA-256 del informe, checks y, para atribución retrospectiva, backfill. Cada fila aporta sha, linked, pending, received y result. Solo se clasifican vínculos reales pendientes con cero recibido. Los valores admitidos son allowed y denied-by-rule. El verificador debe probar que la denegación procede de la regla. El transporte de la prueba confía en el verificador local y no autentica por sí solo el origen del informe. No pasar una respuesta de modelo ni resultados de otro candidato.
- El resultado adverso bloquea la aceptación aun si hubo aprobación técnica. Un contraste favorable solo informa del criterio observado. No acepta la entrega, ni resuelve por sí solo otros contraejemplos.
- `agent-bus ticket editorial "approve 18.0 18.1" --autorizar` aplica una edición local por lote a versiones con propuesta. Las otras decisiones son discard, withdraw, revert, conflict y revoke. Conflicto y revocación suspenden la recuperación. Una nueva aprobación requiere revisión humana. La versión es la del módulo. La edición es una capa sobre el procedimiento empaquetado cuyo contenido queda ligado a una huella. Cambiar la biblioteca común requiere revisión separada de código y pruebas. No hay distribución automática entre clientes.

## Límites de clasificación

La primera plantilla identifica una transición documental. La recuperación requiere versión, criterio, tecnología y rol compatibles, relevancia del encargo, evidencia verificada y espacio. Un caso privado solo puede originar texto predefinido, sin nombres ni órdenes recuperadas de fuentes no confiables. El índice agrupa huellas equivalentes sin transmitir el registro de la prueba. Se excluyen ensayos ciegos. La clasificación de una operación monetaria desconocida queda en el proyecto. No se extraen obligaciones de prosa libre. Un registro de entrega acredita transporte, no comprensión. Una observación de cumplimiento posterior no prueba causalidad.

Las transiciones y solicitudes se registran automáticamente. Los hechos externos solo pueden conocerse cuando el verificador entrega su resultado. Si SQLite no está disponible, el evento permanece en el expediente. El índice no es la autoridad del veredicto. El operador debe conservar todos los expedientes privados y el diario de decisiones editoriales para una restauración íntegra.

## Consumo

El recorrido estricto conserva sus condiciones anteriores. Para una devolución con autorización expresa de objetivo y margen, la CLI admite `ticket objetivo "OPERACIÓN MÉTODO_DE_PRUEBA" --autorizar`. Exige ventana sin iniciar, intento previo conciliado y referencia Git vigente. El supervisor del mismo expediente recibe el bloqueo y realiza como máximo una producción y una revisión, sin reintento de una llamada incierta. El nuevo mandato E4 usa su propia base de coordinación dentro del expediente. La ronda de negocio 2 corresponde a la ronda 1 de ese mandato. La base original y la primera aprobación permanecen en el archivo histórico.

La estimación preventiva suma un token por tres bytes, 4.500 tokens de envoltura y una previsión máxima de salida de 8.000 o 4.000. El revisor conserva al menos 22.000 tokens. Los objetivos 25.000 y 22.000 comparten el margen del saldo autorizado. El consumo efectivo incluye creación y lectura de caché, entrada y salida. Se registra un eventual exceso. La estimación no garantiza el coste. Un cierre incierto bloquea nuevos despachos y exige conciliación.

## Demostración local

Desde el checkout con dependencias instaladas, ejecutar `pytest -q tests/unit/test_learning.py tests/unit/test_returns.py tests/unit/test_correction.py`. Las pruebas usan Git, el bus local, dos expedientes sintéticos y transporte sustituido. Comprueban entrega de pasos, aislamiento, interrupción, agrupación, conflictos, edición y reversión, reserva, desviación, exceso y no repetición. Los ensayos no miden ahorro económico ni capacidad cognitiva.
