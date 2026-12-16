# ¿Cuánto cuesta el segundo problema de Odoo?

16 de diciembre de 2026. El trabajo recurrente de preparar dos módulos pequeños fue medible. Falta medir el coste de resolver un segundo defecto empresarial. El entorno y los datos de ambos ensayos fueron locales y sintéticos. La preparación del adaptador es inversión inicial.

## Demostración local sin inferencia

En este equipo, desde cualquier directorio, ejecutar en Bash o Zsh.

```bash
BUS=/home/Yasmany/src/agent-bus/.worktrees/codex/.venv/bin/agent-bus
PROYECTO=/home/Yasmany/odoo-reutilizable.r4QZ9VUr/demo_cajas
ENCARGO='En demo_cajas calcular el doble para tres cajas sin cambiar la firma'
"$BUS" --project "$PROYECTO" preparar-odoo
"$BUS" --project "$PROYECTO" resolver "$ENCARGO" --odoo --presupuesto 100000 --plan
"$BUS" --project "$PROYECTO" resolver "$ENCARGO" --odoo --presupuesto 100000 --comprobar
"$BUS" --project "$PROYECTO" ticket preparacion
```

`preparar-odoo` permite descubrir nombres técnicos. Si hay varios módulos, incluir uno en el encargo. El plan muestra alcance, archivos, presupuesto y sesión local. Comprobar crea bases efímeras y conserva un registro privado nuevo. La última consulta recupera el registro más reciente. Ninguno de estos comandos delega. Para un proyecto elegido y autorizado, omitir `--plan` y `--comprobar` en resolver para repetir la validación y abrir la confirmación interactiva. El estado, diff y evidencia se consultan con `ticket`, `ticket cambios` y `ticket detalle`. No aceptar los ensayos sintéticos.

| Medición | demo_tarifas | demo_cajas |
|---|---:|---:|
| Estructura | Módulo en raíz | Módulo anidado y dependencia local en otra carpeta |
| Plan completo, mediana de tres procesos | 1,007 s | 0,996 s |
| Verificación local de base, una ejecución | 16,20 s | 15,88 s |
| Mensaje productor, bytes con los textos medidos | 1.009 | 1.101 |
| Pruebas en instalación y actualización | 1 y 1 | 1 y 1 |
| Inferencia real | 0 | 0 |

Las mediciones de planificación incluyen arranque de CLI y consulta de sesión. Los segundos de comprobación miden la suite, no el trabajo humano. Los textos exactos están en los archivos .plan de evidencia. No hubo cambios del producto entre los dos módulos. El recorrido ordinario de demo_cajas con respuestas deterministas tardó 51,72 s desde el arranque del supervisor, además de la preparación. El caso sintético cambió la suma por el doble e incorporó una prueba. Pasaron 2 y 2 casos, la prueba anterior restaurada en ambas fases, Ruff y la verificación Git. No extrapolar tiempos de módulos mínimos al negocio.

## Qué se reutiliza y qué cuesta aún

- **Equipo.** Linux, bubblewrap, PostgreSQL 16, Community 18.0 limpio en ~/src/odoo/core y entorno Python en ~/.virtualenvs/v18. No se instalaron servicios. Hasta ahora un solo perfil general de Odoo 18. Claude Code debe reconocer una sesión local. El operador puede tener que renovar OAuth. En la última entrega Codex renovó la sesión local antes del despacho. El estado local no acredita cuota, vigencia remota ni acceso efectivo al modelo.
- **Producto.** f2e6e80 reutiliza el lector estático de manifiestos, el entorno sin red del piloto, roles separados, E4, Git y evidencias. La selección de módulos, dependencias locales transitivas, versión y pruebas vive en el adaptador. Los controles de inventario no se aplican automáticamente a otro negocio. No se importa el manifiesto durante el descubrimiento. La comprobación ejecuta código del módulo en aislamiento. Usar solo repositorios autorizados.
- **Ticket.** Se requiere Git limpio, manifiesto 18.0 explícito e instalable, implementación Python y pruebas tests/test_*.py. Se eligen hasta cinco fuentes y tres pruebas por nombre y alcance. Se ejecuta el módulo completo. Ante ambigüedad, dependencia ausente, exceso de contexto o base sin validar, detener antes de inferencia. Limitaciones actuales incluyen módulos sin pruebas, cambios XML, dependencias externas no instaladas y bases con pruebas rojas. El perfil no promete cubrirlos.
- **Presupuesto.** Banda inicial de 80.000–120.000 tokens nominales. Una producción y una revisión, reserva de 32.000 para revisar, treinta minutos y sin gasto automático por corrección. La cuota se conoce al retorno y puede excederse. El revisor recibe la base, el diff completo y los resultados. Se reserva espacio de al menos 30.000 bytes dentro del mensaje de 90.000. Los 100.000 del ejemplo no autorizan otro gasto.
- **Pendiente por negocio.** Describir resultado esperado, restricciones y ejemplos. El operador no necesita rangos ni scripts. Un oráculo independiente de negocio todavía exige conocimiento y trabajo adicional. El perfil no deduce reglas de aceptación de la conversación ni transfiere automáticamente datos entre proyectos. Para el segundo defecto medir por separado minutos de configuración, preparación humana, cambios en Agent Bus, creación del oráculo, consumo por rol, reintentos y tiempo hasta aceptación. El coste marginal incluye todo ese trabajo.

## Cierre del primer problema

El 16 de diciembre a las 09:38:56 de Santo Domingo, la CLI ejecutó `ticket aceptar` sobre ecf605b tras validar la resolución c2b4ddeaf171403b91a3604892bbbe40 y el árbol 38d832d3d460f5e1df114b66991392b4b93c63e8. La salida se cortó después de persistir la decisión. Un cliente nuevo confirmó el cierre. El destino privado continúa en 34bd88b. No se integró ni se publicó el módulo. Se verificaron las huellas anteriores.

| Intento | Tokens Claude | Aprendizaje |
|---|---:|---|
| [4ddbe88](odoo-salida.md) | 57.367 | El conflicto literal se bloqueaba, pero los espacios dobles desviaban 17 unidades |
| [345a177](odoo-devolucion.md) | 59.121 | Los apóstrofos y el prefiltro dejaban fuera candidatos. Sigue pendiente |
| [5ffb9cb](odoo-sucesor-resultado.md) | 50.939 | Índice por importación. Prueba defectuosa y coincidencia literal prematura. Revisor bloqueado por tamaño. Expediente bloqueado |
| [34bd88b → ecf605b](odoo-continuacion-resultado.md) | 54.211 | Corrección aislada de la prueba y unicidad tras normalizar. Aceptado |

Total de siete llamadas sin duplicar recibos, 221.638 tokens y 2,2703946 USD estimados por el cliente. No se conoce el coste marginal de Max, el tiempo humano total ni el coste de coordinación de Codex. No sumar el tiempo entre devoluciones como trabajo activo. El operador autorizó intentos, devoluciones y aceptación. Agent Bus gestionó despacho, pruebas, dictámenes, verificación y aviso. Codex preparó perfiles, contraejemplos, diagnóstico de nombres, corrección aislada de la prueba, selección de contexto y comprobación adicional de dos hojas. La conversación por sí sola no es una fuente recuperable por el producto. Los criterios y diagnósticos documentados sí lo son. No hay registro completo de deliberaciones ni de atención humana.

Desde f92e8da hasta 77e5a27 siete commits tocaron cinco ficheros del recorrido y adaptadores, con 1.104 inserciones y 46 eliminaciones netas del diff entre extremos. Incluye mejoras generales. El primer piloto fijaba bfa6455 y 345a177, dos rutas, 52 pruebas y un oráculo XLSX. El relevo fijaba 5ffb9cb, el árbol corregido, instrucciones por rol y siete rangos de fuente. [Recuperación](recuperacion-revision.md) resolvió el bloqueo de contexto y el resumen que contaba cero ante un error. [Continuidad](odoo-continuidad.md) preserva las causas para el siguiente participante.

La memoria persistente son expedientes, Git, informes, decisiones y regresiones. El contexto activo es la selección enviada a cada participante. La caché la contabiliza el proveedor. Entrada más caché del productor pasó de 21.937 a 20.351, diferencia 1.586. Salida de 29.002 a 8.264, diferencia 20.738. De los 22.324 tokens menos, 92,8955 % corresponden a salida. Hubo continuidad demostrada, sin estimación causal del ahorro.

Quedan abiertas NFKC, la referencia única cuando el nombre ambiguo excluye ese producto, la discrepancia del README y hacer permanente la comprobación de dos hojas.

## Recuperación separada

En demo_retorno un proceso salió con código 87 tras persistir la entrega y antes del revisor. Otro cliente consultó `ticket` y luego `ticket recuperar`. Recuperó el encargo, mandato, revisión, SHA 94f9b420290619a406070b104c1f5790a64ef02f, pruebas, 10 tokens simulados consumidos y 99.990 restantes. La reanudación explícita llamó solo al revisor. Se comprobaron el mismo inicio, presupuesto, revisión, implementación, diff y primer informe. El reloj siguió corriendo. El resultado de Git pasó. Proceso, Odoo, SQLite y Git reales. Transporte, importes y aviso simulados, con supervisor síncrono en el ensayo. No demuestra recuperación con proveedor real.

Para la prueba futura usar otro encargo desechable autorizado, detener al supervisor en la fase de revisión preparada antes de consumo incierto, consultar desde otro cliente y conciliar. Solo con autorización, saldo y plazo vigentes usar `ticket reanudar-revision --autorizar`. No repetir producción. Si la llamada ya pudo salir, no reintentar automáticamente.

Evidencia privada en ~/odoo-reutilizable.r4QZ9VUr. Manifiesto SHA-256 8b47543f2c861b36191a33f283458b5964c013b3675737b7c544f4e1dd0c74ad. H31 suspendido. ADR-004 Proposed.
