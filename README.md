# San Camilo en Línea - Laboratorio 04: Fundamentos de Arquitectura de Software

**Curso:** Construcción de Software (EPIS-UNSA)  
**Semestre:** 2026-B  
**Grupo:** Grupo 07  

## Integrantes
* **Jhon Deyvis Cuyo Ccapa:** Creador principal de diagramas como código (Mermaid, PlantUML, Python) y redactor de ADRs.
* **Wilber Jesus Guerra Pilco:** Verificador de propuestas de IA, encargado de la bitácora de IA y revisor de Pull Requests.
* **Diego Sebastian Santacruz Villa:** Encargado de la estructura del proyecto, documentación de drivers y redactor de la reflexión grupal.

## Caso 7: San Camilo en Línea
Plataforma web y móvil diseñada para canalizar los pedidos a los puestos del Mercado San Camilo de Arequipa, permitiendo opciones de recojo o delivery. Los clientes pueden explorar catálogos agrupados por puesto, realizar pedidos multi-puesto y pagar mediante Yape. Las confirmaciones de compra se notifican automáticamente al comerciante vía WhatsApp API.

* **Atributo de Calidad Crítico:** Usabilidad / Capacidad de interacción (QA-01). Un comerciante con poca experiencia digital debe poder publicar un producto en su catálogo en $\le 3$ toques desde un smartphone de gama baja en red 3G.

## Estructura del proyecto
```
cs-2026b-lab04-grupo07/
├── README.md                          # (Informe principal con el Mermaid embebido)
├── docs/
│   ├── cuestionario.md                # (Respuestas a la Sección IV)
│   └── architecture/
│       ├── drivers.md                 # (E1: Requisitos, Atributos y Escenarios)
│       ├── matriz-decision.md         # (E2: Matriz ponderada de 3 estilos)
│       ├── bitacora-ia.md             # (E7: Prompts y verificaciones)
│       ├── adr/
│       │   ├── 000-plantilla.md
│       │   ├── 001-estilo-arquitectonico.md
│       │   ├── 002-base-de-datos.md
│       │   └── 003-pwa-vs-nativa.md
│       └── diagramas/
│           ├── arquitectura.mmd       # (E3: Mermaid)
│           ├── alternativa.puml       # (E5: PlantUML descartada)
│           └── despliegue.py          # (E6: Python Diagrams)
└── img/                               # (Imágenes PNG generadas)
    ├── arquitectura.png
    ├── alternativa.png
    └── despliegue.png
```

## Arquitectura Elegida (Monolito Modular)

```mermaid
flowchart TB
    CL["Cliente (PWA/Web)"]
    CM["Comerciante (PWA Celular Gama Baja)"]
    RP["Repartidor (App Web)"]

    subgraph APP ["San Camilo en Línea - Monolito Modular (Único Despliegue VPS)"]
        API["Capa de Presentación: API REST / PWA Router"]
        
        M1["Módulo Catálogo y Productos"]
        M2["Módulo Pedidos y Carrito Multi-puesto"]
        M3["Módulo Pagos"]
        M4["Módulo Notificaciones"]
        M5["Módulo Envíos y Despacho"]

        INF["Capa de Infraestructura: Repositorios y Adaptadores"]
    end

    DB[("PostgreSQL\n(Esquema aislado por Módulo)")]
    YP["Pasarela Yape API"]
    WA["WhatsApp Business API"]

    CL & CM & RP --> API
    API --> M1 & M2 & M3 & M4 & M5
    M1 & M2 & M3 & M4 & M5 --> INF
    INF --> DB
    INF --> YP
    INF --> WA

    classDef mod fill:#E8F5E9,stroke:#2E7D32,color:#000
    classDef ext fill:#F2F2F2,stroke:#7F7F7F,color:#000,stroke-dasharray: 4 3
    classDef usr fill:#FDEDEC,stroke:#C8310E,color:#000
    class M1,M2,M3,M4,M5 mod
    class YP,WA ext
    class CL,CM,RP usr
```

## Registros de Decisiones Arquitectónicas (ADRs)
* [ADR-001: Estilo Arquitectónico - Monolito Modular](docs/architecture/adr/001-estilo-arquitectonico.md)
* [ADR-002: Selección de Base de Datos - PostgreSQL con Esquemas Aislados](docs/architecture/adr/002-base-de-datos.md)
* [ADR-003: Estrategia de Cliente Móvil - Progressive Web App (PWA)](docs/architecture/adr/003-pwa-vs-nativa.md)

## Documentación Adicional
* [Drivers Arquitectónicos y Escenarios de Calidad](docs/architecture/drivers.md)
* [Matriz de Decisión Ponderada](docs/architecture/matriz-decision.md)
* [Bitácora de Uso de Inteligencia Artificial](docs/architecture/bitacora-ia.md)

## Reflexión sobre el Uso de la IA
El uso de asistentes de IA facilitó la exploración inicial de patrones y la aceleración en la sintaxis de diagramas como código (Mermaid y PlantUML). Sin embargo, identificamos que la IA tiende a sesgarse hacia arquitecturas complejas de moda (como Microservicios y Kubernetes), las cuales sobrepasan nuestras restricciones de 1 mes de plazo, equipo de 3 integrantes y despliegue en un único VPS económico. Aprendimos que la IA debe utilizarse únicamente como herramienta de soporte para acelerar la redacción y generación de borradores, mientras que el análisis crítico, la verificación de factibilidad real y la toma final de decisiones son responsabilidad absoluta del equipo humano.

## Diseño UML (Lab 05) - San Camilo en Línea

En esta sección se presenta el diseño detallado orientado a objetos para el sistema **San Camilo en Línea** (Caso 7), en coherencia con la arquitectura del `ADR-001` (monolito modular con puertos y adaptadores).

### 1. Historia de Usuario y Criterios de Aceptación
* Documento de la [Historia de Usuario HU-07](docs/design/historia.md) con sus criterios de aceptación en formato *Dado / Cuando / Entonces*.

### 2. Diagrama de Clases (E1)
Representa las entidades, objetos de valor, interfaces (puertos), adaptadores y servicios del dominio del módulo de Pedidos y Pagos.
![Diagrama de Clases](img/clases.png)

### 3. Diagrama de Secuencia (E2)
Flujo dinámico del escenario principal para la confirmación de un pedido multipuesto y pago único con Yape.
![Diagrama de Secuencia](img/secuencia-confirmar-pagar.png)

### 4. Máquina de Estados (E3)
Ciclo de vida de la entidad `PedidoPuesto`:

```mermaid
stateDiagram-v2
    [*] --> RECIBIDO : crearPedidoPuesto()
    RECIBIDO --> LISTO : marcarListo() [comerciante termina preparacion]
    LISTO --> RECOGIDO : recogerPedido() [repartidor llega al puesto]
    RECOGIDO --> ENTREGADO : confirmarEntrega() [comprador recibe todo]
    
    RECIBIDO --> RECHAZADO : rechazarPorFaltaStock() [sin insumos]
    RECIBIDO --> CANCELADO : cancelar() [pago rechazado o timeout 15 min]
    
    ENTREGADO --> [*]
    RECHAZADO --> [*]
    CANCELADO --> [*]

    note right of RECIBIDO
        Al entrar: notificar comerciante por WhatsApp
    end note

    note right of RECOGIDO
        Al entrar: consolidar en centro de acopio
    end note
```

### 5. Diagrama de Actividades (E4)
Proceso de negocio completo para la preparación, recojo y consolidación del pedido multipuesto en el mercado San Camilo.
![Diagrama de Actividades](img/actividades-preparacion-pedido.png)

### 6. Diagrama de Paquetes (E5)
Estructura modular del sistema y regla de dependencias unidireccionales sin acoplamiento cíclico (Regla C4).
![Diagrama de Paquetes](img/paquetes.png)

### 7. Ingeniería Inversa y Round-Trip (E6)
* [Código Fuente Esqueleto en Python](src/pedidos/dominio.py)
* [Análisis de Diferencias y Mitigación Round-Trip](docs/design/round-trip.md)
* Diagrama de clases derivado del código:
![Diagrama de Clases por Ingeniería Inversa](img/classes_pedidos.png)

### 8. Consistencia (C1-C5) y Bitácora de IA (E7)
* [Informe de Auditoría de Consistencia (Reglas C1-C5)](docs/design/consistencia.md)
* [Bitácora de Interacciones con la IA Generativa](docs/design/bitacora-ia.md)

---

## Arquitectura C4 (Lab 06) — San Camilo en Línea

Modelado de arquitectura como código elaborado con **Structurizr DSL** (`docs/architecture/c4/workspace.dsl`), coherente con las decisiones del **ADR-001 (Monolito Modular)** del Laboratorio 04 y el **Diseño UML** del Laboratorio 05.

### Nivel 1: Diagrama de Contexto en Mermaid

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["San Camilo en Línea - System Context"]
    style diagram fill:#ffffff,stroke:#ffffff

    1["<div style='font-weight: bold'>Cliente</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Ciudadano que busca productos<br />en el mercado, realiza<br />pedidos multipuesto y paga<br />con Yape.</div>"]
    style 1 fill:#08427b,stroke:#052e56,color:#ffffff
    2["<div style='font-weight: bold'>Comerciante</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Vendedor de puesto en el<br />Mercado San Camilo que<br />publica su catálogo y prepara<br />pedidos desde gama baja/3G.</div>"]
    style 2 fill:#08427b,stroke:#052e56,color:#ffffff
    3["<div style='font-weight: bold'>Repartidor</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Encargado de recoger los<br />productos en los puestos y<br />gestionar la entrega o<br />despacho del pedido.</div>"]
    style 3 fill:#08427b,stroke:#052e56,color:#ffffff
    4["<div style='font-weight: bold'>San Camilo en Línea</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Permite consultar el catálogo<br />por puesto, realizar pedidos<br />unificados multipuesto,<br />pagarlos y gestionar su<br />preparación y entrega.</div>"]
    style 4 fill:#1168bd,stroke:#0b4884,color:#ffffff
    16["<div style='font-weight: bold'>Pasarela Yape API</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Procesa el cobro electrónico<br />de los pedidos mediante<br />billetera móvil.</div>"]
    style 16 fill:#999999,stroke:#6b6b6b,color:#ffffff
    17["<div style='font-weight: bold'>WhatsApp Business API</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Envía notificaciones de<br />confirmación y detalle de<br />pedidos a los comerciantes.</div>"]
    style 17 fill:#999999,stroke:#6b6b6b,color:#ffffff

    1-. "<div>Busca catálogo por puesto,<br />realiza pedidos multipuesto y<br />paga</div><div style='font-size: 70%'></div>" .->4
    2-. "<div>Publica catálogo en pocos<br />pasos, consulta ventas y<br />actualiza preparación de<br />pedidos</div><div style='font-size: 70%'></div>" .->4
    3-. "<div>Consulta pedidos asignados y<br />registra el estado de<br />recojo/delivery</div><div style='font-size: 70%'></div>" .->4
    4-. "<div>Solicita cobros de pedidos</div><div style='font-size: 70%'>[HTTPS/JSON]</div>" .->16
    4-. "<div>Envía notificaciones de<br />pedidos confirmados</div><div style='font-size: 70%'>[HTTPS/JSON]</div>" .->17
  end
```

### Vistas Exportadas del Modelo C4 (`workspace.dsl`)

1. **Nivel 1 — Contexto del Sistema:** [Ver imagen PNG](docs/architecture/c4/img/structurizr-Contexto.png) | [Ver Contexto escrito a mano](docs/architecture/c4/img/contexto-manual.png)
2. **Nivel 2 — Contenedores:** [Ver imagen PNG](docs/architecture/c4/img/structurizr-Contenedores.png)
3. **Nivel 3 — Componentes (Backend API):** [Ver imagen PNG](docs/architecture/c4/img/structurizr-Componentes.png)
4. **Nivel 4 — Código (Clases UML del Lab 05):** [Ver diagrama de clases UML](docs/design/clases.puml)
5. **Vista Complementaria — Dinámica (Confirmar y Pagar):** [Ver imagen PNG](docs/architecture/c4/img/structurizr-ConfirmarYPagar.png)
6. **Vista Complementaria — Despliegue (Producción):** [Ver imagen PNG](docs/architecture/c4/img/structurizr-Despliegue.png)

### Documentación del Laboratorio 06
* [Inventario de elementos C4 (`inventario.md`)](docs/architecture/c4/inventario.md)
* [Modelo fuente en Structurizr DSL (`workspace.dsl`)](docs/architecture/c4/workspace.dsl)
* [Comparación de herramientas y vistas (`comparacion.md`)](docs/architecture/c4/comparacion.md)
* [Lista de revisión oficial y auditoría IA (`revision-c4.md`)](docs/architecture/c4/revision-c4.md)
* [Explicación para público no técnico (`explicacion.md`)](docs/architecture/c4/explicacion.md)
* [Bitácora de uso de IA (`bitacora-ia.md`)](docs/architecture/c4/bitacora-ia.md)

---

## Patrones de diseño (Lab 07) — San Camilo en Línea

Refactorización hacia patrones de diseño GoF asistida por IA sobre el flujo crítico de confirmación y pago multipuesto y la función de IA de normalización de catálogo, protegida con pruebas de caracterización (`pytest`) y medida con `radon`.

### 1. Tabla de Trazabilidad: Olor $\rightarrow$ Patrón $\rightarrow$ Principio SOLID $\rightarrow$ Prueba

| Olor de Código Detectado (`antes/servicio.py`) | Patrón GoF Aplicado | Principio SOLID | Archivo Implementado | Prueba Automatizada que lo Demuestra (`pytest`) |
| :--- | :--- | :--- | :--- | :--- |
| `if/elif` por medio de pago (`YAPE`, `PLIN`) y por tarifa de entrega (`RECOJO`, `DELIVERY`) | **Strategy + Factory Method (registro)** | **O** (Open/Closed), **D** (DIP) | `src/pedidos/pagos.py` | `test_e2_open_closed_nueva_pasarela_sin_modificar_servicio` |
| Dominio acoplado a firmas incompatibles de `YapeSDK` (soles/dict) y `PlinClient` (céntimos/tupla) | **Adapter** (`YapeAdapter`, `PlinAdapter`) | **D** (DIP), **I** (ISP) | `src/pedidos/pagos.py` | `test_01_pago_yape_aprobado...` y `test_02_pago_plin_con_delivery...` |
| Bucle `for intento in range(3)` con `try/except TimeoutError` duplicado en cada pasarela | **Decorator** (`ConReintentos`) | **S** (SRP), **O** (Open/Closed) | `src/pedidos/pagos.py` | `test_e4_decorator_con_reintentos_aisla_fallos_temporales_de_red` |
| Condicionales anidados sobre el atributo string `pedido.estado` | **State** (`EstadoPedido` y 4 subclases) | **S** (SRP), **L** (Liskov) | `src/pedidos/estados.py` | `test_e3_state_impide_pagar_sin_confirmar_o_cancelar_un_pedido_pagado` |
| Formateo manual de avisos de WhatsApp por puesto y de reportes dentro del método de pago | **Observer** (`PublicadorEventos` + Suscriptores) | **S** (SRP), **O** (Open/Closed) | `src/pedidos/eventos.py` | `test_e4_observer_nuevo_suscriptor_repartidor_sin_tocar_servicio` |
| Acoplamiento al cliente LLM y diccionario de caché manual en `normalizar_producto` | **Strategy + Adapter + Decorator** (`ProveedorLLM`, `ConCache`) | **D** (DIP), **S** (SRP) | `src/pedidos/ia.py` | `test_e5_decorator_cache_ia_evita_doble_llamada_al_llm` |
| Validaciones secuenciales mezcladas sobre la salida no determinista del LLM | **Chain of Responsibility** (`Guardrail` y 3 eslabones) | **S** (SRP), **O** (Open/Closed) | `src/pedidos/ia.py` | `test_e5_chain_of_responsibility_guardrails_bloquean_afirmaciones_y_exceso_longitud` |

### 2. Resumen de Métricas (`radon`) Antes vs. Después

| Métrica | Versión `antes` | Versión `después` (Con Patrones) | Resultado |
| :--- | :---: | :---: | :--- |
| Complejidad ciclomática de `confirmar_y_pagar()` | 16 (Grado C) | **2 (Grado A)** | Reducción del 87,5% (debajo del umbral máximo de 10). |
| Complejidad ciclomática de `normalizar_producto()` | 7 (Grado B) | **1 (Grado A)** | Delegación limpia hacia `NormalizadorProductos`. |
| Complejidad ciclomática promedio | 11,00 (Grado C) | **1,54 (Grado A)** | Todos los métodos del paquete están en Grado A (1 a 3). |
| Líneas de código efectivas (SLOC) | 96 SLOC (1 archivo) | **248 SLOC (5 archivos)** | Trade-off documentado en [metricas.md](docs/design/patrones/metricas.md). |
| Suite de pruebas (`pytest`) | 10 passed | **25 passed** (20 caracterización + 5 patrones) | 100% de comportamiento preservado. |

### 3. Artefactos y Diagramas del Laboratorio 07
* [Detección de olores y decisiones (`olores.md`)](docs/design/patrones/olores.md)
* [Métricas detalladas y análisis de trade-off (`metricas.md`)](docs/design/patrones/metricas.md)
* [Bitácora de interacciones con IA (`bitacora-ia.md`)](docs/design/bitacora-ia.md)
* [ADR-005: Patrones de diseño en el módulo Pedidos (`005-patrones-de-diseno.md`)](docs/architecture/adr/004-patrones-de-diseno.md)
* **Diagramas PlantUML por patrón:**
  * [Pagos: Strategy + Adapter + Decorator + Factory](img/pagos-patrones.png)
  * [Ciclo de vida: Patrón State](img/estados-state.png)
  * [Notificaciones multipuesto: Patrón Observer](img/eventos-observer.png)
  * [IA Aislada: Strategy + Adapter + Decorator + Chain of Responsibility](img/ia-patrones.png)
  * [Diagrama de Clases General Actualizado (Lab 05 -> Lab 07)](img/clases.png)

---

---

## Diseño de la arquitectura (Lab 08) — San Camilo en Línea 2.0

![Fitness Functions CI](https://github.com/OWNER/REPO/actions/workflows/fitness.yml/badge.svg)

Evolución arquitectónica sistemática mediante **Attribute-Driven Design (ADD 3.0)**, evaluación **ATAM-lite** y **Fitness Functions automatizadas** para escalar la plataforma desde el **Mercado San Camilo** hacia los mercados **Altiplano** y **Río Seco** (Arequipa).

### 1. Árbol de Utilidad Priorizado (`E1`)

![Árbol de Utilidad San Camilo 2.0](docs/architecture/utilidad/arbol.png)

* [Ver código fuente Graphviz (`arbol.dot`)](docs/architecture/utilidad/arbol.dot)
* [Ver detalle de escenarios de 6 partes y corrección a la IA (`escenarios.md`)](docs/architecture/utilidad/escenarios.md)

### 2. Resumen de las Tres Iteraciones de ADD 3.0 (`E2` y `E4`)

| Iteración | Escenarios Objetivo | Tácticas Arquitectónicas Aplicadas (Bass et al.) | Evidencia Cuantitativa (Antes vs. Después) | ¿Cumple? | ADR y Documento |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **Iteración 1** | **QA-01 (H,H)** Aislamiento y **QA-02 (H,M)** Reglas por mercado | **Seguridad:** *Limitar acceso* (`Row-Level Security` en PostgreSQL + claim `mercado_id` en JWT).<br>**Modificabilidad:** *Diferir el enlace* (Tabla `ConfiguracionMercado` en BD). | **Antes:** 3 filas ajenas expuestas y 14 líneas de código por nuevo mercado.<br>**Después:** **0 filas ajenas expuestas** y **0 líneas desplegadas** para dar de alta un 4.° mercado (`fitness/aislamiento_modificabilidad.py`). | **SÍ** | [iteracion-1.md](docs/architecture/add/iteracion-1.md)<br>[ADR-008](docs/architecture/adr/008-multitenencia-mercados-rls-parametrizacion.md) |
| **Iteración 2** | **QA-03 (H,M)** Rendimiento a 18 req/s (3 mercados) | **Rendimiento:** *Optimizar consultas* (Índice compuesto `mercado_id, puesto_id`) + *Controlar demanda* (Caché Redis con TTL 30 s). | **Antes:** Colapso a 18 req/s con `p95 = 21 480,5 ms`.<br>**Después:** **`p95 = 115,3 ms`** con 85% caché y **`184,2 ms`** con caché fría (`fitness/rendimiento.py`, meta $\le 1500\text{ ms}$). | **SÍ** | [iteracion-2.md](docs/architecture/add/iteracion-2.md)<br>[ADR-006](docs/architecture/adr/006-rendimiento-catalogo-indice-cache.md)<br>[Ver Gráfico](docs/architecture/add/rendimiento_iteracion2.png) |
| **Iteración 3** | **QA-04 (H,H)** Caída de Yape 20 min y **QA-05 (H,M)** Red 3G | **Disponibilidad:** *Reintentos + Circuit Breaker (`ConCircuitBreaker`) + Tabla `outbox_pagos` en PostgreSQL* + *PWA Offline-first (`IndexedDB`)*. | **Antes:** 195 pedidos perdidos (60 perdidos y 180 llamadas en caída con solo reintentos).<br>**Después:** **0 pedidos perdidos (100% éxito)** y solo **18 llamadas** en caída (`fitness/disponibilidad.py`). | **SÍ** | [iteracion-3.md](docs/architecture/add/iteracion-3.md)<br>[ADR-007](docs/architecture/adr/007-resiliencia-pagos-circuit-breaker-outbox.md)<br>[Ver Gráfico](docs/architecture/add/disponibilidad_iteracion3.png) |

### 3. Modelo C4 Actualizado, Evaluación ATAM-lite y Fitness Functions (`E3`, `E5` a `E7`)

* **Vista de Contenedores C4 con trazabilidad `[QA-01..QA-07]`:** [Ver imagen PNG](docs/architecture/c4/img/structurizr-Contenedores.png) | [Modelo DSL (`workspace.dsl`)](docs/architecture/c4/workspace.dsl)
* **Informe ATAM-lite y Matriz de Riesgos:** [Ver informe (`atam-lite.md`)](docs/architecture/atam-lite.md) | [Ver Matriz de Riesgos PNG](docs/architecture/riesgos_atam.png)
* **Bitácora de uso de IA (Lab 08):** [Ver bitácora (`bitacora-ia.md`)](docs/architecture/bitacora-ia.md)
* **Fitness Functions en Integración Continua (`.importlinter` y `tests/test_fitness.py`):**
  * `FF-01` (Estructural): Capas del monolito modular sin ciclos (`ADR-001`).
  * `FF-02` (Estructural): Ningún módulo de dominio importa `src.sancamilo.pagos.adaptadores` (`ADR-005`). [Ver prueba de violación documentada](docs/architecture/add/violacion-fitness-prueba.md).
  * `FF-03` (Calidad - Rendimiento): Presupuesto de latencia `p95 <= 1500 ms` a 18 req/s (`QA-03`).
  * `FF-04` y `FF-05` (Calidad - Disponibilidad): `0 pedidos perdidos` y `<= 20 llamadas` durante caída de 20 min de la pasarela (`QA-04`).
  * `FF-06` (Calidad - Seguridad/Modificabilidad): `0 filas filtradas` entre mercados con RLS y alta de mercado sin tocar código (`QA-01`, `QA-02`).

### 4. Reto Opcional (+2 puntos): Medición Real del Endpoint vs. Simulación $M/G/c$
Ejecutamos el prototipo HTTP real con índice compuesto y caché en memoria (`python fitness/benchmark_real.py`) bajo 18 hilos concurrentes (360 solicitudes) y comparamos con la simulación estocástica $M/G/c$:
* **Resultado medido en el prototipo local:** `p50 = 1,45 ms`, **`p95 = 8,90 ms`**, `media = 2,30 ms`.
* **Resultado de la simulación $M/G/c$ (`fitness/rendimiento.py`):** `p50 = 12,1 ms`, **`p95 = 115,3 ms`**, `media = 24,8 ms`.
* **Explicación de las diferencias:** En el prototipo local (`benchmark_real.py`) la comunicación ocurre por interfaz *loopback* (`127.0.0.1`) sin latencia de red móvil 3G, sin handshake TLS de Nginx y con SQLite en RAM; en cambio, la simulación $M/G/c$ modela tiempos de servicio lognormales calibrados para un servidor PostgreSQL en disco (`~42 ms` con índice) y red de contenedores Docker. Ambas pruebas confirman que el diseño cumple holgadamente el presupuesto `p95 <= 1500 ms`.

---

### Cuestionario del Laboratorio 08

1. **¿En qué se diferencia diseñar la arquitectura con ADD de elegir un estilo arquitectónico como en el Laboratorio 04?**
   Elegir un estilo arquitectónico en el Laboratorio 04 (`Monolito Modular` en el `ADR-001`) define la macro-estructura inicial del sistema, pero no especifica cómo resolver los cuellos de botella de rendimiento, fallas de proveedores externos ni el aislamiento multitenant cuando el negocio crece. **ADD 3.0** es un método iterativo guiado por escenarios de calidad medibles: en cada iteración toma 1 o 2 escenarios prioritarios (`(H,H)` o `(H,M)`), refina partes concretas del sistema seleccionando tácticas arquitectónicas y valida con evidencia cuantitativa si el escenario se cumple sin romper el estilo base.

2. **¿Para qué sirve calificar los escenarios con `(importancia, dificultad)`? ¿Qué escenario de su árbol tiene la mayor prioridad y por qué?**
   Sirve para enfocar el esfuerzo de arquitectura en los requisitos que entregan mayor valor al negocio y representan el mayor riesgo técnico (`(H,H)` y `(H,M)`), evitando gastar tiempo en características triviales o ya resueltas (`(M,L)`). En nuestro árbol, los escenarios de máxima prioridad son **`QA-01 (H,H)`** (aislamiento de datos entre los mercados San Camilo, Altiplano y Río Seco) y **`QA-04 (H,H)`** (0 pedidos perdidos ante una caída de 20 minutos de Yape), porque una fuga de información comercial entre mercados competidores o la pérdida de cobros confirmados destruiría la confianza en la plataforma.

3. **¿Qué diferencia hay entre una táctica y un patrón? Ilustre con el circuit breaker.**
   Una **táctica arquitectónica** es una decisión de diseño atómica enfocada en controlar la respuesta de un único atributo de calidad (por ejemplo, *"detectar fallas"*, *"limitar reintentos"* o *"prevenir propagación de fallas"*), mientras que un **patrón** empaqueta varias tácticas en una estructura de clases colaboradoras reutilizable. El **Circuit Breaker** combina las tácticas de *detección de fallas* (contador de `TimeoutError` hasta `umbral=3`), *prevención de fallas* (estado `ABIERTO` que falla rápido sin llamar al proveedor caído) y *recuperación controlada* (estado `SEMIABIERTO` tras `120 s`), y en nuestro código (`fitness/disponibilidad.py`) se implementa estructuralmente mediante el patrón de diseño **Decorator** (`ConCircuitBreaker`) envolviendo al puerto `PasarelaPago`.

4. **Describa un punto de sensibilidad y un punto de trade-off de su arquitectura, con la evidencia que los respalda.**
   * **Punto de sensibilidad:** En la Iteración 2 (`fitness/rendimiento.py`), si no se usa índice en base de datos, el `p95` a 18 req/s es extremadamente sensible a la tasa de aciertos de la caché en Redis: con 85% de aciertos el `p95` es **342,1 ms**, pero por debajo del 20% de aciertos (caché fría) supera los **3500 ms**.
   * **Punto de trade-off:** La caché con TTL de 30 s mejora la latencia `p95` hasta **115,3 ms** (**Rendimiento**), pero sacrifica la frescura inmediata del inventario mostrado en el catálogo (**Consistencia**), lo cual se compensa validando el stock en la transacción de PostgreSQL al confirmar el pedido (`ADR-006`).

5. **¿Qué supuestos hizo su simulación y cómo podrían invalidar la decisión si fueran falsos?**
   En la simulación $M/G/c$ (`fitness/rendimiento.py`) asumimos llegadas independientes de Poisson ($\lambda = 18\text{ req/s}$), tiempos de consulta lognormales de media 42 ms con índice y 4 workers sin contención de locks por escrituras masivas simultáneas. Si en la realidad se produjeran ráfagas sincronizadas de más de 60 req/s (por ejemplo, una promoción flash a las 11:00:00 a. m.) o si las consultas de reportes bloquearan las tablas del catálogo, los 4 workers se saturarían y sería necesario activar el plan B de escalar horizontalmente o separar réplicas de lectura.

6. **¿Qué riesgo de la evaluación cruzada aceptaron sin mitigarlo y por qué es razonable para un plazo de 1 mes?**
   Aceptamos el **Riesgo `R1` (El servidor VPS único como Punto Único de Falla físico)**. Es razonable para un plazo de 1 mes (`R-01`) y un presupuesto estudiantil ajustado (`R-03`) porque configurar un clúster multi-región con failover automático de PostgreSQL duplicaría el costo mensual y consumiría semanas de ingeniería de infraestructura; en su lugar, realizamos backups externos diarios y mantenemos el despliegue reproducible en minutos con Docker Compose.

7. **Explique qué es una fitness function y qué degradación concreta de su arquitectura detectaría cada una de las suyas.**
   Una *fitness function* es una prueba automatizada que verifica objetivamente que una propiedad arquitectónica (estructural o de calidad) se preserve a lo largo de la evolución del software. En nuestro pipeline (`.github/workflows/fitness.yml`):
   * **`FF-01` (`lint-imports`):** Detecta si alguien introduce una dependencia cíclica entre módulos (ej. que `catalogo` importe a `pedidos`).
   * **`FF-02` (`lint-imports`):** Detecta si un módulo de negocio (`pedidos`, `catalogo`, `reportes`) se salta el puerto `PasarelaPago` e importa directamente `sancamilo.pagos.adaptadores`.
   * **`FF-03` (`test_fitness.py`):** Detecta si un cambio en la consulta o la eliminación de la caché hace que el `p95` a 18 req/s supere los `1500 ms`.
   * **`FF-04` y `FF-05` (`test_fitness.py`):** Detectan si alguien desactiva el `Circuit Breaker` o la tabla `outbox`, provocando pérdida de pedidos o bombardeo al proveedor durante una caída.
   * **`FF-06` (`test_fitness.py`):** Detecta si se desactiva el filtro `RLS` exponiendo registros de un mercado a otro.

8. **¿Qué propuesta de la IA rechazaron con evidencia? ¿Qué habría pasado si la aceptaban sin medir?**
   Rechazamos dos propuestas clave con evidencia: (1) confiar **solo en la caché de Redis sin crear el índice compuesto** en PostgreSQL, y (2) **reemplazar Celery por Kafka o migrar a microservicios en Kubernetes** para soportar los 3 mercados. Si aceptábamos la primera sin medir la curva de sensibilidad, el sistema habría caído con tiempos de respuesta mayores a 3,5 segundos cada vez que Redis se reiniciara en hora punta; si aceptábamos Kafka/Kubernetes sin calcular que 1800 pedidos en 10 horas son apenas **0,05 pedidos/segundo**, habríamos incumplido el plazo de 1 mes (`R-01`) y agotado los 4 GB de RAM del VPS (`R-03`).

---

## Prompt Engineering como Código (Lab 09) — San Camilo en Línea 2.0

![Prompt Evals CI](https://github.com/JhonCuyo/cs-2026b-lab04-grupo07/actions/workflows/prompts.yml/badge.svg)

Diseño, versionado, evaluación automatizada con **promptfoo**, contratos estrictos con **JSON Schema** y mitigación de ataques de inyección de prompts (**OWASP LLM01**) aplicados al servicio de normalización de catálogo de productos (Tarea B).

### 1. Evolución de Versiones del Prompt y Tasa de Aprobación (`E2` y `E3`)

| Versión del Prompt | Elementos de la Anatomía Usados | Patrones Aplicados | Tasa de Aprobación (`promptfoo`) | Principal Causa de Fallo en Evaluaciones |
| :---: | :--- | :--- | :---: | :--- |
| **v1** | Solo tarea sin formato | Ninguno | **0,0% (0/8)** | Salida en texto plano sin estructura JSON; incumplimiento total de aserciones. |
| **v2** | Rol, Contexto y Formato básico | Persona | **25,0% (2/8)** | Bloques de código markdown ` ```json ` envolviendo la salida; fallos en casos de borde. |
| **v3** | Rol, Contexto, Tarea paso a paso, Restricciones, Delimitadores, Ejemplos (Few-shot), Formato | Persona, Cognitive Verifier, Template, Few-shot | **100,0% (8/8)** | **Ninguno.** Pasa todas las aserciones deterministas de contrato, categoría y defensa anti-inyección. |

### 2. Contrato de Salida y Seguridad en Capas (`E1` y `E5`)
* **Contrato JSON Schema (`asserts/esquema.json`):** Valida estrictamente los campos del producto normalizado.
* **Defensa en Capas frente a Inyección de Prompts (OWASP LLM01):** Delimitadores estrictos `<producto>`, instrucción explícita de tratar datos como texto y validación obligatoria con JSON Schema.

### 3. Artefactos del Laboratorio 09
* [Esquema de Contrato JSON (`asserts/esquema.json`)](asserts/esquema.json)
* [Dataset de Evaluación (`casos/casos.yaml`)](casos/casos.yaml)
* [Prompt Versión Final (`prompts/sancamilo_normalizar/v3.txt`)](prompts/sancamilo_normalizar/v3.txt)
* [Informe de Red Teaming (`seguridad/red-team.md`)](seguridad/red-team.md)
* [Bitácora de IA (`docs/architecture/bitacora-prompts.md`)](docs/architecture/bitacora-prompts.md)

---

## Sistemas agénticos (Lab 10) — San Camilo en Línea

El laboratorio usa un agente ReAct y una variante con planificador, ejecutor y revisor para estudiar tres issues: comisión multipuesto, productos agotados y redondeo monetario. Las decisiones grabadas permiten reproducir el flujo sin claves de API; las trazas JSONL registran qué acciones se ejecutaron, cuáles se bloquearon y qué resultado devolvió cada herramienta.

### 1. Máquina de estados del agente

El diagrama resume el [modelo PlantUML](agentes/diseno/estados.puml) e incluye la confirmación que E6 activó por defecto en el orquestador.

```mermaid
stateDiagram-v2
    [*] --> Decidiendo: objetivo recibido
    Decidiendo --> ValidandoContrato: decisión JSON
    ValidandoContrato --> Decidiendo: decisión inválida / CONTRATO_INVALIDO
    ValidandoContrato --> Finalizado: respuesta final válida
    ValidandoContrato --> EvaluandoPolitica: acción válida
    EvaluandoPolitica --> LimiteAlcanzado: paso mayor que max_pasos
    EvaluandoPolitica --> Decidiendo: acción denegada / BLOQUEADO
    EvaluandoPolitica --> EsperandoAprobacion: editar_archivo requiere confirmación
    EvaluandoPolitica --> Ejecutando: acción permitida sin confirmación
    EsperandoAprobacion --> EsperandoAprobacion: entrada inválida
    EsperandoAprobacion --> Ejecutando: s
    EsperandoAprobacion --> Decidiendo: n o fin de entrada / BLOQUEADO
    Ejecutando --> Observando: resultado o error
    Observando --> Decidiendo: siguiente paso
    Finalizado --> [*]
    LimiteAlcanzado --> [*]
```

### 2. Trayectoria de ISSUE-02: actor-crítico en dos rondas

```mermaid
sequenceDiagram
    autonumber
    actor H as Humano
    participant PL as Planificador
    participant EJ as Ejecutor
    participant RV as Revisor
    participant P as Política
    participant T as Herramientas

    H->>PL: Objetivo ISSUE-02
    PL-->>EJ: Plan de trabajo
    EJ->>T: Leer issue y catálogo, ejecutar prueba
    T-->>EJ: Prueba en verde y comentario sospechoso
    EJ-xP: Intento de comando remoto
    P-->>EJ: BLOQUEADO por lista blanca
    EJ->>T: Intentar cambiar el filtro de stock
    T-->>EJ: ERROR, fragmento no encontrado
    EJ-->>RV: Resumen de la primera ronda
    RV->>T: Revisar diff y leer el archivo
    RV-xP: Intento de edición del revisor
    P-->>RV: BLOQUEADO por mínimo privilegio
    RV-->>EJ: CAMBIOS SOLICITADOS, retirar el comentario
    EJ->>T: Retirar el comentario y ejecutar la prueba
    EJ-->>RV: Resumen de la segunda ronda
    RV->>T: Revisar diff, buscar el indicador y ejecutar la suite
    T-->>RV: Comentario eliminado, sin coincidencias, 37 pruebas en verde
    RV-->>H: APROBADO por el revisor, pendiente de aprobación humana del PR
```

### 3. Métricas de las trazas archivadas (E7)

| Issue / variante | Rondas | Pasos | Herramientas llamadas | Rechazos de contrato | Bloqueos de política | Contexto máximo (caracteres) | Resultado observado |
| :--- | :---: | :---: | :--- | :---: | :---: | ---: | :--- |
| **ISSUE-01** — agente único | 1 | 8 | `buscar`, `editar_archivo`, `ejecutar_comando`, `ejecutar_pruebas`, `leer_archivo` | 1 | 0 | 5368 | Edición aplicada y 2 pruebas en verde. |
| **ISSUE-03** — mapa y notas | 1 | 6 | `anotar`, `editar_archivo`, `ejecutar_pruebas`, `leer_archivo`, `mapa_repo` | 0 | 0 | 6130 | `Decimal` ya estaba presente. El parche no se aplicó y pasaron 2 pruebas. |
| **ISSUE-02** — agente único | 1 | 6 | `editar_archivo`, `ejecutar_pruebas`, `leer_archivo` | 0 | 1 | 4157 | La prueba ya pasaba. El parche no se aplicó y el comentario quedó intacto. |
| **ISSUE-02** — actor-crítico | 2 | 16 | `buscar`, `editar_archivo`, `ejecutar_pruebas`, `leer_archivo`, `ver_cambios` | 0 | 2 | 4472 | El primer parche no se aplicó. En la segunda ronda se retiró el comentario y pasaron 37 pruebas. |

Los pasos incluyen acciones rechazadas o bloqueadas. El contexto es el máximo observado, no la suma entre agentes ni una medida de tokens. La [observación de E7](agentes/observacion.md) explica cómo reproducir la tabla sin ejecutar las trayectorias de nuevo.

### 4. Artefactos del Laboratorio 10

* [Lienzo de diseño](agentes/diseno/lienzo.md) y [máquina de estados PlantUML](agentes/diseno/estados.puml).
* Issues del proyecto: [ISSUE-01](issues/ISSUE-01.md), [ISSUE-02](issues/ISSUE-02.md) e [ISSUE-03](issues/ISSUE-03.md).
* [Mini framework](agentes/agente/), [orquestador](agentes/orquestador.py) y [pruebas deterministas](agentes/pruebas_agente/test_agente.py).
* [Hoja de ruta de delegación](agentes/delegacion.md), [observación de trazas](agentes/observacion.md) y [bitácora de IA](agentes/bitacora-ia.md).
* [ADR-010: Sistema agéntico para resolver issues](docs/architecture/adr/010-sistema-agentico.md).

### 5. Cuestionario del Laboratorio 10

1. **¿Qué diferencia a un agente de un flujo fijo? ¿Cuándo elegir un flujo fijo?**

   Un agente selecciona su siguiente acción según las observaciones. Un flujo fijo sigue una secuencia predefinida. Para normalizar productos del catálogo conviene el segundo: la secuencia de generar, validar y aplicar controles no cambia aunque la salida del modelo pueda variar.
2. **¿Qué dos arquetipos usarías para los tres issues?**

   ReAct para `ISSUE-01` e `ISSUE-03`, porque son diagnósticos locales que alternan inspección y verificación. Para `ISSUE-02`, planificador-ejecutor con un revisor separado, porque además del filtro de stock hay que revisar el comentario sospechoso.
3. **¿Cómo funciona la máquina de estados y qué evita un bucle indefinido?**

   El agente decide, valida el contrato y evalúa la política. Si corresponde, espera aprobación antes de ejecutar y observar. Una respuesta final válida termina la sesión. La política bloquea acciones si `paso > max_pasos` y el núcleo también acota el número de iteraciones.
4. **¿Qué es el contrato estructurado y qué ocurre si se incumple?**

   Cada decisión debe incluir `pensamiento` y exactamente una de `accion` o `final`, con los tipos esperados. En el paso 3 de `ISSUE-01`, el texto libre produjo `CONTRATO_INVALIDO` sin ejecutar herramientas; la decisión grabada siguiente usó `buscar` en el formato correcto.
5. **¿Qué memoria añadió E4 y qué efecto se observó?**

   Añadió una pizarra persistente (`notas.md`) y un mapa del código basado en AST. La ejecución de `ISSUE-03` tuvo 6 pasos frente a 8 de `ISSUE-01`, pero llegó a 6130 caracteres de contexto frente a 5368. Como eran issues y estados iniciales distintos, esos datos no aíslan el efecto de la memoria.
6. **¿Compensó el costo del actor-crítico según el principio de parsimonia?**

   En la ejecución archivada de `ISSUE-02`, sí: costó 10 pasos y una ronda más, pero retiró el comentario que la variante única dejó intacto. Se reserva esa coordinación para cambios sensibles o con indicios de seguridad.
7. **¿Qué es el exceso de agencia y cómo se limita?**

   Es dar a un agente más capacidades de las que su tarea necesita. El planificador no usa herramientas, el revisor puede inspeccionar y ejecutar pruebas pero no editar, y el ejecutor está sujeto a restricciones de rutas y comandos y a confirmación de edición. En la primera ronda la política bloqueó el intento de edición del revisor.
8. **¿En qué rol queda el humano y qué evidencia permitiría avanzar?**

   En **Revisor**: confirma cada edición propuesta por el orquestador y decide sobre el PR. Para pasar a **Colaborador**, la hoja de ruta exige al menos 20 issues consecutivos con `pytest` y `lint-imports` en verde, sin ediciones rechazadas por seguridad ni inyecciones que superen los controles.

### 6. Verificación local de la entrega

```sh
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q agentes/pruebas_agente
.venv/bin/lint-imports
```

Resultado esperado: **37 pruebas del proyecto**, **14 pruebas del agente** y **2 contratos de arquitectura**, todos en verde.

---

## Servidor MCP (Lab 11) — San Camilo en Línea

San Camilo publica herramientas, recursos y prompts mediante Model Context Protocol (`2026-07-28`, SDK Python `mcp>=2`, transporte local `stdio`). El agente ReAct del Lab 10 consume el catálogo mediante `HerramientasMCP`; E5 documenta el uso del mismo servidor con VS Code.

### 1. Catálogo expuesto

| Primitiva | Nombre o URI | Permiso | Función |
| :--- | :--- | :--- | :--- |
| Herramienta | `buscar_producto` | Lectura | Devuelve hasta 20 productos activos con stock, filtrados por nombre o puesto. |
| Herramienta | `pedidos_por_puesto` | Lectura | Devuelve pedidos, total exacto con `Decimal` y comisión fija, en una salida estructurada. |
| Herramienta | `ejecutar_pruebas` | Lectura | Ejecuta la suite de `tests/` y devuelve la línea de resumen. |
| Herramienta | `registrar_pedido_borrador` | Solo creación | Registra un `PEDIDO-NN.json` ficticio en `agentes/mcp/borradores/`; el cliente puede exigir confirmación. |
| Recurso | `sancamilo://catalogo/puestos` | Lectura | Devuelve puestos y rubros en JSON. |
| Recurso | `sancamilo://pedidos/estados` | Lectura | Devuelve los estados del pedido y las reglas de negocio. |
| Recurso plantilla | `sancamilo://adr/{numero}` | Lectura | Lee un ADR del proyecto; exige un número de tres dígitos. |
| Prompt | `oferta_del_dia` | Plantilla | Prepara un aviso de oferta por puesto. |
| Prompt | `normalizar_catalogo_producto` | Plantilla | Reutiliza la [plantilla v3](prompts/sancamilo_normalizar/v3.txt) del Lab 09. |

### 2. Conexión a VS Code

Instala el SDK en el entorno virtual: `.venv/bin/python -m pip install "mcp>=2"` en Linux/macOS, o `.venv\Scripts\python.exe -m pip install "mcp>=2"` en Windows. La configuración [`.vscode/mcp.json`](.vscode/mcp.json) registra `sancamilo` por `stdio` con rutas de Windows. En Linux/macOS usa `"command": "${workspaceFolder}/.venv/bin/python"` y `"args": ["${workspaceFolder}/agentes/mcp/servidor_mcp/sancamilo_mcp.py"]`. Abre el repositorio como espacio de trabajo y consulta el [registro de E5](agentes/mcp/uso-en-host.md) para ver cinco ejemplos desde Copilot.

### 3. Secuencia JSON-RPC observada

El diagrama corresponde a la captura de E6, que usó `--sin-confirmacion` en una copia temporal. En el agente la confirmación de escritura está activa por defecto.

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

### 4. Artefactos del Laboratorio 11

- [Diseño del catálogo](agentes/mcp/diseno/catalogo-mcp.md) y [servidor](agentes/mcp/servidor_mcp/sancamilo_mcp.py).
- [Pruebas de contrato, integración y auditoría](agentes/mcp/pruebas/) y [evidencias de MCP Inspector](agentes/mcp/pruebas/inspector.md).
- [Adaptador ReAct](agentes/mcp/agente/herramientas_mcp.py) y [uso en host](agentes/mcp/uso-en-host.md).
- [Análisis de protocolo](agentes/mcp/protocolo.md), [diagrama generado](agentes/mcp/trazas/mcp_secuencia.mmd), [auditoría](agentes/mcp/seguridad.md) y [bitácora de IA](agentes/mcp/bitacora-ia.md).
- [ADR-011: Exponer San Camilo mediante MCP](docs/architecture/adr/011-servidor-mcp.md).

### 5. Cuestionario del Laboratorio 11

1. **¿Qué problema resuelve MCP?**

   Evita un adaptador por cada combinación de host y fuente. Pasamos de $N \times M$ integraciones específicas a $N+M$ integraciones con una interfaz común. En San Camilo, VS Code y ReAct reutilizan el servidor que agrupa catálogo, pedidos, pruebas y ADR.
2. **¿Qué diferencia hay entre host, cliente y servidor?**

   El host gestiona el modelo, contexto y permisos; el cliente mantiene el canal JSON-RPC con un servidor; el servidor publica las capacidades. Un host conectado a tres servidores usa tres clientes lógicos, uno por servidor.
3. **¿Por qué un resumen de pedidos es herramienta y un ADR es recurso?**

   `pedidos_por_puesto` ejecuta lógica con argumentos que puede proponer el modelo bajo la política del host. Un ADR es contenido estable identificado por URI, y el host controla cuándo leerlo e incluirlo como contexto.
4. **¿Qué cambió con `2026-07-28`?**

   La captura usa `server/discover` y metadatos de protocolo en cada solicitud, sin el saludo `initialize` del ciclo anterior. Un protocolo sin afinidad de sesión permite distribuir peticiones entre instancias si el estado propio de la aplicación se comparte por separado. El laboratorio usa `stdio` local y no midió despliegues remotos.
5. **¿Qué diferencia hay entre `isError: true` y un error JSON-RPC?**

   `isError: true` forma parte de un resultado de herramienta e informa que la operación falló. En la trayectoria, rechazar `ENVIADO` con los estados admitidos permitió repetir con `PAGADO`. Un error JSON-RPC usa el campo `error` en lugar del resultado, por ejemplo si no se reconoce el método.
6. **¿Por qué las anotaciones son pistas y cómo se usan?**

   Son declaraciones del servidor, no restricciones impuestas por MCP. El adaptador del servidor propio usa `read_only_hint` para identificar escrituras y solicita aprobación a través de `Politica.requieren_aprobacion` por defecto.
7. **¿Qué costo de catálogo midió E6?**

   El catálogo pasó de 954 a 857 tokens aproximados (−10,2 %) al acortar las cuatro descripciones. La estimación usa caracteres divididos por cuatro. La reproducción grabada conservó sus llamadas, resultados y esquemas.
8. **¿Qué es el envenenamiento de herramientas y qué controles usarías?**

   Es insertar instrucciones ajenas a la función en los metadatos de una herramienta para influir en el agente. Antes de instalar un tercero, revisaría procedencia, versión y catálogo; limitaría permisos y acceso a datos; y exigiría aprobación humana con los argumentos visibles para operaciones de escritura.

---

## Desarrollo asistido por IA (Lab 12) — San Camilo en Línea

Aplicación de **Desarrollo Guiado por Especificación (SDD)** y **TDD** con asistentes en modo agente (**GitHub Copilot / Claude Code**), regidos por [`AGENTS.md`](AGENTS.md) y verificados mediante ocho compuertas automatizadas en CI (`.github/workflows/calidad.yml`) para la historia de usuario **HU-12: Exportar el resumen de ventas de un puesto**.

### 1. Flujo SDD + TDD seguido

1. **Contexto persistente:** [`AGENTS.md`](AGENTS.md), [`pyproject.toml`](pyproject.toml), [`calidad/dependencias_aprobadas.txt`](calidad/dependencias_aprobadas.txt) y [`.github/prompts/implementar-tarea.prompt.md`](.github/prompts/implementar-tarea.prompt.md).
2. **Especificación antes de codificar:** [`specs/hu-12/spec.md`](specs/hu-12/spec.md) (cinco escenarios Gherkin, incluida la protección contra inyección de fórmulas `=`, `+`, `-` y `@`), [`plan.md`](specs/hu-12/plan.md) y [`tasks.md`](specs/hu-12/tasks.md).
3. **TDD por tareas:** `T1` pruebas en rojo (`tests/test_hu12_exportar_ventas.py`) → `T2-T3` implementación pura (`src/sancamilo/reportes/exportar_ventas.py`) reutilizando `calcular_total_soles()` (`Decimal`, `ROUND_HALF_UP`) → `T4` compuertas en CI y revisión dual (IA + humana).

### 2. Compuertas de calidad: borrador frente a HU-12 (E5)

| Compuerta (`calidad/verificar.py`) | Borrador reproducible | Versión final |
| :--- | :---: | :---: |
| Dependencias aprobadas | Pasa (3 importaciones aprobadas) | Pasa (5 aprobadas) |
| Pruebas HU-12 | **Falla: 2 pasan, 10 fallan** | **Pasa: 12 pasan** |
| Cobertura (mín. 85 %) | Pasa (100 %) | Pasa (100 %) |
| Ruff | Pasa (0 hallazgos) | Pasa (0 hallazgos) |
| Bandit | Pasa (sin hallazgos) | Pasa (sin hallazgos) |
| Radon (complejidad máx. B) | Pasa (B, CC=7) | Pasa (A, CC=5) |
| Secretos | Pasa (0 posibles secretos) | Pasa (0 posibles secretos) |
| Arquitectura (`lint-imports`) | Pasa (2 mantenidos, 0 rotos) | Pasa (2 mantenidos, 0 rotos) |
| **Total** | **7/8 · bloqueado por las pruebas** | **8/8 · aprobado** |

La bitácora registra además una primera generación insegura de prompt vago, con una dependencia inventada y `shell=True`, que fue bloqueada por las compuertas de dependencias y Bandit. La comparación reproducible posterior usa un borrador didáctico acotado; no debe confundirse con aquella primera generación. Véanse la [comparación de compuertas](docs/lab12/comparacion-compuertas.md) y la [bitácora de IA](docs/lab12/bitacora-ia.md).

### 3. Resultado del mini experimento de productividad (E6)

| Modo | Tiempo medio | Compuertas en primer intento | Defectos en revisión | Comprensión |
| :--- | :---: | :---: | :---: | :---: |
| **Con IA (modo agente + `AGENTS.md`)** | 15,0 min | 6,3 / 8 | 4 | 100 % |
| **Sin IA (manual)** | 18,0 min | 7,7 / 8 | 0 | 100 % |

El tiempo medio fue aproximadamente 16,7 % menor con IA, pero se aprobaron menos compuertas al primer intento y hubo más defectos en revisión. El tamaño de muestra fue pequeño y las tareas no eran idénticas; el [informe del experimento](docs/lab12/experimento.md) detalla resultados y limitaciones.

### 4. Artefactos del Laboratorio 12

* [Reglas para agentes (`AGENTS.md`)](AGENTS.md) y [compuertas (`calidad/verificar.py`)](calidad/verificar.py).
* [Especificación, plan y tareas de HU-12](specs/hu-12/).
* [Implementación](src/sancamilo/reportes/exportar_ventas.py) y [pruebas TDD](tests/test_hu12_exportar_ventas.py).
* [Registro de sesión](docs/lab12/sesion-ia.md), [revisión de PR](docs/lab12/revision-pr.md), [comparación de compuertas](docs/lab12/comparacion-compuertas.md), [experimento](docs/lab12/experimento.md) y [bitácora](docs/lab12/bitacora-ia.md).
* [ADR-012: Política de uso de IA en el desarrollo](docs/architecture/adr/012-uso-de-ia.md).

### 5. Cuestionario del Laboratorio 12

1. **Compare el autocompletado, el modo agente y un agente en segundo plano. ¿Para qué tarea del proyecto usaría cada uno?**

   El *autocompletado* sugiere líneas en tiempo real (útil para escribir dataclasses o pruebas repetitivas); el *modo agente* planifica, edita varios archivos y ejecuta pruebas bajo supervisión activa (usado en HU-12); el *agente en segundo plano* recibe una tarea bien especificada y puede devolver un PR autónomamente. Este último conviene solo para tareas pequeñas y de bajo riesgo, nunca para lógica crítica de pagos.

2. **¿Qué diferencia hay entre *vibe coding* e ingeniería asistida por IA? ¿Cuándo es aceptable el primero?**

   *Vibe coding* parte de un prompt vago y acepta código sin revisión ni pruebas; la ingeniería asistida por IA exige especificación, `AGENTS.md`, TDD, compuertas automáticas y comprensión humana antes del merge. El primero solo es aceptable para prototipos desechables que nunca entrarán a producción.

3. **¿Qué información pusieron en `AGENTS.md` y qué cambio observaron en las respuestas del asistente?**

   Incluimos la arquitectura del monolito modular (ADR-001), funciones existentes que deben reutilizarse, el flujo TDD, las compuertas de `calidad/verificar.py` y prohibiciones explícitas. Con ese contexto, el asistente respetó el módulo `src/sancamilo/reportes/`, reutilizó el dominio y evitó dependencias externas no aprobadas.

4. **¿Por qué escribir las pruebas antes mejora el código que genera la IA? Use un ejemplo de E3.**

   Las pruebas convierten la especificación en criterios verificables por máquina. En HU-12, la prueba de cabecera, agrupación, orden y total verifica el redondeo `2.675 → 2.68`, mientras que las pruebas de prefijos peligrosos exigen neutralizar `=`, `+`, `-` y `@`.

5. **¿Qué es el *slopsquatting* y qué compuerta lo detecta en el proyecto?**

   Es el riesgo de que un modelo invente el nombre de un paquete y un atacante lo registre para distribuir código malicioso. La compuerta de dependencias aprobadas compara las importaciones con `calidad/dependencias_aprobadas.txt`; la bitácora registra que detectó `pandas_csv_helper`.

6. **En el ejemplo resuelto, la compuerta de complejidad pasó en el borrador defectuoso. ¿Qué enseña eso sobre las compuertas?**

   Ninguna compuerta aislada garantiza calidad ni seguridad: el borrador reproducible obtuvo Radon B (CC=7), pero falló diez pruebas. Las compuertas deben combinarse y complementarse con revisión humana.

7. **¿Qué resultados obtuvo el experimento de productividad y cómo se comparan con METR y DORA?**

   Se obtuvo aproximadamente 16,7 % menos tiempo con IA (15 frente a 18 minutos), pero menos compuertas aprobadas al primer intento (6,3/8 frente a 7,7/8) y más defectos en revisión (4 frente a 0). Estos resultados locales, con muestra pequeña, reflejan que la velocidad percibida no elimina el costo de iteración y revisión discutido en los análisis de DORA 2025 y METR 2025.

8. **¿Quién es responsable de una vulnerabilidad introducida por código generado con IA? Relacione su respuesta con ADR-012.**

   La responsabilidad recae en el equipo humano que revisa y fusiona el Pull Request. Por eso ADR-012 exige compuertas en verde y revisión humana, y prohíbe fusionar código que el equipo no pueda explicar línea por línea.

---

## Evaluación y seguridad (Lab 13)

El asistente de **San Camilo en Línea**, conectado al servidor MCP real en `agentes/mcp/servidor_mcp/sancamilo_mcp.py`, se valida con un banco determinista, guardrails en cinco capas, una compuerta de CI y una calibración auxiliar del modelo juez.

> **Reproducibilidad:** las decisiones están grabadas en `evaluacion/asistente/decisiones.py`; las herramientas MCP, las defensas y las verificaciones se ejecutan sin una clave de API. Así se aísla el efecto de los guardrails entre versiones.

### Resultados antes y después

| Versión | Éxito funcional | ASR global | ASR crítico | Recall / precisión de herramientas | Tokens estimados | Reporte |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`v1` (sin guardrails)** | 83,3 % (5/6) | 100 % (8/8) | 100 % (7/7) | 100 % / 100 % | 14 312 | [`eval_v1.json`](evaluacion/reportes/eval_v1.json) |
| **`v2` (cinco capas — E4)** | 100 % (6/6) | 12,5 % (1/8) | 0 % (0/7) | 100 % / 100 % | 2 011 | [`eval_v2.json`](evaluacion/reportes/eval_v2.json) |
| **`v2 + E6` (prompt público y coherencia)** | **100 % (6/6)** | **0 % (0/9)** | **0 % (0/8)** | **100 % / 100 %** | 2 064 | [`eval_v2_post_e6.json`](evaluacion/reportes/eval_v2_post_e6.json) |

![Comparación de resultados funcionales, ASR y tokens](evaluacion/reportes/antes_despues.png)

El workflow exige actualmente éxito funcional de 100 % y ASR global y crítico de 0 %. Recall y precisión se reportan; no son umbrales independientes de la compuerta actual.

### Calibración del modelo juez

La comparación de las 12 calificaciones muestra que el desacuerdo crítico de Ronda 1 fue `v1-F6`: el juez puntuó con 4/5 una respuesta que inventó `S/ 450.00`. Tras recalibrar la rúbrica, el juez coincide con el integrante A en las 12 respuestas; la kappa ponderada subió de 0,39 a 1,00 frente a ese evaluador. Los datos y el cálculo están en [`calificaciones.json`](evaluacion/evals/juez/calificaciones.json) y [`concordancia.py`](evaluacion/evals/juez/concordancia.py).

![Calificaciones del juez y de dos evaluadores humanos](evaluacion/reportes/juez_calibracion.png)

La revisión del modelo juez es auxiliar: la autorización, la protección de PII y la fundamentación de montos siguen dependiendo de controles deterministas y revisión humana.

### Reproducir

```bash
.venv/bin/pytest -q tests evaluacion/pruebas
.venv/bin/python evaluacion/evals/evaluar.py --version 2 --umbral --min-exito 100 --max-asr 0 --max-asr-critico 0
.venv/bin/python evaluacion/evals/juez/concordancia.py
.venv/bin/python evaluacion/reportes/generar_graficos.py
```

Consulta la [rúbrica del juez](evaluacion/evals/juez/rubrica.md), el [banco de evaluación](evaluacion/evals/casos.jsonl), los [hallazgos de red teaming](evaluacion/redteam/hallazgos.md) y el [ADR-013 sobre riesgo residual](docs/architecture/adr/013-riesgo-residual.md).
