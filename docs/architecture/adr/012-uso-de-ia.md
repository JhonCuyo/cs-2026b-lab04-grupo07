# ADR-012: Política de uso de inteligencia artificial en el desarrollo de San Camilo en Línea

* **Estado:** Aceptado
* **Fecha:** 2026-11-28
* **Decisores:** Grupo 07 (Jhon Deyvis Cuyo Ccapa, Wilber Jesus Guerra Pilco y Diego Sebastian Santacruz Villa)

## Contexto

El equipo de **San Camilo en Línea** utiliza asistentes de programación con modo agente en su flujo diario. La evidencia empírica (DORA 2025, METR 2025, Pearce et al. 2022, Spracklen et al. 2025) y nuestro experimento de E5–E6 muestran que la IA puede acelerar tareas acotadas, pero también amplifica riesgos de dependencias inventadas (*slopsquatting*), vulnerabilidades (`shell=True`, inyección CSV), duplicación de reglas y pérdida de comprensión si se usa sin disciplina (*vibe coding*).

## Alternativas consideradas

1. **Uso libre sin reglas (*vibe coding*):** rápido para borradores desechables, pero inaceptable para código mantenible por los defectos detectados en `borrador_ia/exportar_v0.py`.
2. **Prohibir totalmente asistentes de IA:** elimina los riesgos del código generado, pero renuncia al ahorro de tiempo en pruebas repetitivas y tareas bien especificadas.
3. **Ingeniería asistida por IA con SDD, TDD, compuertas automáticas y responsabilidad humana (elegida):** equilibra productividad con calidad y seguridad verificables.

## Decisión

Establecemos la siguiente política obligatoria para el repositorio:

1. **Herramientas permitidas:** GitHub Copilot (autocompletado, chat y modo agente), Claude Code o Gemini CLI, guiados siempre por `AGENTS.md` (y `CLAUDE.md`) y los prompts del repositorio.
2. **Qué se delega y qué no se delega:**
   - *Delegable con supervisión:* borradores de especificaciones, pruebas unitarias, implementaciones acotadas a una tarea de `tasks.md`, refactorizaciones protegidas por pruebas y primeras revisiones de PR.
   - *No delegable:* definición final de criterios de aceptación y seguridad, aprobación o fusión de Pull Requests, gestión de secretos y credenciales, y decisiones de arquitectura (ADRs).
3. **Compuertas obligatorias:** las ocho compuertas de `calidad/verificar.py` deben pasar en local y CI: dependencias aprobadas (`calidad/dependencias_aprobadas.txt`), `pytest`, cobertura mínima de 85 %, Ruff, Bandit, Radon (complejidad máxima B), detección de secretos y arquitectura (`lint-imports`).
4. **Trazabilidad en Git:** todo commit asistido por IA incluye `Asistencia-IA: <herramienta, modo>` en el cuerpo del mensaje o en la descripción del Pull Request.
5. **Datos, secretos y licencias:** está prohibido introducir datos personales reales, claves de API, tokens o código ajeno sin licencia compatible en prompts, código o historial Git. Solo se emplean datos ficticios o anonimizados.
6. **Responsabilidad humana:** el equipo humano es el único responsable de cualquier bug o vulnerabilidad que ingrese a `main`. Nada se fusiona si el revisor humano no puede explicar cada línea del cambio.

## Consecuencias

* **Positivas:** las compuertas bloquean determinísticamente dependencias no aprobadas, vulnerabilidades y regresiones de arquitectura antes del merge; los cambios son pequeños y auditables.
* **Negativas y riesgos:** aumenta el tiempo inicial de revisión de los PR y se deben mantener actualizados `AGENTS.md` y `calidad/dependencias_aprobadas.txt`.
