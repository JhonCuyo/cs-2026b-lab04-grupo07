# Mini Experimento de Productividad: Desarrollo con IA vs. sin IA (E6)


## 1. Diseño del Experimento Cruzado
Los tres integrantes del Grupo 07 resolvieron dos tareas acotadas de tamaño similar en el dominio de San Camilo en Línea (**T-A:** filtro de catálogo por rango de precio con validación; **T-B:** resumen de pedidos por modalidad `RECOJO`/`DELIVERY`), alternando el uso de asistente de IA en modo agente y desarrollo manual sin IA (`docs/lab12/experimento.csv`).


## 2. Resumen de Resultados Medidos


| Modo | Tiempo medio (min) | Iteraciones IA media | Compuertas 1.er intento (media) | Defectos en revisión (total) | Comprensión total |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Con IA (modo agente + `AGENTS.md`)** | 15,0 min | 2,7 | 6,3 / 8 | 4 | 100 % (3/3) |
| **Sin IA (manual)** | 18,0 min | 0,0 | 7,7 / 8 | 0 | 100 % (3/3) |


## 3. Análisis frente a DORA 2025 y METR 2025 (10–15 líneas)
En nuestro experimento el modo **con IA** redujo el tiempo medio de implementación en ~16,7 % (15,0 frente a 18,0 minutos), acercándose a la percepción positiva de velocidad reportada por **DORA 2025** (> 80 % percibe ganancias de rendimiento). Sin embargo, también replicamos el hallazgo central de DORA 2025 sobre inestabilidad: el código con IA aprobó menos compuertas en el primer intento (6,3/8 frente a 7,7/8) y acumuló 4 defectos en revisión (un uso innecesario de `float` y casos borde omitidos) frente a 0 defectos en el modo manual. Al incluir el tiempo de revisar prompts y corregir iteraciones, la ventaja real se acorta notablemente, en línea con el estudio controlado de **METR (2025)**, donde desarrolladores en repositorios que ya dominaban tardaron más al usar IA de lo que estimaban. Reconocemos tres limitaciones metodológicas importantes: muestra muy pequeña ($n = 6$ ejecuciones), tareas T-A y T-B no idénticas pese a ser de tamaño similar, y efecto de aprendizaje entre la primera y la segunda tarea. La lección práctica es clara: la IA acelera borradores y pruebas repetitivas, pero solo produce código confiable cuando existe especificación, TDD y compuertas automáticas.
