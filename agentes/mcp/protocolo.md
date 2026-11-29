# Análisis de JSON-RPC y costo de contexto — San Camilo en Línea (E6)

## Métricas

| Métrica | E4 archivado | Antes (repetición) | E6 optimizado | Δ frente a la repetición |
| :--- | ---: | ---: | ---: | ---: |
| Mensajes JSON-RPC | 14 | 14 | 14 | 0 |
| Volumen (bytes) | 9053 | 9040 | 8649 | −391 |
| Catálogo `tools/list` (tokens aproximados) | 954 | 954 | 857 | −97 (−10,2 %) |
| `server/discover` (ms) | 1178,70 | 1565,61 | 1240,25 | −325,36 |
| `tools/list` (ms) | 3,28 | 7,15 | 7,84 | +0,69 |
| `resources/read` (ms) | 2,41 | 4,36 | 4,12 | −0,24 |
| `tools/call` (media, ms) | 2,46 | 10,49 | 6,18 | −4,31 |

La base archivada proviene de E4. Las dos repeticiones usaron SDK `mcp` 2.3.0, el mismo intérprete y copias temporales limpias. El volumen suma los bytes de cada línea transmitida; la estimación del catálogo divide entre cuatro los caracteres del arreglo `tools` serializado. No es una medición con el tokenizador de un LLM. Cada latencia va desde la petición hasta la respuesta con el mismo ID. `server/discover` puede incluir espera por el arranque del subproceso; una ejecución por versión no demuestra una mejora de latencia.

## Optimización y verificación

Se acortaron las cuatro descripciones conservando propósito, códigos de puesto, estados y límites documentados. La repetición grabada conservó la misma secuencia: lectura de estados, búsqueda de rocoto, pedido con `ENVIADO` rechazado (`isError: true`), repetición con `PAGADO` y creación de un borrador ficticio. La escritura se ejecutó sin confirmación únicamente en una copia temporal. La coincidencia demuestra que el contrato y la trayectoria grabada se conservan; no mide cómo elegiría herramientas un LLM. Las 10 pruebas de contrato pasaron.

Para analizar la [captura E6](trazas/mcp_trafico.jsonl) y regenerar el [diagrama](trazas/mcp_secuencia.mmd):

```sh
.venv/bin/python agentes/mcp/cliente/traza_mcp.py agentes/mcp/trazas/mcp_trafico.jsonl
```

## Secuencia generada

```mermaid
sequenceDiagram
    autonumber
    participant H as Agente (host MCP)
    participant S as Servidor MCP sancamilo
    H->>S: server/discover
    S-->>H: resultado (complete)
    H->>S: tools/list
    S-->>H: 4 herramientas (~857 tokens)
    H->>S: resources/read sancamilo://pedidos/estados
    S-->>H: resultado (complete)
    H->>S: tools/call buscar_producto
    S-->>H: resultado (complete)
    H->>S: tools/call pedidos_por_puesto
    S--xH: error (isError=true)
    H->>S: tools/call pedidos_por_puesto
    S-->>H: resultado (complete)
    H->>S: tools/call registrar_pedido_borrador
    S-->>H: resultado (complete)
```
