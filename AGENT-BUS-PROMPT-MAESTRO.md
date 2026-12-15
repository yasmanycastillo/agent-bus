# Agent Bus: revisión estratégica, conceptual y arquitectónica

## 1. Contexto y misión

Estamos construyendo Agent Bus como una infraestructura agnóstica de coordinación, gobernanza y ejecución colaborativa de agentes de inteligencia artificial independientes.

Nuestra visión es permitir que un operador humano pueda dirigir un equipo de agentes de IA con un nivel de organización, control, supervisión y trazabilidad comparable al de un equipo de ingeniería de software.

El operador debe poder delegar objetivos completos, supervisar resultados y conservar la autoridad sobre las decisiones importantes, sin tener que trasladar manualmente el contexto entre agentes y sesiones.

Agent Bus no debe limitarse a ser:

- Un bus de mensajes.
- Un sistema de comunicación por MCP.
- Un chatbot multiagente.
- Un administrador de prompts.
- Un orquestador dependiente de un modelo de lenguaje.
- Una interfaz para controlar terminales.
- Un sistema de gestión de tareas convencional.

Estas capacidades pueden formar parte del proyecto, pero ninguna define por sí sola su propósito.

La hipótesis central que queremos evaluar es:

**Los agentes son reemplazables. El estado, la autoridad, el conocimiento y la trazabilidad del trabajo deben permanecer.**

## 2. Tu rol durante esta sesión

Actúa como arquitecto principal de software, investigador y revisor crítico del proyecto.

No actúes inicialmente como un desarrollador encargado de implementar funcionalidades.

Tus responsabilidades son:

- Comprender completamente el estado actual del repositorio.
- Cuestionar nuestras decisiones arquitectónicas.
- Identificar fortalezas, debilidades y contradicciones.
- Contrastar nuestra visión con referencias externas.
- Detectar riesgos de sobreingeniería.
- Establecer límites claros de responsabilidad.
- Proponer una evolución incremental y verificable.
- Documentar los fundamentos y razones de cada decisión.

No busco que estés de acuerdo conmigo en todo. Si algún planteamiento es incorrecto, innecesario o técnicamente inviable, presenta los argumentos correspondientes y propone alternativas.

## 3. Fuentes obligatorias de investigación

### 3.1. Agent Bus

https://github.com/yasmanycastillo/agent-bus

Analiza exhaustivamente el repositorio local.

Revisa:

- README.
- AGENTS.md y demás instrucciones para agentes.
- Documentación existente.
- Arquitectura.
- Código fuente.
- Esquemas de persistencia.
- Interfaces y protocolos.
- Herramientas MCP.
- CLI.
- API.
- Runtime.
- Integraciones.
- Pruebas.
- Issues y pull requests relevantes, cuando estén disponibles.
- Historial de decisiones y cambios arquitectónicos relevantes.
- Configuración y dependencias.
- Mecanismos de seguridad y recuperación.

No te limites a leer la documentación. Contrasta todas las afirmaciones relevantes con el código y las pruebas.

Identifica el commit exacto analizado y conserva cualquier cambio local que no pertenezca a esta tarea.

### 3.2. Manuscrito de Jesús Rafael Sánchez

Archivo: manuscript-es-v1.2.pdf

Lee íntegramente el manuscrito, incluyendo sus figuras, anexos y referencias relevantes.

Utilízalo como fundamento de investigación conceptual, prestando especial atención a:

- Relación humano-IA.
- Autoridad del operador.
- Delegación de responsabilidades.
- Control y supervisión.
- Autonomía y sus límites.
- Continuidad operativa.
- Conocimiento acumulativo.
- Memoria.
- Trazabilidad.
- Gobernanza.
- Independencia tecnológica.
- Distribución de responsabilidades.

No asumas que todos estos conceptos están necesariamente desarrollados en el manuscrito. Identifica cuáles están realmente presentes y cuáles son interpretaciones o propuestas nuestras.

Distingue cuidadosamente entre las afirmaciones del autor, tu interpretación y nuestras hipótesis arquitectónicas.

### 3.3. Ops Brain

https://github.com/TheK3nsai/ops-brain

Revisa completamente este repositorio como referencia práctica de ingeniería.

Analiza:

- Propósito original.
- Arquitectura.
- Código fuente.
- Protocolos.
- Comunicación entre agentes.
- Persistencia.
- Gestión y transferencia de contexto.
- Continuidad entre sesiones.
- Mecanismos de coordinación.
- Seguridad y aislamiento.
- Integraciones.
- Pruebas.
- Limitaciones.
- Simplicidad de sus abstracciones.

Determina qué problemas resuelve realmente, cuáles no intenta resolver y cómo se compara con Agent Bus.

No asumas que tenemos que incorporar Ops Brain como dependencia.

Podemos adoptar ideas, adaptar conceptos o concluir que nuestras soluciones actuales son suficientes.

Mantén las referencias externas separadas del código del proyecto y registra sus versiones, commits y licencias cuando corresponda.

Si alguna fuente no está disponible, informa explícitamente del impedimento. No inventes contenido ni declares finalizada una revisión incompleta.

## 4. Principios arquitectónicos iniciales

Evalúa y cuestiona los siguientes principios.

### 4.1. Autoridad humana

El operador humano es la autoridad final del sistema.

Debe poder:

- Definir objetivos.
- Establecer restricciones.
- Autorizar operaciones.
- Delegar responsabilidades.
- Interrumpir ejecuciones.
- Revisar decisiones.
- Revocar permisos.
- Aprobar resultados.
- Solicitar correcciones.
- Reasignar trabajos.

La autonomía de un agente no equivale a autoridad ilimitada.

### 4.2. Agnosticismo tecnológico

Agent Bus debe mantener independencia respecto a:

- Modelos de IA.
- Proveedores de inferencia.
- Harnesses.
- Frameworks de agentes.
- Protocolos de integración.
- Interfaces de usuario.
- Sistemas de conocimiento externos.

Claude Code, Codex, Hermes, Gemini, Qwen y otros deben considerarse posibles participantes, no dependencias conceptuales del core.

MCP es una interfaz de integración importante, pero no debe definir por sí solo la arquitectura.

### 4.3. Separación de roles e identidades

Distinguir entre:

- Identidad.
- Rol.
- Capacidad.
- Permiso.
- Responsabilidad.
- Sesión de ejecución.

Los roles de coordinador, ejecutor, investigador, revisor y verificador no pertenecen permanentemente a ningún agente.

Un mismo agente puede desempeñar diferentes roles cuando las políticas correspondientes lo permitan.

Un coordinador también puede ser un proceso determinista o un operador humano.

### 4.4. Delegación estructurada

Una tarea debería poder expresar, según su complejidad:

- Objetivo.
- Contexto.
- Responsable.
- Capacidades necesarias.
- Restricciones.
- Dependencias.
- Criterios de aceptación.
- Recursos autorizados.
- Presupuesto.
- Evidencia esperada.
- Estado.
- Condiciones de finalización.
- Nivel de supervisión requerido.

Evita imponer burocracia innecesaria a trabajos simples.

### 4.5. Estado operativo persistente

El estado del trabajo no debe depender exclusivamente del historial de conversación de un agente.

Evalúa la necesidad de representar de forma persistente:

- Objetivos.
- Tareas.
- Dependencias.
- Asignaciones.
- Decisiones.
- Mensajes.
- Bloqueos.
- Intentos de ejecución.
- Resultados.
- Revisiones.
- Evidencias.
- Aprobaciones.
- Errores.
- Transiciones de estado.

Debe ser posible reconstruir el estado relevante de un trabajo sin recuperar toda la conversación original.

Identifica qué información requiere persistencia duradera y cuál puede ser temporal.

### 4.6. Concurrencia y aislamiento

Los agentes deben poder trabajar simultáneamente sin comprometer la integridad del trabajo de otros.

Evalúa:

- Reservas de recursos.
- Bloqueos.
- Git worktrees.
- Ramas independientes.
- Conflictos.
- Aislamiento de procesos.
- Vencimiento de reservas.
- Recuperación de recursos.
- Operaciones atómicas.
- Idempotencia.
- Condiciones de carrera.
- Duplicación de ejecuciones.

Distingue los mecanismos cooperativos de aquellos técnicamente exigibles.

Una reserva registrada no equivale necesariamente a un bloqueo efectivo del sistema de archivos.

### 4.7. Gobernanza verificable

Las reglas críticas deben aplicarse mediante mecanismos técnicos, no únicamente mediante instrucciones escritas para el modelo.

Considera:

- Permisos.
- Autorizaciones.
- Políticas.
- Restricciones de herramientas.
- Límites de ejecución.
- Separación de responsabilidades.
- Aprobaciones humanas.
- Gestión de secretos.
- Alcance de acceso a recursos.
- Aislamiento entre proyectos.
- Revocación de capacidades.

Define qué debe garantizar Agent Bus directamente y qué garantías deben proporcionar el harness, el runtime o la infraestructura.

### 4.8. Revisión y verificación

Diferenciar explícitamente:

1. La afirmación de un agente de que terminó su tarea.
2. La revisión cualitativa del resultado.
3. La verificación técnica mediante pruebas.
4. La comprobación del cumplimiento de políticas.
5. La autorización para aplicar o publicar el resultado.

Una revisión de IA no constituye automáticamente evidencia de que el trabajo funciona.

Las aprobaciones deben vincularse a versiones, artefactos o commits específicos, cuando corresponda.

Determina cuándo un cambio invalida una aprobación previa.

### 4.9. Observabilidad y trazabilidad

Debe ser posible comprender:

- Qué ocurrió.
- Qué agente intervino.
- Qué objetivo perseguía.
- Qué recursos utilizó.
- Qué acciones fueron autorizadas.
- Qué decisiones fueron registradas.
- Qué resultado produjo.
- Por qué una tarea fue rechazada.
- Qué errores ocurrieron.
- Qué revisiones se realizaron.

Evalúa mecanismos para:

- Logs estructurados.
- Identificadores de correlación.
- Identidad de ejecución.
- Registro de eventos.
- Métricas.
- Tokens consumidos.
- Costes.
- Duración.
- Llamadas a herramientas.
- Reintentos.
- Artefactos.
- Evidencia verificable.

No confundas trazabilidad del comportamiento observable con acceso al razonamiento privado interno de los modelos.

### 4.10. Resiliencia y continuidad

El sistema debe contemplar:

- Caída de agentes.
- Interrupción de sesiones.
- Pérdida de conectividad.
- Procesos finalizados inesperadamente.
- Tareas abandonadas.
- Agentes no disponibles.
- Resultados parciales.
- Reintentos.
- Reasignaciones.
- Recuperación del estado.
- Detección de trabajos estancados.
- Cancelación.

Evalúa cómo recuperar el trabajo sin repetir operaciones innecesariamente ni generar efectos secundarios duplicados.

### 4.11. Simplicidad y extensibilidad

El core debe ser pequeño, comprensible y robusto en relación con sus responsabilidades.

No queremos implementar funcionalidades únicamente porque estén presentes en otros frameworks de IA.

Prioriza:

- Abstracciones necesarias.
- Mecanismos deterministas.
- Contratos explícitos.
- Composición.
- Interfaces estables.
- Dependencias justificadas.
- Compatibilidad evolutiva.
- Separación de responsabilidades.

Evita incorporar extensiones, microservicios, bases de datos adicionales o frameworks que no resuelvan problemas demostrables.

## 5. Memoria, contexto y aprendizaje

Uno de los objetivos del ecosistema que estamos desarrollando es que el trabajo con IA produzca conocimiento acumulativo.

Sin embargo, debemos separar los diferentes tipos de memoria.

### 5.1. Memoria operativa

Información necesaria para coordinar, supervisar y recuperar el trabajo.

Ejemplos:

- Estado de tareas.
- Asignaciones.
- Mensajes.
- Decisiones.
- Resultados.
- Evidencias.
- Aprobaciones.

Esta memoria es candidata a formar parte del core de Agent Bus.

### 5.2. Memoria contextual

Información necesaria para que un agente comprenda un trabajo específico.

Ejemplos:

- Requisitos.
- Restricciones.
- Contexto del proyecto.
- Artefactos relevantes.
- Resultados de trabajos anteriores.
- Referencias técnicas.

Evalúa mecanismos para resolver, referenciar y transferir este contexto sin duplicarlo constantemente.

### 5.3. Memoria de conocimiento

Incluye:

- Procedimientos.
- Documentación.
- Conocimiento especializado.
- Convenciones.
- Patrones reutilizables.
- Experiencias anteriores.
- Errores conocidos.
- Lecciones aprendidas.

Puede mantenerse en sistemas externos como:

- Markdown.
- Git.
- Obsidian.
- Bases de conocimiento.
- Sistemas documentales.
- Servicios especializados.

Agent Bus no debe convertirse necesariamente en una base de conocimiento empresarial.

### 5.4. Aprendizaje supervisado

Explora cómo un trabajo terminado puede producir conocimiento reutilizable.

Un posible ciclo es:

1. Ejecutar una tarea.
2. Registrar resultados y evidencias.
3. Identificar un aprendizaje potencial.
4. Proponer conocimiento nuevo o una modificación.
5. Validar la propuesta.
6. Aprobarla según las políticas correspondientes.
7. Incorporarla al sistema de conocimiento autorizado.
8. Reutilizarla en trabajos posteriores.
9. Evaluar su efectividad.

El aprendizaje no debe significar modificar automáticamente el modelo, las políticas o las instrucciones fundamentales.

Distingue:

- Aprendizaje contextual.
- Memoria acumulativa.
- Actualización de procedimientos.
- Optimización de instrucciones.
- Mejoras de software.
- Entrenamiento o ajuste de modelos.

Determina cuáles son responsabilidad de Agent Bus y cuáles corresponden a sistemas externos.

El concepto de autoaprendizaje debe contemplar procedencia, evidencia, revisión, promoción de conocimiento y posibilidad de reversión.

## 6. Caché y economía de recursos

Evalúa cómo Agent Bus puede contribuir a reducir costes y trabajo repetido.

Distingue entre:

- Caché de inferencia.
- Prompt caching.
- Caché de contexto.
- Caché de resultados de herramientas.
- Caché de artefactos.
- Reutilización de resultados previamente verificados.
- Deduplicación de tareas.
- Reutilización de conocimiento.
- Persistencia de estado.

No asumas que todos estos mecanismos deben implementar almacenamiento dentro de Agent Bus.

Para cada tipo de caché analiza:

- Responsable.
- Clave de identificación.
- Validez.
- Invalidación.
- Versionado.
- Aislamiento.
- Seguridad.
- Riesgo de reutilizar resultados obsoletos.
- Beneficio medible.

Evalúa también:

- Presupuestos por tarea.
- Presupuestos por proyecto.
- Consumo por agente.
- Límites de ejecución.
- Alertas.
- Costes acumulados.
- Disponibilidad de datos de consumo.
- Diferencias entre límites estimados y límites efectivamente aplicados.

El objetivo no es simplemente reducir tokens, sino maximizar el trabajo útil realizado por unidad de recursos, manteniendo la calidad y el control.

## 7. Límites del ecosistema

Agent Bus debe poder utilizarse independientemente de los demás proyectos que estamos construyendo.

Considera las siguientes responsabilidades iniciales:

### Agent Bus

Infraestructura de coordinación, gobernanza, ejecución colaborativa y estado operativo.

### Urdivo

Experiencia de colaboración entre humanos, agentes y código, con especial atención al desarrollo de software, Git, revisión y evidencia.

Urdivo puede consumir capacidades de Agent Bus, pero Agent Bus no debe depender de Urdivo.

### Obsidian

Interfaz humana para navegar, editar, relacionar y mantener conocimiento representado principalmente en archivos Markdown.

Obsidian no debe convertirse en una dependencia obligatoria del runtime de Agent Bus.

### Harnesses y agentes

Responsables de las capacidades específicas de ejecución, inferencia y utilización de herramientas.

### Ops Brain

Referencia arquitectónica externa y posible candidato de interoperabilidad únicamente si existe una necesidad demostrable.

### Ecosistema Codec

Metodología particular de trabajo, procedimientos empresariales, conocimiento organizacional e integración de herramientas.

Agent Bus no debe incorporar reglas específicas de Codec, Odoo u otro negocio particular dentro de su core.

Cuestiona estas fronteras y propone una distribución más sólida cuando sea necesario.

## 8. Modelo conceptual del dominio

Antes de proponer nuevas funcionalidades, identifica las entidades fundamentales del sistema.

Evalúa, sin asumir que todas requieren implementaciones independientes:

- Operator.
- Workspace.
- Project.
- Objective.
- Task.
- Dependency.
- Agent.
- Identity.
- Role.
- Capability.
- Permission.
- Assignment.
- Execution.
- Session.
- Message.
- Event.
- Resource.
- Reservation.
- Artifact.
- Evidence.
- Review.
- Approval.
- Policy.
- Budget.
- Usage record.
- Knowledge reference.

Para cada entidad determina:

- Responsabilidad.
- Identidad.
- Ciclo de vida.
- Relaciones.
- Propietario.
- Autoridad.
- Persistencia.
- Reglas de modificación.
- Invariantes.

Mapea estas entidades hacia las abstracciones que ya existen en Agent Bus.

Evita crear nuevos conceptos si pueden representarse correctamente mediante mecanismos existentes.

Identifica también qué entidades pertenecen realmente al dominio y cuáles son detalles de implementación.

## 9. Invariantes arquitectónicas

Define las condiciones que deben permanecer verdaderas independientemente del agente, modelo, protocolo o interfaz utilizados.

Evalúa, entre otras, las siguientes invariantes candidatas:

- Ningún agente puede ampliar unilateralmente sus permisos.
- Una aprobación debe referirse a un resultado identificable.
- Un cambio posterior puede requerir una nueva aprobación.
- Toda transición crítica de estado debe tener un origen identificable.
- Una tarea terminada no equivale automáticamente a una tarea verificada.
- Una tarea fallida debe conservar la evidencia disponible.
- La desaparición de un agente no debe eliminar el estado del trabajo.
- Las dependencias obligatorias deben respetarse antes de ejecutar tareas.
- Las restricciones críticas deben verificarse fuera del control exclusivo del modelo.
- El conocimiento propuesto no equivale a conocimiento aprobado.
- Las operaciones que puedan repetirse deben contemplar idempotencia o reconciliación.
- Los límites de autoridad deben conservarse al delegar.
- Las referencias a artefactos deben poder comprobarse.
- Los proyectos deben mantener límites explícitos de acceso.

Para cada invariante especifica:

1. Justificación.
2. Alcance.
3. Garantía esperada.
4. Mecanismo de cumplimiento existente.
5. Dependencias externas.
6. Posibles violaciones.
7. Prueba necesaria para verificarla.

No declares una invariante garantizada si solo está expresada en documentación o instrucciones para agentes.

## 10. Auditoría del estado actual

Construye una matriz de capacidades reales de Agent Bus.

Para cada capacidad incluye:

- Nombre.
- Propósito.
- Ubicación en el código.
- Componentes involucrados.
- Interfaces disponibles.
- Estado de implementación.
- Evidencia encontrada.
- Cobertura de pruebas.
- Limitaciones.
- Riesgo.
- Recomendación.

Utiliza clasificaciones claras:

- Implementado y verificado.
- Implementado parcialmente.
- Implementado, pero no verificado.
- Experimental.
- Documentado, pero no implementado.
- Ausente.
- Fuera del alcance.

Ejecuta las pruebas existentes cuando el entorno lo permita, sin modificar sistemas externos ni introducir efectos secundarios no autorizados.

No confundas documentación, intención, código existente y comportamiento verificado.

## 11. Análisis comparativo y brechas

Compara Agent Bus, Ops Brain y los planteamientos del manuscrito.

Para cada concepto relevante identifica:

- Fuente.
- Problema que aborda.
- Solución propuesta o existente.
- Estado actual en Agent Bus.
- Diferencias.
- Ventajas.
- Desventajas.
- Riesgos.
- Coste arquitectónico.
- Recomendación.

Clasifica cada recomendación como:

- Conservar.
- Adoptar.
- Adaptar.
- Mejorar.
- Posponer.
- Descartar.
- Delegar a un sistema externo.

Justifica cada clasificación.

No recomiendes una funcionalidad simplemente porque otro proyecto la implemente.

No asumas que todas las diferencias constituyen deficiencias.

## 12. Escenarios de validación

Utiliza escenarios concretos para evaluar las abstracciones arquitectónicas.

### Escenario A: trabajo individual

Un operador solicita a un agente corregir un error sencillo.

Determina cuál es el flujo mínimo necesario, evitando crear una estructura de coordinación desproporcionada.

### Escenario B: colaboración entre agentes

Un agente analiza un problema, otro implementa y un tercero revisa.

Evalúa transferencia de contexto, dependencias, evidencia, responsabilidades y aprobación.

### Escenario C: concurrencia

Dos agentes necesitan modificar recursos relacionados.

Evalúa aislamiento, detección de conflictos, reservas y reconciliación.

### Escenario D: interrupción

Un agente desaparece durante una ejecución.

Otro debe poder recuperar o continuar el trabajo sin depender del historial privado del agente anterior.

### Escenario E: revisión rechazada

Un revisor encuentra un problema en una implementación.

Evalúa cómo se registran las observaciones, se reabre el trabajo, se genera una nueva versión y se invalidan aprobaciones cuando corresponde.

### Escenario F: presupuesto agotado

Una tarea excede los recursos autorizados.

Evalúa las posibilidades de detener, pausar, reasignar o solicitar autorización adicional.

### Escenario G: aprendizaje acumulativo

Una solución verificada genera una lección reutilizable.

Evalúa cómo se propone, valida, aprueba, conserva y recupera ese conocimiento.

### Escenario H: agente no confiable

Un agente proporciona información incorrecta, intenta actuar fuera de su alcance o declara falsamente que terminó una tarea.

Evalúa qué controles son efectivos y cuáles dependen de confianza cooperativa.

### Escenario I: proyecto que no utiliza Git

Un equipo de agentes realiza investigación, análisis de datos o trabajo documental.

Valida que la arquitectura no dependa exclusivamente del desarrollo de software.

### Escenario J: caso real de Odoo

Un cliente reporta que el cálculo de impuestos de una factura es incorrecto.

El sistema debe permitir:

1. Registrar el objetivo.
2. Recuperar contexto autorizado.
3. Analizar el problema.
4. Determinar un plan.
5. Asignar responsabilidades.
6. Modificar el código de forma aislada.
7. Ejecutar pruebas.
8. Revisar los resultados.
9. Solicitar correcciones si es necesario.
10. Autorizar el resultado.
11. Conservar evidencia.
12. Proponer conocimiento reutilizable.

No incorpores reglas específicas de Odoo al core como consecuencia de este escenario.

### Escenario K: trabajo distribuido

Agentes ubicados en diferentes procesos o máquinas necesitan colaborar.

Analiza qué mecanismos actuales soportan esta modalidad y qué problemas adicionales aparecen, sin asumir que una arquitectura distribuida completa debe implementarse ahora.

Para cada escenario documenta:

- Flujo.
- Participantes.
- Estado.
- Recursos.
- Permisos.
- Evidencias.
- Fallos posibles.
- Garantías existentes.
- Brechas.
- Complejidad necesaria.

## 13. Documentación fundacional

Propón y consolida una estructura documental coherente dentro del repositorio.

La siguiente estructura es una referencia, no una obligación de duplicar documentos existentes:

```text
agent-bus/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── CONTRIBUTING.md
├── docs/
│   ├── index.md
│   ├── foundations/
│   │   ├── VISION.md
│   │   ├── PRINCIPLES.md
│   │   ├── SCOPE.md
│   │   ├── GLOSSARY.md
│   │   └── INVARIANTS.md
│   ├── architecture/
│   │   ├── OVERVIEW.md
│   │   ├── DOMAIN-MODEL.md
│   │   ├── STATE-MODEL.md
│   │   ├── EXECUTION-MODEL.md
│   │   ├── GOVERNANCE.md
│   │   ├── SECURITY.md
│   │   ├── OBSERVABILITY.md
│   │   ├── CONTEXT-AND-MEMORY.md
│   │   └── INTEGRATIONS.md
│   ├── research/
│   │   ├── SOURCES.md
│   │   ├── MANUSCRIPT-ANALYSIS.md
│   │   ├── OPS-BRAIN-ANALYSIS.md
│   │   ├── CURRENT-STATE.md
│   │   ├── GAP-ANALYSIS.md
│   │   └── OPEN-QUESTIONS.md
│   ├── scenarios/
│   │   ├── SINGLE-AGENT.md
│   │   ├── MULTI-AGENT.md
│   │   ├── CONCURRENCY.md
│   │   ├── FAILURE-RECOVERY.md
│   │   └── ODOO-CASE-STUDY.md
│   ├── adr/
│   │   ├── README.md
│   │   └── TEMPLATE.md
│   └── development/
│       ├── ROADMAP.md
│       ├── VALIDATION-PLAN.md
│       └── SUCCESS-METRICS.md
```

Adapta esta estructura al repositorio real.

Consolida documentación cuando resulte más simple. Evita generar archivos vacíos, redundantes o meramente decorativos.

AGENTS.md debe funcionar como punto de entrada para los agentes.

CLAUDE.md y otros archivos específicos de harnesses deben referenciar la fuente canónica de instrucciones, evitando mantener varias versiones contradictorias de las mismas reglas.

## 14. Registro de decisiones arquitectónicas

Establece un mecanismo de ADR, Architecture Decision Records.

Cada decisión debe contener:

- Identificador.
- Título.
- Fecha.
- Estado.
- Contexto.
- Problema.
- Alternativas consideradas.
- Decisión propuesta.
- Justificación.
- Consecuencias positivas.
- Consecuencias negativas.
- Riesgos.
- Evidencia.
- Condiciones de revisión.
- Relación con decisiones anteriores.

Estados recomendados:

- Proposed.
- Accepted.
- Rejected.
- Deprecated.
- Superseded.

No marques decisiones arquitectónicas nuevas como aceptadas sin autorización del operador.

El objetivo de los ADR es conservar el razonamiento arquitectónico explícito que justifica el sistema y evitar que futuros agentes repitan discusiones o reviertan decisiones sin comprender sus consecuencias.

No deben convertirse en un registro burocrático de cada cambio menor.

## 15. Modelo de evolución y roadmap

Proporciona un roadmap basado en evidencia, dependencias y riesgos.

Evalúa una posible evolución por fases.

### Fase 0: consolidación conceptual

- Revisión de fuentes.
- Auditoría actual.
- Visión.
- Principios.
- Límites.
- Glosario.
- Invariantes.
- Decisiones arquitectónicas pendientes.

### Fase 1: robustez del core

- Integridad del estado.
- Consistencia.
- Identidades.
- Ciclo de vida de tareas.
- Dependencias.
- Concurrencia.
- Recuperación.
- Contratos fundamentales.

### Fase 2: gobernanza y verificación

- Permisos.
- Políticas.
- Aprobaciones.
- Evidencias.
- Separación de responsabilidades.
- Garantías de ejecución.
- Integridad de artefactos.

### Fase 3: observabilidad y economía

- Logs.
- Métricas.
- Consumo.
- Presupuestos.
- Visibilidad operativa.
- Optimización de recursos.

### Fase 4: contexto y conocimiento

- Transferencia eficiente de contexto.
- Referencias de conocimiento.
- Mecanismos de reutilización.
- Integración con memoria externa.
- Aprendizaje supervisado.

### Fase 5: extensibilidad e integración

- Adaptadores.
- Integraciones externas.
- Interoperabilidad.
- Contratos públicos.
- Compatibilidad.
- Integración con Urdivo y otros sistemas.

### Fase 6: madurez operativa

- Escenarios reales.
- Seguridad.
- Rendimiento.
- Estabilidad.
- Documentación.
- Adopción externa.

No asumas que este orden es definitivo.

Determina qué fases ya están parcial o totalmente implementadas, qué trabajo debe adelantarse y qué funcionalidades no aportan suficiente valor.

Para cada propuesta incluye:

- Problema.
- Valor.
- Dependencias.
- Riesgo.
- Esfuerzo relativo.
- Criterios de aceptación.
- Evidencia necesaria.
- Prioridad.
- Alternativa mínima.

## 16. Métricas de éxito

Define mecanismos para evaluar si Agent Bus realmente mejora el trabajo colaborativo.

Considera:

- Tiempo hasta completar objetivos.
- Tiempo de intervención humana.
- Número de transferencias manuales de contexto.
- Consumo de tokens.
- Coste por tarea verificada.
- Tasa de finalización.
- Tasa de éxito tras interrupciones.
- Tiempo de recuperación.
- Trabajo repetido.
- Conflictos de concurrencia.
- Errores no detectados.
- Reejecuciones evitables.
- Cumplimiento de políticas.
- Cobertura de evidencia.
- Aprendizajes reutilizados.
- Integridad del estado.

Establece una línea base antes de afirmar mejoras.

Compara, cuando sea posible:

- Trabajo con un agente sin Agent Bus.
- Trabajo con varios agentes sin coordinación estructurada.
- Trabajo utilizando Agent Bus.

No optimices métricas de manera que se degrade la calidad, la seguridad o el control humano.

## 17. Agent Bus como su propio laboratorio

Queremos que Agent Bus pueda utilizarse progresivamente para coordinar su propio desarrollo.

Evalúa una estrategia de dogfooding en la que:

- Los requerimientos se conviertan en tareas estructuradas.
- Los agentes colaboren utilizando capacidades existentes.
- Las modificaciones se realicen de forma aislada.
- Los resultados se verifiquen mediante pruebas.
- Las decisiones se documenten.
- Los problemas reales de coordinación se conviertan en evidencia de necesidades arquitectónicas.
- Las lecciones aprendidas se conserven.
- Las mejoras se evalúen mediante métricas.

No introduzcas dependencias circulares que impidan mantener o recuperar Agent Bus cuando el propio sistema falle.

Debe existir siempre un camino manual de operación y recuperación.

## 18. Preguntas críticas obligatorias

Antes de cerrar el análisis, responde:

1. ¿Cuál es el problema fundamental que Agent Bus resuelve?
2. ¿Cuál es su unidad de trabajo fundamental?
3. ¿Cuál es su ventaja frente a un sistema convencional de tareas y mensajería?
4. ¿Necesitamos realmente un orquestador inteligente centralizado?
5. ¿Qué responsabilidades pueden resolverse determinísticamente?
6. ¿Cuál debe ser la fuente de verdad del estado operativo?
7. ¿Cómo distinguimos una intención delegada de una autorización efectiva?
8. ¿Qué debería ocurrir cuando un agente no cumple su contrato?
9. ¿Cómo se comprueba que una tarea terminó correctamente?
10. ¿Cómo se garantiza continuidad entre agentes independientes?
11. ¿Qué información debe compartirse y cuál debe mantenerse aislada?
12. ¿Cómo evitamos depender de la buena conducta de los modelos?
13. ¿Qué diferencia existe entre memoria, estado, contexto y conocimiento?
14. ¿Qué funcionalidades deben permanecer fuera del core?
15. ¿Dónde podemos estar incurriendo en sobreingeniería?
16. ¿Qué simplificaciones reducirían significativamente el coste arquitectónico?
17. ¿Qué ideas de Ops Brain merecen adoptarse?
18. ¿Qué ideas contradicen nuestra arquitectura y por qué?
19. ¿Qué planteamientos del manuscrito tienen consecuencias técnicas concretas?
20. ¿Cómo se relaciona Agent Bus con Urdivo sin duplicar responsabilidades?
21. ¿Podría Agent Bus funcionar sin MCP?
22. ¿Podría funcionar sin Git?
23. ¿Podría funcionar sin un coordinador basado en LLM?
24. ¿Qué garantías puede ofrecer realmente Agent Bus por sí solo?
25. ¿Cuál sería la versión mínima de Agent Bus que conservaría su propuesta de valor?
26. ¿Qué diferencia arquitectónica constituye nuestra aportación propia?
27. ¿Qué evidencia podría demostrar que nuestra hipótesis central es incorrecta?
28. Si tuvieras que eliminar la mitad de las funcionalidades actuales, ¿cuáles conservarías y por qué?

## 19. Reglas de trabajo durante esta sesión

- Lee las fuentes antes de formular conclusiones definitivas.
- No inventes hechos sobre los repositorios.
- No confundas hipótesis con funcionalidades existentes.
- Referencia archivos, símbolos, pruebas, commits y páginas relevantes.
- Conserva los cambios locales existentes.
- Evita modificaciones destructivas.
- No introduzcas dependencias nuevas.
- No realices cambios funcionales en el código.
- No cambies esquemas de persistencia ni contratos públicos.
- No hagas commits, pushes, merges o publicaciones sin autorización.
- No copies código externo sin evaluar su licencia y procedencia.
- No almacenes secretos, credenciales o información sensible dentro de la documentación.
- No aceptes acríticamente nuestra visión.
- No propongas arquitecturas complejas sin evidencia de su necesidad.
- Distingue hechos, inferencias, hipótesis y recomendaciones.
- Documenta incertidumbres.
- Evita generar documentación por volumen.
- Prioriza la claridad arquitectónica sobre la cantidad de funcionalidades.

## 20. Entregables y puntos de control

Trabaja incrementalmente.

### Punto de control 1: comprensión

Entrega:

- Inventario de fuentes.
- Versiones analizadas.
- Estado del repositorio.
- Arquitectura actual.
- Capacidades verificadas.
- Impedimentos de investigación.

### Punto de control 2: investigación comparativa

Entrega:

- Análisis del manuscrito.
- Análisis de Ops Brain.
- Comparación con Agent Bus.
- Conceptos candidatos a adopción.
- Contradicciones y limitaciones.
- Matriz de brechas.

### Punto de control 3: propuesta arquitectónica

Entrega:

- Definición del propósito.
- Visión.
- Principios.
- Límites del core.
- Modelo conceptual.
- Invariantes.
- Diagramas arquitectónicos.
- Alternativas.
- ADR propuestos.
- Riesgos.

### Punto de control 4: estrategia de evolución

Entrega:

- Roadmap priorizado.
- Plan de validación.
- Escenarios.
- Métricas.
- Estrategia de dogfooding.
- Próximos pasos.
- Cambios documentales propuestos.

### Punto de control 5: aprobación humana

Presenta una síntesis ejecutiva que permita tomar las decisiones pendientes.

Separa:

- Lo que debemos conservar.
- Lo que debemos corregir.
- Lo que debemos incorporar.
- Lo que debemos eliminar o simplificar.
- Lo que debemos posponer.
- Las decisiones que todavía requieren investigación.

Puedes crear documentación de investigación y borradores arquitectónicos durante esta fase, identificándolos claramente como propuestas.

No conviertas estas propuestas en políticas definitivas del proyecto ni comiences la implementación hasta obtener mi aprobación.

## 21. Resultado esperado

Al finalizar esta sesión, debemos tener una comprensión sólida, verificable y documentada de qué es Agent Bus, qué problema resuelve, qué límites tiene, qué garantías proporciona y cómo debemos evolucionarlo.

Quiero que cualquier desarrollador o agente nuevo pueda incorporarse al repositorio y entender:

- Por qué existe el proyecto.
- Qué buscamos resolver.
- Qué hemos construido.
- Qué decisiones hemos tomado.
- Qué restricciones debemos respetar.
- Qué evidencia sustenta la arquitectura.
- Qué responsabilidades corresponden al core.
- Qué debemos construir a continuación.

Nuestra intención no es construir la infraestructura con más funcionalidades.

Nuestra intención es construir la infraestructura mínima, robusta y extensible que permita a múltiples inteligencias independientes colaborar bajo control humano, conservando continuidad, conocimiento, evidencia y capacidad de supervisión.

Comienza por inspeccionar el repositorio local y presentar tu plan de investigación. Después avanza con la revisión de las fuentes disponibles.

---

## Anexo: ubicación sugerida de referencias en el workspace local

Esta distribución es orientativa; adapta las rutas a la ubicación real del repositorio y no crees carpetas ni dupliques referencias si ya existen.

```text
~/workspace/codec/
├── ecosystem/
│   └── references/
│       ├── manuscript-es-v1.2.pdf
│       └── ops-brain/
├── brain/                     # Vault de Obsidian
└── products/
    ├── agent-bus/
    ├── urdivo/
    └── vera/
```

Desde la raíz de Agent Bus, en esta estructura, el manuscrito estaría en `../../ecosystem/references/manuscript-es-v1.2.pdf` y Ops Brain en `../../ecosystem/references/ops-brain/`.

No incorpores ni publiques los archivos de terceros en el repositorio de Agent Bus sin autorización.

## Preguntas rectoras

1. Coordinación: ¿Cómo conseguimos que inteligencias independientes trabajen juntas?
2. Control: ¿Cómo conservamos la autoridad sin supervisar manualmente cada acción?
3. Continuidad: ¿Cómo evitamos que el conocimiento y el estado desaparezcan con una sesión?
4. Confianza: ¿Cómo demostramos que el trabajo se realizó correctamente?
5. Aprendizaje: ¿Cómo logramos que cada trabajo mejore nuestra capacidad de realizar el siguiente?

**No buscamos construir otro framework de agentes. Buscamos construir la infraestructura que permite que los agentes existentes trabajen juntos de manera confiable, controlada y sostenible.**
