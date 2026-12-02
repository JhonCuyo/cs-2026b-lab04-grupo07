# AGENTS.md — San Camilo en Línea (reglas para asistentes y agentes de código)

## Contexto del proyecto
- **Arquitectura:** Monolito modular en Python (`ADR-001`), validado con `import-linter` (`.importlinter`: `FF-01` capas sin ciclos, `FF-02` aislamiento de `src.sancamilo.pagos.adaptadores`).
- **Módulos de negocio (`src/sancamilo/`):** `reportes` → `pedidos` → `catalogo | pagos | notificaciones` → `compartido`.
- **Especificaciones:** Cada historia de usuario nueva vive en `specs/<hu>/` con `spec.md`, `plan.md` y `tasks.md`. Léelos completos antes de escribir código.

## Forma de trabajo (SDD + TDD)
1. Implementa **una tarea de `tasks.md` a la vez** (un commit pequeño y verificable por tarea).
2. **TDD estricto:** primero escribe las pruebas y confirma que **fallan (rojo)**; solo después genera el código mínimo para que pasen (verde).
3. **Reutiliza el dominio existente:** usa `calcular_total_soles()` (`src/sancamilo/pedidos/totales.py`), `calcular_comision_pedido()` (`src/sancamilo/pedidos/comisiones.py`) y `listar_productos_visibles()` (`src/sancamilo/catalogo/productos.py`) en lugar de duplicar reglas de negocio.
4. Termina cada entrega explicando qué archivos cambiaste, por qué, la salida de las compuertas y cualquier duda para el revisor humano.
5. Indica la asistencia de IA en el commit (`Asistencia-IA: GitHub Copilot, modo agente`) o en la descripción del PR.

## Compuertas de calidad obligatorias (todas deben pasar)
Ejecutar antes de cada commit y en CI:
```bash
.venv/bin/python calidad/verificar.py <modulo>
```
Verifica: (1) dependencias aprobadas, (2) pruebas `pytest`, (3) cobertura ≥ 85 %, (4) `ruff` (0 hallazgos), (5) `bandit` (sin hallazgos de seguridad), (6) `radon` (complejidad ciclomática máx. B / ≤ 10), (7) ausencia de secretos en código.

## Prohibido
- Agregar dependencias fuera de `calidad/dependencias_aprobadas.txt` (prevenir *slopsquatting*).
- Modificar pruebas existentes para forzar que pasen.
- Usar `shell=True`, `eval`, `exec`, `pickle` o SQL/rutas armadas con datos externos sin validar.
- Incluir claves de API, tokens o datos personales reales en código, pruebas o prompts.
- Fusionar código que el equipo humano no comprenda ni pueda explicar línea por línea.
