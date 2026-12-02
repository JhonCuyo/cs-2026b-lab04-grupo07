# Lista de verificación para revisar código asistido por IA — San Camilo en Línea

- [ ] El cambio implementa SOLO la tarea pedida y coincide con `spec.md` (criterios de aceptación Gherkin).
- [ ] Las pruebas se escribieron antes y fallaban (TDD rojo → verde); ninguna prueba existente fue modificada.
- [ ] Reutiliza funciones del dominio (`calcular_total_soles`, `calcular_comision_pedido`, `listar_productos_visibles`) en lugar de duplicar reglas de negocio.
- [ ] Ninguna dependencia nueva fuera de `calidad/dependencias_aprobadas.txt` (se verificó que no haya *slopsquatting*).
- [ ] Sin `shell=True`, `eval`, `exec`, rutas o SQL armados con datos externos, inyección CSV ni secretos.
- [ ] El equipo entiende y puede explicar cada línea del diff (si no, no se fusiona).
- [ ] Compuertas de calidad (`calidad/verificar.py`) y CI (`.github/workflows/calidad.yml`) en verde.
- [ ] El commit o la descripción del PR indica explícitamente la asistencia de IA (`Asistencia-IA: ...`).
