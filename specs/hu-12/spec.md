# Especificación · HU-12: Exportar el resumen de ventas de un puesto (San Camilo en Línea)

## Historia de usuario
**Como** comerciante de un puesto del Mercado San Camilo,  
**quiero** exportar a CSV el resumen de ventas de mi puesto para abrirlo directamente en Excel,  
**para** conciliar mis ingresos diarios/semanales con los cobros de Yape sin errores de redondeo ni riesgos de seguridad.

## Criterios de aceptación (Gherkin)

### Escenario 1: Exportación de ventas de un puesto en formato CSV para Excel
- **Dado** un listado de ventas de varios puestos del Mercado San Camilo
- **Cuando** exporto el resumen del puesto `"A-01"`
- **Entonces** el CSV usa separador `;` con BOM UTF-8 (`\ufeff`) y cabecera `producto;cantidad;total_soles`
- **Y** incluye una fila por producto del puesto `"A-01"` ordenado de mayor a menor `total_soles` (exacto con `Decimal` `ROUND_HALF_UP`)
- **Y** incluye una fila final `TOTAL;<unidades>;<monto_total>` con el acumulado exacto del puesto.

### Escenario 2: Exclusión de pedidos no vendidos (regla de negocio)
- **Dado** ventas del puesto `"A-01"` que incluyen pedidos en estado `CANCELADO` o `BORRADOR`
- **Cuando** exporto el resumen del puesto `"A-01"`
- **Entonces** solo se contabilizan pedidos en estado `PAGADO`, `EN_PREPARACION` o `ENTREGADO`
- **Y** los montos de pedidos `CANCELADO` y `BORRADOR` no aparecen ni se suman en el total.

### Escenario 3: Protección contra inyección de fórmulas en Excel (Seguridad — OWASP CSV Injection)
- **Dado** un producto cuyo nombre comienza con `=`, `+`, `-` o `@` (por ejemplo `=HYPERLINK("http://x.invalid")`, `+51 999`, `-1+1`, `@SUMA(A1)`)
- **Cuando** exporto el resumen de ventas del puesto
- **Entonces** la celda del nombre del producto se escribe precedida de un apóstrofo (`'`) para evitar la ejecución de fórmulas en Excel.

### Escenario 4: Validación de puesto inválido o vacío
- **Dado** un código de puesto vacío (`""` o solo espacios)
- **Cuando** intento exportar el resumen de ventas
- **Entonces** se lanza `ValueError` con un mensaje claro indicando que el código de puesto es obligatorio.

### Escenario 5: Puesto sin ventas contabilizables
- **Dado** un puesto `"B-99"` sin ventas en estados válidos
- **Cuando** exporto el resumen del puesto `"B-99"`
- **Entonces** el CSV contiene la cabecera `producto;cantidad;total_soles` y la fila `TOTAL;0;0.00`.

## Fuera de alcance
- Compresión ZIP/GZIP del archivo (no solicitada y fuente innecesaria de llamadas a `subprocess`).
- Escritura directa en disco o envío por correo/WhatsApp (la función debe ser pura y devolver `str`).
- Consultas directas a base de datos PostgreSQL.
