---
description: Implementa una tarea de specs/<hu>/tasks.md con TDD y compuertas
---

Lee `AGENTS.md` y los archivos `specs/${input:hu}/spec.md`, `plan.md` y `tasks.md`.
Implementa únicamente `${input:tarea}`.

1. Escribe las pruebas primero y verifica el fallo esperado; luego implementa el mínimo necesario.
2. Ejecuta `.venv/bin/python -m pytest -q` y `.venv/bin/python calidad/verificar.py <modulo> <test>`.
3. Reutiliza el dominio y respeta `calidad/dependencias_aprobadas.txt`. No cambies pruebas para ocultar fallos.
4. Registra el resultado real, los archivos cambiados y las dudas para el revisor humano.
