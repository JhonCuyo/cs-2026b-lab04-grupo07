# Registro de desarrollo asistido por IA — HU-12 (E3)

Asistente: OpenCode, modo agente. La solicitud fue continuar E3–E5 según la guía.
Para cada tarea se consultaron `AGENTS.md`, `spec.md`, `plan.md` y `tasks.md`.
El prompt reutilizable `implementar-tarea` quedó en `.github/prompts/`.

| Tarea | Instrucción aplicada | Propuesta y decisión | Evidencia |
| :--- | :--- | :--- | :--- |
| T1 | Escribir primero las pruebas de los cinco criterios. | Añadir casos parametrizados y fijar agrupación, redondeo, orden y escape CSV. | El módulo aún no existía: `ModuleNotFoundError` al recolectar. Los tres módulos preexistentes mantuvieron 7/7 compuertas cada uno. |
| T2 | Implementar la exportación base reutilizando el dominio. | Filtrar por puesto y estado; sumar con `calcular_total_soles()`. `TOTAL` suma los importes redondeados que aparecen en el CSV para que concilie con las filas. Los nombres con prefijo de fórmula se rechazan hasta T3. | 5 casos de base en verde; 7 casos de saneamiento y puesto vacío aún en rojo. Selección de T2: 7/7 compuertas, 97 % de cobertura. |
| T3 | Completar saneamiento y validación. | Anteponer apóstrofo preservando el texto original si el primer carácter tras espacios es `=`, `+`, `-` o `@`; rechazar puesto vacío. El escritor CSV cita también campos con retorno de carro. | 12/12 casos de HU-12, 49 pruebas del proyecto y 7/7 compuertas; cobertura 100 %, Ruff 0, Bandit 0, Radon A (CC=5). |
| T4 | Ejecutar las compuertas e incorporar HU-12 a CI. | Añadir la orden de HU-12 al trabajo de calidad existente y registrar la evidencia. | 7/7 compuertas de HU-12 confirmadas localmente antes del commit; ejecución remota separada. |
