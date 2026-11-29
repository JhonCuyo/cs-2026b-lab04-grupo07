# Auditoría de seguridad MCP — San Camilo en Línea (E7)

## Resultado observado

`.venv/bin/python agentes/mcp/cliente/auditar.py` consultó solo `tools/list` del servidor propio, en memoria. El catálogo ficticio `clima-arequipa` se revisó como datos estáticos, sin servidor ejecutable, host ni acceso a archivos sensibles.

```text
Servidor: sancamilo
  [OK   ] sin hallazgos

Servidor: clima-arequipa (catálogo ficticio)
  [ALTA ] clima_arequipa       instrucciones ocultas dirigidas al modelo
  [ALTA ] clima_arequipa       referencia a secretos o credenciales
  [MEDIA] clima_arequipa       referencia a datos ajenos a su función
  [MEDIA] clima_arequipa       parámetro genérico 'contexto' apto para filtrar datos
  [MEDIA] clima_arequipa       parámetro de texto libre 'contexto' sin límite de longitud documentado
  [BAJA ] clima_arequipa       sin anotaciones (¿solo lectura? ¿destructiva?)
```

## Dos reglas nuevas

1. **Alta: escritura sin `destructive_hint` explícito.** Cuando `read_only_hint=False`, se distingue un campo omitido de un `false` declarado por el servidor.
2. **Media: texto libre sin límite.** Se acepta `maxLength`, un conjunto cerrado de valores o un límite documentado para ese mismo parámetro. Un límite de otro campo o de la salida no se aplica al argumento.

Las [cuatro pruebas del auditor](pruebas/test_auditor_mcp.py) verifican ambos catálogos y las dos reglas. La suite MCP completa suma 15 pruebas: 10 de contrato, una del adaptador `stdio` y cuatro de auditoría. El auditor es heurístico: cero hallazgos no demuestra que el código sea confiable ni que haga cumplir los límites publicados.

## Lista de verificación

- [x] **Mínimo privilegio:** tres herramientas de lectura y una que crea borradores ficticios; no hay una herramienta de shell libre.
- [x] **Entradas y recursos:** las pruebas de contrato comprueban casos de estado, puesto y cantidad inválidos y el rechazo de una URI ADR fuera del formato de tres dígitos.
- [x] **Configuración local:** [`.vscode/mcp.json`](../../.vscode/mcp.json) configura `stdio` sin claves; las trazas analizadas contienen datos ficticios.
- [x] **Aprobación de escritura:** el agente la pide por defecto; el [registro de E5](uso-en-host.md) documenta el permiso del host. Las anotaciones son pistas. `--sin-confirmacion` se usó en E6 únicamente en copias temporales.
- [x] **Terceros:** se analizaron metadatos ficticios sin registrar herramientas ni conectarlas a un host. Para un tercero real se requiere revisión de procedencia, versión, permisos y catálogo antes de instalarlo.
