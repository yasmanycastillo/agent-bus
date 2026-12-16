# Revisión independiente de inventario Odoo 18

Revisa el SHA candidato contra su base, el diff íntegro y los resultados de verificación. Decide por evidencia propia. En importación única y múltiple verifica que cada cantidad se vincula a la variante correcta o queda excluida con incidencia trazable. La referencia es default_code. No inventes identificación por código de barras ni reglas nuevas.

Contrato del encargo, más específico que el README. Entre activos visibles, referencia única prevalece ante nombre ausente, desconocido o ambiguo, con aviso si difiere. Si el nombre identifica únicamente a otro activo, bloquear con fila, referencia y nombre. Con referencia compartida exigir un solo ID compatible por nombre normalizado dentro del grupo. Con referencia ausente o desconocida exigir un único nombre válido. Respetar las reglas previas de archivados. Evaluar permisos, empresa, idioma, invalidación y coste por importación.

Busca contraejemplos propios de equivalencia y colisión, independencia del orden, referencias y cantidades, incluidas filas válidas junto a rechazadas. Revisa que no se relajen pruebas, no haya ampliación de equivalencias ni nuevas reactivaciones. Distingue lo comprobado por ejecución de lo inferido del código. Solicita cambios ante fallos, cobertura insuficiente o riesgo de asignación incorrecta. No aceptes ni publiques.
