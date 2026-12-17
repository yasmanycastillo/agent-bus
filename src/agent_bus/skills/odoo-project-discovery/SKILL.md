---
name: odoo-project-discovery
description: "Al abrir un proyecto Odoo o investigar un síntoma sin módulo conocido, identifica la versión, las dependencias y el recorrido real del dato."
---

# odoo-project-discovery

## Cuándo usarla

Al abrir un proyecto Odoo o investigar un síntoma sin módulo conocido, identifica la versión, las dependencias y el recorrido real del dato.

## Rol y contexto mínimo

Coordinador o investigador. Requiere copia autorizada, versión esperada, síntoma y límites del entorno.

## Procedimiento

1. Localiza manifiestos, rutas de addons y módulos anidados. Contrasta la versión con el entorno instalado y determina qué dependencias son locales, estándar o externas. No leas secretos ni vuelques configuración sensible.
2. Desde el flujo del usuario identifica modelos, extensiones, XML IDs, vistas heredadas, informes, acciones y pruebas. Busca personalizaciones que ya resuelvan una parte del requisito. Desambigua módulos homónimos por ruta y procedencia.
3. Identifica permisos, compañías, idioma, datos mínimos y herramientas para reproducir el problema. Usa una base efímera y datos sintéticos. Aísla comunicaciones externas.
4. Propón el conjunto mínimo de fuentes para cada participante. Vincula extractos a una revisión verificable y vuelve a obtenerlos si cambia la base. Si el rol no puede consultar el repositorio, solicita al adaptador los fragmentos faltantes.
5. Comprueba que el módulo seleccionado se instala y actualiza antes de atribuir fallos al candidato.

## Entrega y límites

Entrega mapa de dependencias, archivos relevantes, pruebas disponibles, línea base y bloqueos. Escala una versión incompatible o una dependencia empresarial ausente.
