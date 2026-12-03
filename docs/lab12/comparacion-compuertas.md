# Comparación de compuertas — borrador frente a HU-12 (E5)

## Compuerta 8: arquitectura

`calidad/verificar.py` ejecuta `lint-imports` desde la raíz del repositorio. Exige una salida exitosa, un resumen con al menos dos contratos mantenidos y ninguno roto. Se verificó que rechaza un contrato roto, un resumen con cero contratos, una salida sin resumen y la ausencia del ejecutable.

`FF-01` comprueba las capas del monolito y `FF-02` el aislamiento de los adaptadores de pago. Son comprobaciones del repositorio: que ambas pasen al medir el borrador no valida ese archivo ni lo integra al monolito.

## Comparación medida

Se usaron las mismas 12 pruebas y las mismas ocho compuertas. El borrador didáctico modela el pedido impreciso «exporta las ventas de un puesto a CSV»: solo agrega por nombre y devuelve texto. Se puede ejecutar sin instalar paquetes inventados ni ejecutar comandos externos. Las cifras de ejemplo de la guía corresponden a otro borrador.

| Compuerta | Borrador `borrador_ia.exportar_v0` | Final `src.sancamilo.reportes.exportar_ventas` |
| :--- | :--- | :--- |
| Dependencias | Pasa: 3 importaciones aprobadas | Pasa: 5 aprobadas |
| Pruebas de HU-12 | **Falla: 2 pasan, 10 fallan** | Pasa: 12 pasan |
| Cobertura (mín. 85 %) | Pasa: 100 % | Pasa: 100 % |
| Ruff | Pasa: 0 hallazgos | Pasa: 0 hallazgos |
| Bandit | Pasa: sin hallazgos | Pasa: sin hallazgos |
| Radon | Pasa: B (CC=7) | Pasa: A (CC=5) |
| Secretos | Pasa: 0 posibles secretos | Pasa: 0 posibles secretos |
| Arquitectura | Pasa: 2 mantenidos, 0 rotos | Pasa: 2 mantenidos, 0 rotos |
| **Total** | **7/8 · bloqueado (código 1)** | **8/8 · aprobado (código 0)** |

![Compuertas aprobadas: borrador 7 de 8 y versión final 8 de 8](comparacion-compuertas.png)

El borrador omite el BOM, compara el puesto literalmente, incluye pedidos no vendidos, calcula con `float` y acepta un puesto vacío. Rechaza los nombres que parecen fórmulas en lugar de exportarlos neutralizados, como exige HU-12. La cobertura llega al 100 % aunque diez aserciones fallen: mide líneas recorridas, no corrección. La compuerta de pruebas bloqueó el borrador precisamente por esas diferencias de contrato.

## Reproducción

Desde la raíz, ejecutar por separado:

```sh
.venv/bin/python calidad/verificar.py borrador_ia.exportar_v0 tests/test_hu12_exportar_ventas.py
.venv/bin/python calidad/verificar.py src.sancamilo.reportes.exportar_ventas tests/test_hu12_exportar_ventas.py
```
