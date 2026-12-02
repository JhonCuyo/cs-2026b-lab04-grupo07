# Tareas Verificables · HU-12 (TDD paso a paso)

- [ ] **T1 (Pruebas en rojo):** Crear `tests/test_hu12_exportar_ventas.py` cubriendo los 5 escenarios de `spec.md` (cabecera/orden/total `Decimal`, exclusión de cancelados/borradores, inyección de fórmulas `= + - @`, puesto vacío y puesto sin ventas) usando `os.environ.get("MODULO", "src.sancamilo.reportes.exportar_ventas")`. Verificar que fallan antes de escribir código.
- [ ] **T2 (Implementación base + reutilización):** Crear `src/sancamilo/reportes/exportar_ventas.py` con `VentaPuesto`, filtro por puesto/estados vendidos y cálculo de totales reutilizando `calcular_total_soles()` de `src/sancamilo/pedidos/totales.py`.
- [ ] **T3 (Saneamiento CSV y validaciones):** Agregar `_celda_segura()` contra inyección de fórmulas (`=`, `+`, `-`, `@`) y validación de `puesto` vacío (`ValueError`), logrando que pasen todas las pruebas en verde.
- [ ] **T4 (Compuertas y CI):** Ejecutar `calidad/verificar.py src.sancamilo.reportes.exportar_ventas tests/test_hu12_exportar_ventas.py`, actualizar `.github/workflows/calidad.yml` para incluir `HU-12` y confirmar 7/7 compuertas aprobadas.
