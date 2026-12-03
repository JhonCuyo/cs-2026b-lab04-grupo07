"""Exportación del resumen de ventas por puesto (HU-12)."""

import csv
import io
from dataclasses import dataclass
from decimal import Decimal

from src.sancamilo.pedidos.totales import LineaMonto, calcular_total_soles

ESTADOS_VENDIDOS = frozenset({"PAGADO", "EN_PREPARACION", "ENTREGADO"})
PREFIJOS_DE_FORMULA = ("=", "+", "-", "@")


@dataclass(frozen=True)
class VentaPuesto:
    puesto: str
    producto: str
    cantidad: int
    precio_unitario: str
    estado: str


def _celda_segura(texto: str) -> str:
    """Neutraliza prefijos de fórmula tras espacios sin alterar el nombre original."""
    if texto.lstrip().startswith(PREFIJOS_DE_FORMULA):
        return "'" + texto
    return texto


def _agrupar_por_producto(
    ventas: list[VentaPuesto], puesto: str
) -> dict[str, list[LineaMonto]]:
    grupos: dict[str, list[LineaMonto]] = {}
    for venta in ventas:
        mismo_puesto = venta.puesto.strip().upper() == puesto
        vendido = venta.estado.strip().upper() in ESTADOS_VENDIDOS
        if mismo_puesto and vendido:
            linea = LineaMonto(venta.producto, venta.cantidad, venta.precio_unitario)
            grupos.setdefault(venta.producto, []).append(linea)
    return grupos


def _resumir_ventas(
    grupos: dict[str, list[LineaMonto]],
) -> tuple[list[tuple[str, int, str]], int, str]:
    filas = []
    for producto, lineas in grupos.items():
        unidades = sum(linea.cantidad for linea in lineas)
        filas.append((producto, unidades, calcular_total_soles(lineas)))
    filas.sort(key=lambda fila: (-Decimal(fila[2]), fila[0]))
    total_unidades = sum(unidades for _, unidades, _ in filas)
    total_general = calcular_total_soles(
        [LineaMonto(producto, 1, total) for producto, _, total in filas]
    )
    return filas, total_unidades, total_general


def exportar_ventas_puesto_csv(ventas: list[VentaPuesto], puesto: str) -> str:
    """Devuelve un CSV con BOM UTF-8 y separador de punto y coma."""
    puesto_normalizado = puesto.strip().upper()
    if not puesto_normalizado:
        raise ValueError("El código de puesto es obligatorio y no puede estar vacío.")
    grupos = _agrupar_por_producto(ventas, puesto_normalizado)
    filas, total_unidades, total_general = _resumir_ventas(grupos)
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, delimiter=";")
    escritor.writerow(("producto", "cantidad", "total_soles"))
    for producto, unidades, total in filas:
        escritor.writerow((_celda_segura(producto), unidades, total))

    escritor.writerow(("TOTAL", total_unidades, total_general))
    return "\ufeff" + salida.getvalue()
