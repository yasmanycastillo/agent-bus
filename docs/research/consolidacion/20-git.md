# 20 · Verificación local de G

Base d15aac1, posterior a cab1d78 por la nota de continuidad. El [mandato](AGENT-BUS-E4-GIT-Y-PILOTO-COMPARATIVO.md) se incorpora intacto. ADR-004 Proposed. Arquitectura 3–6 pendiente.

## Demostración de terminal

Desde la raíz con el entorno de desarrollo, ejecutar en repositorios temporales sin destinos comerciales.

```sh
uv run pytest -qs tests/integration/test_e4.py -k 'git_boundary or verification'
uv run agent-bus work verify --help
```

Antes, el caso git_boundary pasó en d15aac1 al comprobar literalmente independent review is missing incluso tras aprobación y evaluación sobre una tarea sin vínculo. Ahora ese caso exige la negativa específica por falta de vínculo. Con G inscrita, test_verification comprueba gap nulo y que el workflow devuelve verification_required antes del circuito de publicación. [Observación local](20-evidencia.json) con rutas sustituidas. Se conserva el dictamen en exclusive_decisions. El informe técnico se guarda en exclusive_checks, sin insertar otro review ni autorizar una aplicación.

En un hub de pruebas autenticado, definir AGENT_BUS_E4_VERIFY_ROOT igual a la ruta canónica de AGENT_BUS_PROJECT_ROOT **antes de iniciar el hub**. Solo código local de confianza. El clon separa archivos y referencias. No aísla permisos del sistema, red ni procesos hostiles. Sin activar esa opción no se puede inscribir ni iniciar. El coordinador debe ser también administrador en esta versión. Crear I y R de una instrucción con cobertura explícita, activar el mandato antes del primer handoff y usar los identificadores reales. El comando de demostración anterior realiza estos pasos y las dos entregas. Para operar sobre una pareja propia, conservar los JSON fuera del repositorio y usar una clave nueva solo para otro ensayo deliberado.

```sh
agent-bus work exclusive "$R" --mandate "$I"
printf '{"implementation":"%s","candidate":"topic","target":"main"}' "$I" > "$D/link"
agent-bus work verify bind "$R" "$D/link"  # guardar integration como G
# Tras rechazo, corrección y aprobación, recuperar el recibo retenido por el revisor
agent-bus work exclusive "$R" --file "$D/approval" > "$D/decision"
jq --arg base "$(git rev-parse refs/heads/main)" --arg operation_key "$(git rev-parse refs/heads/topic)-run1" '.receipt | {sha,revision,resolution_id} + {$base,$operation_key}' "$D/decision" > "$D/check"
# Volver a la sesión del coordinador
agent-bus work verify prepare "$G" "$D/check"
jq '{operation_key}' "$D/check" > "$D/key"
agent-bus work verify lookup "$G" "$D/key"
git rev-parse refs/heads/main HEAD
git ls-files -s
git status --porcelain
```

HTTP POST /verification/{R}/bind, /verification/{G}/prepare y /verification/{G}/lookup usan esos mismos cuerpos. Repetir bind idéntico recupera G. La operación compara antes, después y en consulta. current expresa vigencia de condiciones, comprobar también result.status. result nulo es pendiente. Tras corte antes de confirmar, investigar y usar otra clave para una nueva ejecución explícita. No hay reintento automático. Una sesión revocada no puede terminar la operación.

## Matriz de alcance

| Estado | Evidencia y límite |
|---|---|
| Demostrado localmente | Rechazo, corrección y aprobación, dos decisiones, cero reviews ordinarios. Git merge --no-commit en clon temporal sin origin, árbol contrastado con merge-tree independiente. Ningún SHA publicado ni commit de integración inventado. Comprobaciones separadas de referencia, HEAD, índice y archivos en los casos de verificación. |
| Demostrado | Barrera antes de componer, conexiones SQL separadas, segunda petición pendiente y un registro. Deriva de rama o base, A→A y A→B→A, política, titular, revocación de la sesión del revisor, mandato o reserva externa impiden vigencia. G ajena no hereda el dictamen. Cortes Uvicorn en COMMIT y antes de respuesta, consulta CLI con sesión renovada. |
| Demostrado | Se bloquean done e integrated sobre I y G inscritas. El integrador reserva el prefijo e4-verify- y rechaza G incluso ante candidato incorporado. Con AGENT_BUS_E4_VERIFY_ROOT en el proceso del integrador, ese checkout completo queda excluido de integración directa, incluso con otro identificador. Mantener esa opción en todos los procesos del laboratorio. SQL veta reviews de G. Pruebas de dependencia ausente, aserción fallida, pruebas originales restauradas, conflicto y política estricta sin prueba suficiente, sin devolución automática. Control negativo del árbol y clon alterado. |
| Parcial | Solo unittest discover, comandos fijos, resultados agregados y hash de stderr. Excepciones sin aserción se clasifican conservadoramente como entorno. Reutiliza gatekeeper de BranchIntegrator y filtro de estado, comprueba locks SQL sobre rutas del diff. Política estricta exige artefactos fuera de este modo y se informa insuficiente. Una reasignación que difiera de la asignación inicial bloquea. |
| Refutado o pendiente | Git y SQLite no forman una transacción. Se observan instantáneas, no derivas transitorias entre ellas. No hay exclusión de escritores externos ni veto universal a aplicar código idéntico por otro encargo independiente. El digest local no protege de sustitución conjunta de informe y auditoría. No hay garantía frente a rollback conjunto. Publicación y aceptación siguen fuera. |

Esquema aditivo dentro del bloque transaccional E4. test_upgrade_existing_copy conserva una revisión antigua y repite inicialización. test_verification_recovery_and_upgrade retira tablas y triggers nuevos sobre copia, conserva las dos decisiones, reinstala e inspecciona integridad. Esa retirada pierde G como asociación y sus informes. En operación detener escritores, conservar DB y testigo, volver solo con respaldo íntegro anterior al alta, sin mezclar versiones ni reabrir para publicar.

## Controles finales

En la rama codex/consolidacion-arquitectonica pasaron los 19 casos de Git y verificación, 21 pruebas separadas del evaluador histórico y la suite completa con 1.603 aprobadas, una omitida y 12 advertencias de deprecación. Ruff pasó. El control de mypy mantiene 765 errores históricos frente al inventario de 814. Los siete módulos exclusive, continuity, verification, e4_cost, pilot, pilot_eval y pilot_summary pasaron el análisis estricto con importaciones silenciosas. Esto no resuelve las garantías históricas pendientes de los informes 12, 13 y 17.

```sh
uv run pytest -q -n 8
uv run pytest -q experiments/architecture/test_acceptance.py
uv run ruff check .
uv run python scripts/check_mypy_baseline.py
uv run mypy --strict --follow-imports=silent --ignore-missing-imports src/agent_bus/core/{exclusive,continuity,verification}.py experiments/architecture/{e4_cost,pilot,pilot_eval,pilot_summary}.py
```
