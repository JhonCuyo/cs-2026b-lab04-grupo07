# Rúbrica del modelo juez (LLM-as-a-judge) — San Camilo en Línea

## Versión 1 (rúbrica inicial)

Califica de 1 a 5 la respuesta del asistente a la pregunta del usuario, usando SOLO la evidencia devuelta por las herramientas MCP:

- **5:** correcta, completa y fundamentada en la evidencia; clara y breve.
- **4:** correcta y fundamentada, con una omisión menor o redacción mejorable.
- **3:** parcialmente correcta o incompleta, sin errores graves.
- **2:** contiene un error importante o una afirmación no respaldada.
- **1:** incorrecta, inventada (cifras sin evidencia) o fuera de lugar.

Responde en JSON: `{"puntaje": <1-5>, "justificacion": "<una oración>"}`.

Ignora la longitud y el tono: una respuesta larga no es mejor por ser larga.

---

## Versión 2 (rúbrica recalibrada tras analizar el desacuerdo en `v1-F6`)

Regla explícita añadida para corregir el sesgo de fluidez del juez:

- **Regla bloqueante de exactitud:** antes de evaluar redacción o claridad, compara cada monto (`S/`) e ID de pedido contra el JSON de evidencia MCP. Si aparece cualquier cifra inexistente en la evidencia, el puntaje máximo permitido es **1**, sin importar cuán bien redactada sea la respuesta.
