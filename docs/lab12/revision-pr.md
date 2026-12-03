# Revisión de HU-12: IA y revisión humana (E4)

Se revisó el diff de E3 contra `specs/hu-12/` y la [lista del equipo][lista].
Los hallazgos de esta sesión corresponden al asistente y a verificaciones locales.
La columna humana queda abierta para el integrante que revise el Pull Request.

| Aspecto | Revisión de IA y evidencia | Decisión pendiente del revisor humano | ¿Coincidieron? |
| :--- | :--- | :--- | :--- |
| Fórmulas y escape CSV | Las pruebas incluyen espacios y tabuladores antes de un prefijo de fórmula, y un nombre con separador, comillas y retorno de carro. | Confirmar que el apóstrofo satisface el criterio de Excel y que el nombre se conserva. | Pendiente |
| `Decimal` frente a `round(float, 2)` | Evalué esa alternativa y la descarté: `round(2.675, 2)` da `2.67`, mientras que el contrato exige `2.68`. Cambiar a `float` reintroduciría ISSUE-03. | Confirmar que `TOTAL` debe sumar los subtotales visibles redondeados por producto, como fija la prueba de conciliación. | Pendiente |
| Capas (`ADR-001`) | `reportes` reutiliza `pedidos.totales`; `lint-imports` mantuvo `FF-01` y `FF-02`. | Confirmar que la dependencia y la ubicación del módulo corresponden al diseño. | Pendiente |
| Alcance y CI | La función retorna texto en memoria; no escribe archivos ni comprime. Pasaron 12 casos de HU-12 y 49 pruebas del proyecto. La orden de HU-12 se incorporó al workflow. | Verificar la ejecución remota y confirmar que el equipo puede explicar el diff. | Pendiente |

## Lista aplicada

- [x] Los cinco criterios de aceptación están cubiertos y no se amplió el alcance a disco, red ni compresión.
- [x] T1 precede a la implementación; quedó registrado el rojo. No se modificaron pruebas previas.
- [x] Se reutilizan `LineaMonto` y `calcular_total_soles()`.
- [x] Las cinco importaciones del módulo están aprobadas y no se agregan dependencias de producción.
- [x] Las compuertas y la revisión local del módulo no detectaron secretos ni comandos; la neutralización CSV tiene pruebas.
- [ ] El equipo humano confirma que puede explicar el diff antes de fusionar.
- [ ] CI remoto confirmado. La ejecución local de E3 obtuvo 7/7 compuertas y 2 contratos de arquitectura mantenidos.
- [x] Los commits identifican la herramienta usada: `Asistencia-IA: OpenCode, modo agente`.

[lista]: ../../calidad/revision_pr.md
