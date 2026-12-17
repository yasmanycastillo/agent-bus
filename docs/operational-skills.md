# Procedimientos de tickets · versión 1.0

Agent Bus 0.3.1, cambios locales sobre b5e9dca. El registro SQL SkillRegistry es parcial para este uso. Conserva funciones, responsabilidades y preguntas, pero no suministra procedimientos al transporte. El árbol de trabajo de partida carecía de una biblioteca SKILL.md conectada. Los dos resúmenes del adaptador de inventario son específicos de aquel recorrido y se conservan. No hay prueba de entrega retrospectiva. El índice empaquetado está fijado por SHA-256 en procedures.py. Solo admite recursos institucionales. Los archivos del proyecto son datos, nunca procedimientos. Cada selección es obligatoria. Un índice, huella o contenido inválido interrumpe la preparación.

Consultar con `agent-bus ticket procedimientos` y `agent-bus ticket procedimientos odoo-testing` desde el cliente instalado. El supervisor calcula la selección local y la deja en local_context. No ejecuta un modelo coordinador o verificador. La CLI de Claude sin herramientas recibe pasos numerados en el JSON de trabajo. No se comprobó carga nativa en proveedores. El registro dispatch_context recoge inclusión, operación, bytes, huellas y retorno del transporte. Una selección local o una respuesta no demuestran aplicación. Los tokens se estiman con tres bytes por token, sin garantía económica.

La prueba test_resources valida cada archivo y su huella. test_transport intercepta el JSON del productor y revisor. test_scope_and_continuity contrasta la selección, el aislamiento y la vigencia. test_recover_only_pending_review comprueba una interrupción con Git y bus. Los bytes de abajo corresponden al archivo completo, no al extracto enviado.

|Recurso y ruta|Versión|Roles|Disparador|Bytes|Prueba|
|---|---|---|---|---:|---|
|[agent-bus-orientation](../src/agent_bus/skills/agent-bus-orientation/SKILL.md)|1.0|lead, dev, bob, verify|start|1514|test_resources|
|[agent-bus-coordination](../src/agent_bus/skills/agent-bus-coordination/SKILL.md)|1.0|lead|start|1675|test_resources|
|[agent-bus-production](../src/agent_bus/skills/agent-bus-production/SKILL.md)|1.0|dev|work|1580|test_resources|
|[agent-bus-review](../src/agent_bus/skills/agent-bus-review/SKILL.md)|1.0|bob|review|1735|test_resources|
|[agent-bus-continuity](../src/agent_bus/skills/agent-bus-continuity/SKILL.md)|1.0|lead, dev, bob, verify|resume|1744|test_resources|
|[agent-bus-context-management](../src/agent_bus/skills/agent-bus-context-management/SKILL.md)|1.0|lead, dev, bob, verify|start|1807|test_resources|
|[business-rule-validation](../src/agent_bus/skills/business-rule-validation/SKILL.md)|1.0|lead, dev, bob, verify|business|1788|test_resources|
|[odoo-project-discovery](../src/agent_bus/skills/odoo-project-discovery/SKILL.md)|1.0|lead|odoo|1729|test_resources|
|[odoo-module-development](../src/agent_bus/skills/odoo-module-development/SKILL.md)|1.0|dev|development|1715|test_resources|
|[odoo-document-propagation](../src/agent_bus/skills/odoo-document-propagation/SKILL.md)|1.0|lead, dev, bob, verify|documents|1761|test_resources|
|[odoo-views-reports](../src/agent_bus/skills/odoo-views-reports/SKILL.md)|1.0|dev, bob, verify|views|1642|test_resources|
|[odoo-testing](../src/agent_bus/skills/odoo-testing/SKILL.md)|1.0|dev, bob, verify|odoo|1873|test_resources|

## Demostración sin proveedor

Proyectos mínimos con calc.py y test_calc.py. El incremento incluye el mapa y los procedimientos. Para roles locales el comparador es un objeto vacío.

|Caso|Rol|Bytes sin paquete|Con paquete|Incremento|
|---|---|---:|---:|---:|
|Corrección Python|lead|8|3863|3855|
|Corrección Python|dev|690|3161|2471|
|Corrección Python|bob|659|4146|3487|
|Corrección Python|verify|8|2878|2870|
|Campo de cabecera en recepción y factura|lead|8|6776|6768|
|Campo de cabecera en recepción y factura|dev|776|8029|7253|
|Campo de cabecera en recepción y factura|bob|971|7268|6297|
|Campo de cabecera en recepción y factura|verify|8|6426|6418|
|Análisis pivot|lead|8|5719|5711|
|Análisis pivot|dev|750|6988|6238|
|Análisis pivot|bob|945|6227|5282|
|Análisis pivot|verify|8|5462|5454|

## Aprendizajes propuestos

Responsable editorial del perfil Odoo. Considerar exigir un control externo de la precondición en cada transición. test_negative_observer distingue un auxiliar que ya ha generado el documento de otro que aún no lo ha hecho. Una prueba con un nombre correcto puede comenzar demasiado tarde. Limitar el aprendizaje a flujos con un acontecimiento vinculante y evaluar antes de promover.

Responsable editorial de adaptadores. test_transport comprueba pasos presentes en el JSON, mientras que una referencia a un archivo sería inaccesible para el participante sin herramientas. Conservar la distinción entre transporte y aplicación. No se promociona ningún aprendizaje automáticamente.

Para reanudar, verificar el índice de versión 1.0 y la ejecución de las pruebas del perfil, recuperar el expediente privado por base y candidato y conciliar el saldo antes de preparar una devolución.
