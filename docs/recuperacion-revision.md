# Recuperar una revisión bloqueada de inventario Odoo 18

16 de diciembre de 2026. Alcance limitado al [sucesor de inventario](odoo-sucesor-resultado.md) con una entrega confirmada en el bus y sin llamada al revisor. Ambas entregas siguen sin aceptar.

## Consulta sin gasto

Desde el checkout del sucesor, con la versión actual de Agent Bus, ejecutar `agent-bus ticket recuperar`. Si un supervisor desapareció, consultar antes `agent-bus ticket` para registrar la interrupción. El diagnóstico exige el expediente bloqueado y libre. Comprueba el vínculo con el anterior, el alcance, el consumo, las referencias Git, el parche y la revisión pendiente. Clona la entrega sin compartir objetos locales, copia la base del bus mediante SQLite y repite las pruebas en aislamiento. Imprime el diagnóstico y el tamaño del mensaje sin enviarlo. La copia temporal se descarta. El resumen histórico queda intacto.

Antes de producir se reservan al menos 30.000 bytes para el diff serializado y la verificación. El revisor recibe los archivos autorizados de la base, sin la sección de plantilla ya excluida, los SHA, el diff completo y el resultado de pruebas. Si el mensaje final supera 90.000 bytes se bloquea antes del envío. La reserva es preventiva y no garantiza que quepa cualquier cambio. Los bytes del mensaje y los tokens de consumo son medidas distintas.

## Reanudación con gasto

Solo con autorización explícita, `agent-bus ticket reanudar-revision --autorizar` conserva una copia del expediente bloqueado y delega la revisión al supervisor. Requiere al menos 20.000 tokens nominales disponibles, más de diez segundos de plazo y consumo conciliado del productor. Revalida la entrega y repite las pruebas antes de llamar. Se conserva el inicio original, con máximo de 30 minutos, 80.000 tokens nominales, una entrega y dos llamadas. El cliente puede exceder el saldo durante una llamada. Si hay consumo incierto o ya hubo revisión, se impide repetirla. Un pedido de cambios agota la única entrega. Una aprobación sigue requiriendo verificación final y decisión humana.

## Evidencia

En una copia de `5ffb9cb` el mensaje reconstruido ocupó 75.335 bytes. La instalación registró 67 pruebas con cero fallos de aserción y un error. En `test_name_index_invalidated_after_reactivation`, línea 284, se esperaban tres valores y se recibieron dos. No se validaron actualización, Excel, originales ni nombres en esa ejecución. Los dos conflictos de código compartido del diagnóstico previo siguen pendientes.

Se verificaron las huellas SHA-256 de ambos expedientes, la base del sucesor y su parche antes y después. Evidencia local privada en `recuperacion-bus.78ls4QxI`. Se conservan 50.939 tokens consumidos y 29.061 de saldo nominal. El plazo está agotado. No hubo inferencia, dictamen nuevo, aceptación ni publicación de los candidatos.

Con Git y bus locales, transporte de inferencia y pruebas del candidato simulados, se comprobaron aprobación, solicitud de cambios, rechazo por falta de autorización, vencimiento, consumo incierto y alteraciones del expediente o del parche. La reanudación con Claude real sigue sin validarse.
