# ADR-011: Exponer San Camilo en Línea mediante Model Context Protocol

* **Estado:** Aceptado
* **Fecha:** 2026-11-29
* **Decisores:** Grupo 07 (Jhon Deyvis Cuyo Ccapa, Wilber Jesus Guerra Pilco y Diego Sebastian Santacruz Villa)

## Contexto

El [agente ReAct del Lab 10](010-sistema-agentico.md) consumía herramientas ligadas a su implementación. Queremos exponer las consultas, pruebas, decisiones de arquitectura y prompts una sola vez para que los consuman tanto ese agente como un host externo. Con un protocolo común, cada uno de los $N$ hosts y las $M$ fuentes integra una interfaz común, en lugar de implementar $N \times M$ adaptadores específicos.

## Alternativas consideradas

1. **Mantener el *function calling* embebido en cada agente:** conserva el diseño anterior, pero duplica adaptadores y contratos por host.
2. **Publicar una API REST directa:** permite consultas remotas, pero requiere convenciones adicionales de descubrimiento y uso de recursos y prompts en cada cliente.
3. **Servidor MCP propio con catálogo acotado (elegida):** publica los contratos de herramientas, recursos y prompts mediante un protocolo común.

## Decisión

- **Catálogo:** tres herramientas de lectura (`buscar_producto`, `pedidos_por_puesto` y `ejecutar_pruebas`) y una de escritura de solo creación (`registrar_pedido_borrador`). Dos recursos fijos exponen puestos y estados; una plantilla con número de tres dígitos expone ADR. Dos prompts ofrecen ofertas diarias y normalización de catálogo. El resumen de pedidos tiene salida estructurada `TypedDict` y reutiliza los cálculos del dominio.
- **Transporte y versión:** SDK Python `mcp>=2`, transporte local `stdio` y protocolo `2026-07-28`, observados en la [captura de E6](../../../agentes/mcp/protocolo.md). `server/discover` anuncia capacidades y las peticiones incluyen metadatos de protocolo en `_meta`. Streamable HTTP y OAuth quedan como decisiones futuras para un eventual despliegue remoto.
- **Límites y permisos:** el catálogo no expone borrado, sobrescritura deliberada, shell libre, credenciales ni base de datos de producción. Los borradores se guardan localmente. El servidor valida argumentos y URIs; el agente pide confirmación de escritura por defecto y el host aplica su propia política. Las anotaciones del servidor no son un control de acceso. La [auditoría de E7](../../../agentes/mcp/seguridad.md) revisa metadatos antes de considerar la conexión de terceros.

## Consecuencias

- El mismo servidor se consume desde el agente mediante `HerramientasMCP` sin cambios al núcleo ReAct y está configurado para VS Code. Quince pruebas MCP cubren contrato, integración local por `stdio` y auditoría sin LLM ni conexión externa.
- El catálogo tiene un costo de contexto: resumir las cuatro descripciones redujo la estimación de 954 a 857 tokens. Son caracteres divididos por cuatro, no un recuento del modelo.
- La política del cliente y las alertas del auditor complementan la revisión humana. En especial, una anotación de solo lectura y una auditoría sin hallazgos no demuestran el comportamiento de un servidor de terceros.
