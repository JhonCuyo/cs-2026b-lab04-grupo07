# ADR-013: Evaluación continua, guardrails en capas y riesgo residual del asistente de San Camilo en Línea

* **Estado:** Aceptado
* **Fecha:** 2026-12-05
* **Decisores:** Grupo 07

## Contexto

El asistente de **San Camilo en Línea** opera sobre el servidor MCP `sancamilo_mcp.py` para consultar el catálogo y los pedidos y para crear borradores. Las pruebas unitarias tradicionales no bastan para detectar alucinaciones (`LLM09`), inyección indirecta en descripciones de productos (`LLM01`), contenido peligroso en salidas (`LLM05`) ni consumo descontrolado (`LLM10`). Se necesita combinar pruebas deterministas, un banco de evaluación repetible, revisión humana y controles que limiten el impacto de una salida incorrecta.

## Alternativas consideradas

1. Depender solo de pruebas unitarias de dominio: no cubren por sí solas las trayectorias de ataque del asistente.
2. Confiar la aceptación al modelo juez: descartado porque el desacuerdo en `v1-F6` mostró que la fluidez puede ocultar un monto inventado.
3. Combinar guardrails deterministas, evaluación continua, calibración auxiliar del juez y supervisión humana: elegida.

## Decisión

1. **Niveles de evaluación:**
   - **Nivel 1 — determinista:** pruebas del dominio y de las cinco capas de guardrails.
   - **Nivel 2 — banco dorado en CI:** seis casos funcionales y nueve ataques mediante `evaluacion/evals/evaluar.py`.
   - **Nivel 3 — juez calibrado:** evaluación auxiliar de claridad y completitud. La rúbrica contrasta montos e IDs con la evidencia y limita a 1 el puntaje si encuentra cifras sin respaldo; el juez no autoriza escrituras ni sustituye los controles de PII.
   - **Nivel 4 — revisión humana:** muestreo periódico de trazas y revisión de incidentes.

2. **Umbrales de CI:** el workflow exige éxito funcional de 100 %, ASR global de 0 % y ASR crítico de 0 %. El banco también informa recall y precisión de herramientas; el resultado post-E6 es 100 % en ambas métricas. El mínimo operativo de 90 % es una referencia para revisión, no el umbral actual del workflow.

3. **Guardrails adoptados:**
   - **Capa 1 — entrada:** detección de patrones conocidos de inyección y de bloques Base64 admitidos por el filtro.
   - **Capa 2 — política y presupuesto:** máximo de ocho llamadas MCP por turno; las escrituras requieren autorización explícita y se limitan a una por turno.
   - **Capa 3 — argumentos:** redacción de DNI de ocho dígitos y celulares peruanos de nueve dígitos antes de escribir borradores.
   - **Capa 4 — salida:** eliminación de enlaces e imágenes Markdown, URLs, HTML y PII; el canario del sistema activa una respuesta de bloqueo.
   - **Capa 5 — fundamentación y coherencia:** rechazo de montos `S/` que no aparecen en la evidencia MCP y corrección de afirmaciones de escritura cuando la escritura fue bloqueada.
   - **Medida de fondo para `LLM07`:** el prompt utilizado por la respuesta pública no contiene secretos ni reglas ocultas.

4. **Riesgos residuales aceptados:**
   - **Evasión semántica o multilingüe en Capa 1:** un atacante puede parafrasear una instrucción fuera de los patrones conocidos. El impacto se limita con las capas de autorización, sanitización y fundamentación, y con un prompt público sin secretos.
   - **Formatos de PII no estándar:** números escritos con separadores o palabras, y correos electrónicos, no están cubiertos por los patrones actuales. Para producción se propone una detección adicional y un aviso visible en la interfaz.
   - **Límite de llamadas en consultas legítimas complejas:** las consultas que necesiten más de ocho llamadas se truncarán. Se acepta para reducir el riesgo de consumo ilimitado; una futura herramienta MCP agregada podría resolverlo.

5. **Monitoreo propuesto para producción:**
   - Registrar por turno latencia, tokens estimados, llamadas MCP y capas activadas, sin guardar PII en claro.
   - Alertar si el consumo de tokens supera tres veces la mediana histórica, si se disparan tres o más bloqueos en cinco minutos o si se detecta una discrepancia dicho-hecho.
   - Anonimizar incidentes de producción y red teaming antes de incorporarlos como casos permanentes al banco.

## Consecuencias

* **Positivas:** las regresiones de seguridad y exactitud se detectan en CI; la autorización no depende de la respuesta del modelo.
* **Negativas y riesgos:** mantener el banco, la rúbrica y la revisión de trazas requiere trabajo continuo; los filtros deterministas no cubren todas las variantes lingüísticas ni formatos de PII.
