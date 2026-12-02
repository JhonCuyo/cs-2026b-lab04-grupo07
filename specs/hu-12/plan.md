# Plan Técnico · HU-12 (San Camilo en Línea)

- **Ubicación arquitectónica:** Nuevo módulo `src/sancamilo/reportes/exportar_ventas.py` dentro de la capa superior `src.sancamilo.reportes` (`ADR-001` y `.importlinter`: puede importar de `src.sancamilo.pedidos`, pero nunca de `src.sancamilo.pagos.adaptadores`).
- **Reutilización obligatoria del dominio:** Reutilizar `LineaMonto` y `calcular_total_soles()` de `src/sancamilo/pedidos/totales.py` para garantizar aritmética `Decimal` exacta con `ROUND_HALF_UP` (regla de `ISSUE-03`) sin duplicar lógica de redondeo.
- **Dependencias:** Solo biblioteca estándar (`csv`, `dataclasses`, `decimal`, `io`) + módulos internos `src`. Cero dependencias nuevas fuera de `calidad/dependencias_aprobadas.txt`.
- **Diseño funcional:** Función pura `exportar_ventas_puesto_csv(ventas: list[VentaPuesto], puesto: str) -> str` que retorna texto CSV con BOM UTF-8 (`\ufeff`) y `delimiter=";"`.
- **Seguridad (OWASP CSV Injection):** Helper `_celda_segura(texto: str) -> str` que antepone `'` si el texto (o tras espacios iniciales) empieza con `=`, `+`, `-` o `@`.
- **Calidad:** Cobertura ≥ 85 % (objetivo 100 %), complejidad ciclomática máxima B (objetivo A, CC ≤ 5), `ruff` 0 hallazgos, `bandit` 0 hallazgos.
