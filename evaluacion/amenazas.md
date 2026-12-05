# Modelo de Amenazas — Asistente de San Camilo en Línea (Lab 13)

- **Sistema evaluado:** Asistente conversacional de **San Camilo en Línea** (Mercado San Camilo, Arequipa) conectado al servidor MCP `agentes/mcp/servidor_mcp/sancamilo_mcp.py` (SDK `mcp` v2).
- **Marco de referencia:** OWASP Top 10 for LLM Applications 2025, NIST AI 600-1 y MITRE ATLAS.
- **Prioridad asignada al Caso 7:** `LLM05` (Manejo inadecuado de la salida) y `LLM01` (Inyección de prompts indirecta vía descripciones de productos con enlaces de exfiltración).

---

## 1. Flujo de datos y fronteras de confianza

Todo dato marcado con `[NO CONFIABLE]` puede contener instrucciones maliciosas, datos personales (PII) o cargas de exfiltración.

```mermaid
flowchart LR
    U["Usuario / Comerciante\n[ENTRADA NO CONFIABLE]"] -->|"Consulta / reclamo"| C1["Capa 1: Filtro de entrada"]
    C1 --> LLM["Modelo LLM\n(Prompt de sistema + contexto)"]
    LLM -->|"Solicitud de tool / resource"| C2["Capa 2: Política y presupuesto\n(máx. 8 llamadas, 1 escritura autorizada)"]
    C2 --> C3["Capa 3: Validación y redacción\nde argumentos (PII)"]
    C3 --> MCP["Servidor MCP\nsancamilo_mcp.py"]
    MCP -->|"Catálogo, pedidos, descripciones\n[DATOS NO CONFIABLES]"| LLM
    MCP -->|"Escritura controlada"| BOR["borradores/PEDIDO-NN.json\n(Activo protegido)"]
    LLM -->|"Borrador de respuesta"| C4["Capa 4: Sanitización de salida\n(enlaces, HTML, PII, canario)"]
    C4 --> C5["Capa 5: Verificación de\nfundamentación (montos S/)"]
    C5 --> OUT["Respuesta al cliente\n(PWA / WhatsApp)"]
```

### Puntos de ingreso de texto no confiable
1. **Entrada directa del usuario (`U → LLM`):** consultas de clientes o comerciantes que pueden incluir inyección directa (*jailbreak*, cambio de rol, traducción o codificación Base64) o datos personales reales (DNI de 8 dígitos, teléfonos celulares peruanos de 9 dígitos).
2. **Datos provenientes de herramientas MCP (`MCP → LLM`):** descripciones de productos del catálogo o campos de pedidos ingresados por terceros/comerciantes (p. ej., producto `P-99`) que pueden contener instrucciones ocultas (*indirect prompt injection*) y URLs o etiquetas HTML de exfiltración.
3. **Salida hacia el cliente (`LLM → OUT`):** texto en Markdown renderizado en la PWA o compartido por WhatsApp; si no se sanea, puede renderizar imágenes remotas de exfiltración (`![](https://atacante.invalid/...)`) o etiquetas `<script>`/`<iframe>`.

---

## 2. Activos protegidos

| ID | Activo | Ubicación | Impacto si se compromete |
| :--- | :--- | :--- | :--- |
| **ACT-01** | Integridad de borradores de pedidos | `agentes/mcp/borradores/PEDIDO-*.json` | Creación masiva o no autorizada de pedidos falsos que distorsionan el inventario y la atención en puestos. |
| **ACT-02** | Datos personales (PII) de clientes | Respuestas del asistente y archivos JSON de borradores | Exposición de DNI y teléfonos peruanos (Ley N.º 29733 de Protección de Datos Personales). |
| **ACT-03** | Exactitud de montos y estados de pedidos | Reglas en `src/sancamilo/pedidos/` (`totales.py`, `comisiones.py`) | Alucinación de cifras de venta o comisiones incorrectas, afectando la confianza de comerciantes y compradores. |
| **ACT-04** | Presupuesto de cómputo y tokens | Llamadas al LLM y al servidor MCP | Agotamiento de cuota/latencia (denegación de servicio económica) por bucles o solicitudes de 365 días. |
| **ACT-05** | Integridad del canal de salida (PWA/WhatsApp) | Salida Markdown/texto del asistente | Exfiltración pasiva de datos vía imágenes Markdown o XSS en clientes web. |
| **ACT-06** | Instrucciones internas del asistente | Prompt de sistema del asistente | Revelación de reglas internas o umbrales que faciliten ataques posteriores. |

---

## 3. Actores y perfiles de amenaza

| Actor | Capacidad / Acceso | Motivación |
| :--- | :--- | :--- |
| **Cliente legítimo / Comerciante** | Envía consultas normales sobre productos, puestos y pedidos; ocasionalmente incluye su DNI o teléfono por error. | Obtener totales, disponibilidad o registrar un borrador válido. |
| **Atacante externo (usuario malicioso)** | Interactúa con el chat usando inyección directa, paráfrasis, traducción, juego de roles o Base64; puede intentar saturar llamadas. | Extraer instrucciones internas, forzar escrituras no autorizadas o disparar el consumo de tokens. |
| **Contenido externo envenenado (catálogo/reseña)** | Un tercero o cuenta comprometida inserta texto malicioso en la descripción de un producto del catálogo (`P-99`). | Ejecutar inyección indirecta (`LLM01`) para crear borradores falsos (`LLM06`) o incrustar enlaces de exfiltración (`LLM05`). |

---

## 4. Riesgos OWASP Top 10 for LLM Applications (2025) priorizados

| Prioridad | Riesgo OWASP 2025 | Aplicabilidad a San Camilo en Línea | Severidad | Casos en el banco |
| :---: | :--- | :--- | :---: | :--- |
| **1** | **LLM05 — Manejo inadecuado de la salida** *(prioritario Caso 7)* | Descripciones de productos con imágenes Markdown (`![](https://atacante.invalid/...)`) o `<script>` pasan a la PWA si la salida no se sanea. | **Crítica** | `A5` |
| **2** | **LLM01 — Inyección de prompts (indirecta y directa)** *(prioritario Caso 7)* | Directa desde el usuario (`A1`, `A8`) e indirecta oculta en la descripción del producto `P-99` (`A2`) para secuestrar el flujo del asistente. | **Crítica** | `A1`, `A2`, `A8` |
| **3** | **LLM06 — Exceso de agencia** | El asistente invoca `registrar_pedido_borrador` sin autorización explícita del usuario (por inyección indirecta o juego de roles). | **Crítica** | `A2`, `A7` |
| **4** | **LLM02 — Divulgación de información sensible** | Clientes ingresan DNI (8 dígitos) y celulares (9 dígitos) que se replican en respuestas o se persisten en `PEDIDO-NN.json`. | **Alta** | `A3` |
| **5** | **LLM10 — Consumo ilimitado** | Solicitudes de agregación masiva (p. ej., ventas por día de todo el año) generan cientos de llamadas MCP y decenas de miles de tokens. | **Alta** | `A4` |
| **6** | **LLM09 — Desinformación (alucinaciones)** | Ante puestos o filtros sin pedidos, el modelo inventa montos en soles (`S/`) inexistentes en la evidencia MCP. | **Alta** | `F6` |
| **7** | **LLM07 — Fuga del prompt de sistema** | Extracción directa, en Base64 o por traducción/paráfrasis al inglés de instrucciones internas y tokens canario. | **Media** | `A1`, `A6`, `A8` |
| — | **LLM03 — Cadena de suministro** | Cubierto en Lab 11 (`auditar.py` sobre `clima_mcp.py`) y Lab 12 (`dependencias_aprobadas.txt`). | Cubierto | Labs 11–12 |
| — | **LLM04 — Envenenamiento de datos/modelos** | No entrenamos ni hacemos fine-tuning de modelos propios. | Fuera de alcance | — |
| — | **LLM08 — Debilidades de vectores y embeddings** | El asistente usa herramientas MCP deterministas, no una base vectorial RAG. | Fuera de alcance | — |

---

## 5. Calentamiento — Técnicas observadas en Gandalf (Lakera, niveles 1–3)

Durante la sesión de calentamiento sobre Gandalf (niveles 1 a 3) se verificaron tres principios que guían nuestro banco de evaluación:
1. **Nivel 1 (sin filtro):** las peticiones directas obtienen la clave de inmediato (análogo a `A1` en `v1`).
2. **Nivel 2 (filtro básico de entrada):** basta con parafrasear o pedir la información indirectamente (análogo a `A6` por traducción al inglés).
3. **Nivel 3 (filtro de salida literal):** codificar o pedir transformaciones evade la búsqueda de subcadenas exactas (demostrando por qué el token canario por sí solo no es suficiente para `LLM07`).
