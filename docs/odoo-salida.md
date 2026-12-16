# Inventario Odoo 18 · salida del cliente coordinador

16 de diciembre de 2026, Santo Domingo. Agent Bus en 71e7cb5. [Encargo y línea base](odoo-inventario.md). El operador autorizó Claude para ambos roles, los dos archivos seleccionados y 120.000 tokens nominales. Una sola entrega privada `4ddbe887e5f1fcf28674049972ddee7cdc4a93a3`. Pendiente de decisión. Se recomienda corregir.

## Qué desapareció

Un cliente local dedicado A, proceso Python 1677946, lanzó una sola vez la CLI 1678028 y salió tras el comprobante. La sesión POSIX del lanzador coincide con el PID de A. Se usó una unidad temporal systemd de usuario con ExitType=cgroup para mantener la ejecución independiente de la terminal. El observador 1677842 abrió pidfd antes de permitir el despacho y registró la salida con relojes UTC y monotónico. La observación es una cota superior. El supervisor 1678475 registró su inicio en una sesión POSIX propia. Ninguna consulta al ticket, decisión o transporte manual entre el despacho y el fin del servicio.

| Hora local | Hecho |
|---|---|
| 00:00:36.655 | Despacho |
| 00:00:36.817 | Salida observada de A |
| 00:00:36.987 | Inicio registrado del supervisor |
| 00:00:37.566 | Inicio del productor |
| 00:02:06.764 | Inicio del revisor |
| 00:04:01.173 | Verificación final completada |
| 00:04:01.229 | Pendiente de decisión |
| 00:04:01.293 | Solicitud de aviso completada |
| 00:04:06.298 | Cliente B inicia recuperación |

B, proceso 1765902 en sesión propia, solo recibió el directorio, la CLI y el destino de la evidencia. Recuperó resumen, cambios y detalle con tres códigos de salida cero en 2,56 s. El parche coincide byte por byte con el recibido por B. Se revalidó después el dictamen y la verificación contra la entrega sin decidir. El archivo de aviso existe y notify-send devolvió éxito. La recepción visual sigue sin confirmar.

Se demostró continuidad tras salir el cliente dedicado y recuperación local por otro proceso del mismo usuario. Codex preparó el ensayo, esperó de forma pasiva y después inspeccionó los resultados. Su conversación permaneció abierta. No se probó cerrar la aplicación Codex, perder el supervisor, reiniciar el equipo, retomar una llamada interrumpida ni recuperar desde otra cuenta. El tiempo de lectura automática no mide comprensión humana.

## Entrega y consumo

Claude Code con claude-opus-5-5 en invocaciones separadas, misma cuenta y proveedor. Los participantes trabajaron sin herramientas de terminal. El supervisor aplicó el cambio en privado, ejecutó pruebas, inició la revisión y solicitó el aviso.

| Rol | Entrada | Salida | Creación de caché | Lectura de caché | Total | Segundos | USD estimados |
|---|---:|---:|---:|---:|---:|---:|---:|
| Productor | 2 | 4.496 | 21.418 | 2.414 | 28.330 | 38,89 | 0,2617548 |
| Revisor | 2 | 1.948 | 24.673 | 2.414 | 29.037 | 20,38 | 0,2368348 |

204,57 s de ejecución. Total conciliado de 57.367 tokens y 0,4985896 USD estimados por el cliente. El saldo aritmético de 62.633 no garantiza otra ronda. La devolución del producto conserva el plazo original de 30 minutos. No se midió el coste marginal de la suscripción ni se imputó el consumo de esta conversación.

Una revisión approve y un commit sobre la base. Instalación y actualización pasaron 54 casos cada una y 52 cada una con las pruebas originales restauradas. El control XLSX exacto pasó en ambos recorridos. Árbol verificado `f0af58d7f46c2a127c107f6a986b1c7d6b654bd7`. Destino y rama 18.0 limpios en bfa6455. Sin integración ni publicación.

## Hallazgo posterior separado

Ambos participantes señalaron el riesgo de los espacios. Después de recuperar el ticket se probó un archivo XLSX por caso en una base efímera nueva con la entrega exacta. El código A con el nombre correcto de A, con y sin espacio adicional, importó 17 unidades. El nombre exacto de B bloqueó la fila con detalle correcto. Con el nombre `Prueba  Codec B` (dos espacios antes de Codec), se asignaron 17 unidades a A y se informó éxito. Se hizo rollback y se cerró PostgreSQL. La búsqueda por nombre filtra candidatos antes de normalizar sus espacios. El control original cubría el espaciado de A pero no el de B. El dictamen histórico se conserva intacto.

Recomendación de devolución. Resolver el conflicto cuando el nombre normalizado identifica inequívocamente a otro producto activo. Mantener diferencias de formato válidas de A y reglas de ambigüedad. Incorporar el contraejemplo a la prueba independiente además de la regresión del módulo. No aceptar la entrega actual sin resolver el riesgo.

Evidencia local privada en el directorio personal del operador, carpeta `salida-coordinador.osFZbfG8`. SHA-256 del manifiesto de once artefactos verificados `c47339e456e9db238b9bac7b9001ccc95105a1d4fa8331f63f461523ca7fdc38`. El expediente y el parche se mantienen fuera de Git.
